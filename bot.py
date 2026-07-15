import telebot
from telebot import types
import time
import sqlite3
import html
import json
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

# ==========================================
# 0. خادم ويب وهمي للحصول على باقة Render المجانية
# ==========================================
class DummyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"Bot is active and running 24/7!")

def run_dummy_server():
    port = int(os.environ.get("PORT", 10000))
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, DummyHandler)
    httpd.serve_forever()

threading.Thread(target=run_dummy_server, daemon=True).start()

# ==========================================
# 1. إعداد حساب الخدمة لـ Google Sheets
# ==========================================
json_content = {
  "type": "service_account",
  "project_id": "ichancy",
  "private_key_id": "f340017beac170f98c7b63dfa7aef01531424846",
  "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC02m8sCkVCbL2e\nqrFASW3zrEpt99AJDMh2dzZAprVO2cMZR7wzpHRrO1lp1V46CPYaP8vY52tjOUdq\nUv7IuAsC7dHIxPXtmgIt6WUOxiIOnsiErNKfh3c4Z8Mp2v51F3xNXt/3SLgNDwRx\ndjkscEXN4hlexNdrYGM+bNJUeRJbhsGadEQnZNUm5GD3OQbcJUX9TvDlheGFJ1sY\nDcVMvC9JV++Y+2KZbyuWeuT4N+7Bef0ju08wnkg+1vVJn9eL6cLshtGzmvWz3tJk\ncdc6wXq+jU5zp7XhI9Zm+d7vTHHYhO3X/++p3j/IU9eRA8zB/T1s51sZaJHl8Kt8\nuxsVEz1ZAgMBAAECggEABWMSx+rr5nc+/DKNKlMtnGIjyuwEZTqdX4L8SZd1o9pC\ncJa1jUu/IIERcCC4CG5DJ2PCVo0JIrjebtU3S+MIh+8tzidIxImvei7fMN4Xvlv+\nMM6FjRUvyM01b+IbLYF0NUlHzlG7Er+BZEBPYmqbN69eDle6a3NA7Yd4CeZb1MBN\nUDvR6encnxyEe8ncSkUkutQmo0MtAkqn1xD8LD74CRLNYHXOzeT+20eFjYeAzJ3O\nV0dyjRxjrkbwq/hxgWg8TJvavJRS503DGBJX+DuzgDnrMD1WABkfLZbroAjkImty\nw/BOYR8P9j4SRGdL4XQeSOJbly1gyLyQCWyspngKoQKBgQDvlbAfQYvwnJ+70Q+L\nmPvA2RfaasD3wm6PiLb2sTAbidvXGdcPlklKVc1RQZNf6V/vhQmZOrQTp5eshT9v\nYg9OLfbsYXU1FUR1hQvdpUxoiyfxUEhsnONm2ElquiP8LZoHSe8Oo2kq7OcEhYWk\nxWr9qGIKAQoeSjjU7C7VqiH++QKBgQDBPpjyfk89wENJ2jyNSxJwijU5NcPpD14U\nKl5VJHh77rdT80H+Gx+eK/Um3HxJt9gYhqyeXUKjDb+T6+qU3mZ8TifbbbYnvmYe\nA2NH+oKpmBJ6irC1YhHgwH4qrWCyNpHl/vvWsO3ytF/CJctTvOdC9r6pIlby7enM\nkSSlIWnpYQKBgQC7l9Y+swES1mBQHGLyqEe/eXyu3dXYaVpOcvrn8Fc9yNTk+Oum\n3cLnPIW2MQVnHQGsNtwMKaXkmd4uDGteGEbprR3henHerZdb+WAQHaTVWthcn8MF\noFaCKapasgMJKt+nA2H2cUcggDxnEvFQ0e9zTAvvz16P1wfm2EPXsw5JaQKBgG3e\ndj0g3VLBlkBOCTFYJnK/0YTmca13ZEjY0etcoffsgGUFoFal+zMF0Qs4Pp33HbDM\nGSas5W8pKOwkLKpZTDGOihCy7ubn1M1ppa/N2S4tXQw5AEEQMhPzvYfsLVcFuavn\nbi3hSFg+f1c1/8VrWJz1Bu/Iq2DRLaV2PDx6o+nhAoGAE4Y+ggEthRgtqpTyauLF\nw0dwbqZ8fAvHLFlqJl6M5ifCCjjG1OSWmrtPtRYmbiCQ8grUOWp4tXG3qfayoMYZ\nyCQLBPJsha1yvdrsXI6yjEt6RGA1FMNzHrlZi4WEdowAxER2lIq9/RYdql2574EY\nh7L648H+dc2dyq22fJ+pDb0=\n-----END PRIVATE KEY-----",
  "client_email": "bot-account@ichancy.iam.gserviceaccount.com",
  "client_id": "109764684038179701680",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/bot-account%40ichancy.iam.gserviceaccount.com",
  "universe_domain": "googleapis.com"
}

scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
creds = ServiceAccountCredentials.from_json_keyfile_dict(json_content, scope)
client = gspread.authorize(creds)
sheet = client.open("BETA2").sheet1

# ==========================================
# 2. إعدادات تليجرام الأساسية
# ==========================================
TOKEN = '8771772348:AAGDELlQcNoSKq12mPAySGzYaGpCMqrxE3s'
ADMIN_ID = '-1003868564960' 
CHAM_CASH_CODE = "f5fe07105cd6557696db5bd324c0a177"

bot = telebot.TeleBot(TOKEN)

# ==========================================
# 3. إدارة قاعدة البيانات والربط مع جوجل شيت
# ==========================================
def init_db():
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS user_topics
                 (user_id INTEGER PRIMARY KEY, thread_id INTEGER)''')
    conn.commit()
    conn.close()

def is_user_active(user_id):
    try:
        cell = sheet.find(str(user_id))
        if cell:
            return str(sheet.cell(cell.row, 4).value) == '1'
    except:
        return False
    return False

def add_user_to_db(user_id, username, password):
    try:
        cell = sheet.find(str(user_id))
        if cell:
            sheet.update_cell(cell.row, 2, username)
            sheet.update_cell(cell.row, 3, password)
            sheet.update_cell(cell.row, 4, '1')
        else:
            sheet.append_row([str(user_id), username, password, '1'])
    except:
        sheet.append_row([str(user_id), username, password, '1'])

def delete_user_from_db(user_id):
    try:
        cell = sheet.find(str(user_id))
        if cell:
            sheet.delete_rows(cell.row)
    except:
        pass

def get_or_create_topic(user_id, first_name):
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()
    c.execute("SELECT thread_id FROM user_topics WHERE user_id=?", (user_id,))
    result = c.fetchone()
    
    if result:
        conn.close()
        return result[0]
    
    try:
        topic_name = f"👤 {first_name} | {user_id}"
        topic = bot.create_forum_topic(chat_id=ADMIN_ID, name=topic_name)
        thread_id = topic.message_thread_id
        
        c.execute("INSERT INTO user_topics (user_id, thread_id) VALUES (?, ?)", (user_id, thread_id))
        conn.commit()
        conn.close()
        return thread_id
    except Exception as e:
        print(f"Error creating topic for {user_id}: {e}")
        conn.close()
        return None 

init_db()
temp_registration_states = {}
temp_recharge_states = {} 
temp_withdraw_states = {} 

# ==========================================
# 4. بناء واجهة مستخدم البوت
# ==========================================
def build_main_keyboard(user_id):
    markup = types.InlineKeyboardMarkup()
    
    if not is_user_active(user_id):
        btn_acc = types.InlineKeyboardButton("✨ إنشاء حساب ايشانسي 🔐", callback_data="create_account")
        markup.add(btn_acc)
    else:
        btn_acc = types.InlineKeyboardButton("🗑️ حذف حساب ايشانسي", callback_data="delete_account")
        markup.add(btn_acc)
        
    btn_withdraw = types.InlineKeyboardButton("سحب الرصيد 🟩", callback_data="withdraw")
    btn_recharge = types.InlineKeyboardButton("شحن الرصيد 🟦", callback_data="recharge")
    markup.row(btn_withdraw, btn_recharge)
    
    btn_support = types.InlineKeyboardButton("🔷 إرسال رسالة للدعم 🔷", callback_data="support")
    markup.add(btn_support)
    
    return markup

# ==========================================
# 5. معالجة الأوامر والـ Callbacks
# ==========================================
@bot.message_handler(commands=['start'])
def send_welcome(message):
    try:
        user_id = message.from_user.id
        welcome_text = "✨ <b>Ichancy BETA bot</b> ✨\n\nمرحباً بك! اختر من القائمة أدناه:"
        bot.send_message(message.chat.id, welcome_text, reply_markup=build_main_keyboard(user_id), parse_mode="HTML")
    except Exception as e:
        print(f"Error in start command: {e}")

@bot.callback_query_handler(func=lambda call: call.data in ["create_account", "delete_account", "support", "withdraw", "recharge"])
def main_callback_handler(call):
    try:
        bot.answer_callback_query(call.id)
        user_id = call.from_user.id
        first_name = call.from_user.first_name
        
        if call.data == "create_account":
            msg = bot.send_message(call.message.chat.id, "👤 من فضلك أرسل <b>اسم المستخدم</b> الذي تريده:", parse_mode="HTML")
            bot.register_next_step_handler(msg, process_username)
            
        elif call.data == "delete_account":
            delete_user_from_db(user_id)
            bot.send_message(call.message.chat.id, "🗑️ تم حذف حسابك من النظام بنجاح.")
            bot.send_message(call.message.chat.id, "✨ <b>Ichancy BETA bot</b> ✨", reply_markup=build_main_keyboard(user_id), parse_mode="HTML")
            thread_id = get_or_create_topic(user_id, first_name)
            bot.send_message(ADMIN_ID, f"⚠️ قام المستخدم {html.escape(first_name)} بحذف حسابه.", parse_mode="HTML", message_thread_id=thread_id)

        elif call.data == "support":
            msg = bot.send_message(call.message.chat.id, "💬 أرسل تفاصيل رسالتك الآن، وسأقوم بتحويلها لقسم الدعم فوراً:")
            bot.register_next_step_handler(msg, forward_to_admin)
            
        elif call.data == "recharge":
            recharge_text = (
                f"💳 <b>شحن الرصيد عبر شام كاش</b>\n\n"
                f"يرجى تحويل الرصيد إلى الكود التالي (اضغط على الكود لنسخه):\n\n"
                f"<code>{CHAM_CASH_CODE}</code>\n\n"
                f"⬇️ بعد إتمام التحويل، أرسل <b>المبلغ</b> الذي قمت بتحويله (أرقام فقط):"
            )
            msg = bot.send_message(call.message.chat.id, recharge_text, parse_mode="HTML")
            bot.register_next_step_handler(msg, process_recharge_amount)

        elif call.data == "withdraw":
            msg = bot.send_message(call.message.chat.id, "💸 أرسل <b>المبلغ</b> الذي تريد سحبه (أرقام فقط):", parse_mode="HTML")
            bot.register_next_step_handler(msg, process_withdraw_amount)
            
    except Exception as e:
        print(f"Error in main callback: {e}")

# ==========================================
# 6. خطوات إدارة تسجيل الحساب
# ==========================================
def process_username(message):
    try:
        if message.text and message.text.startswith('/'):
            bot.reply_to(message, "⚠️ تم إلغاء العملية.")
            return
        
        user_id = message.from_user.id
        temp_registration_states[user_id] = {'temp_username': message.text}
        
        msg = bot.reply_to(message, "🔑 ممتاز، الآن أرسل <b>كلمة المرور</b> التي تريدها:", parse_mode="HTML")
        bot.register_next_step_handler(msg, process_password)
    except Exception as e:
        print(f"Error in username process: {e}")

def process_password(message):
    try:
        if message.text and message.text.startswith('/'):
            bot.reply_to(message, "⚠️ تم إلغاء العملية.")
            return
        
        user_id = message.from_user.id
        if user_id in temp_registration_states and 'temp_username' in temp_registration_states[user_id]:
            temp_registration_states[user_id]['temp_password'] = message.text
            
            username = temp_registration_states[user_id]['temp_username']
            password = temp_registration_states[user_id]['temp_password']
            first_name = message.from_user.first_name
            
            bot.reply_to(message, "⏳ تم إرسال طلبك للإدارة، يرجى انتظار الموافقة وتفعيل الحساب...")
            
            admin_markup = types.InlineKeyboardMarkup()
            approve_btn = types.InlineKeyboardButton("قبول ✅", callback_data=f"approve_{user_id}")
            reject_btn = types.InlineKeyboardButton("رفض ❌", callback_data=f"reject_{user_id}")
            admin_markup.row(reject_btn, approve_btn)
            
            admin_text = (
                f"🆕 <b>طلب إنشاء حساب جديد</b>\n\n"
                f"✉️ اسم المستخدم: <code>{html.escape(username)}</code>\n"
                f"🔒 كلمة المرور: <code>{html.escape(password)}</code>"
            )
            
            thread_id = get_or_create_topic(user_id, first_name)
            bot.send_message(ADMIN_ID, admin_text, reply_markup=admin_markup, parse_mode="HTML", message_thread_id=thread_id)
            
    except Exception as e:
        print(f"Error in password process: {e}")

# ==========================================
# 7. خطوات شحن الرصيد
# ==========================================
def process_recharge_amount(message):
    try:
        if message.text and message.text.startswith('/'):
            bot.reply_to(message, "⚠️ تم إلغاء العملية.")
            return
            
        user_id = message.from_user.id
        temp_recharge_states[user_id] = {'amount': message.text}
        
        msg = bot.reply_to(message, "🧾 ممتاز، الآن أرسل <b>رقم عملية التحويل</b> (Transaction ID) للتحقق منها:", parse_mode="HTML")
        bot.register_next_step_handler(msg, process_recharge_transaction)
    except Exception as e:
        print(f"Error in recharge amount process: {e}")

def process_recharge_transaction(message):
    try:
        if message.text and message.text.startswith('/'):
            bot.reply_to(message, "⚠️ تم إلغاء العملية.")
            return
            
        user_id = message.from_user.id
        if user_id in temp_recharge_states:
            amount = temp_recharge_states[user_id]['amount']
            transaction_id = message.text
            first_name = message.from_user.first_name
            
            bot.reply_to(message, "⏳ تم إرسال طلب الشحن للإدارة للمراجعة، سيصلك إشعار فور الموافقة.")
            
            admin_markup = types.InlineKeyboardMarkup()
            approve_btn = types.InlineKeyboardButton("قبول الشحن ✅", callback_data=f"rech_app_{user_id}")
            reject_btn = types.InlineKeyboardButton("رفض الشحن ❌", callback_data=f"rech_rej_{user_id}")
            admin_markup.row(reject_btn, approve_btn)
            
            admin_text = (
                f"💰 <b>طلب شحن رصيد جديد</b>\n\n"
                f"💵 المبلغ المحول: <code>{html.escape(amount)}</code>\n"
                f"🧾 رقم العملية: <code>{html.escape(transaction_id)}</code>"
            )
            
            thread_id = get_or_create_topic(user_id, first_name)
            bot.send_message(ADMIN_ID, admin_text, reply_markup=admin_markup, parse_mode="HTML", message_thread_id=thread_id)
            del temp_recharge_states[user_id]
            
    except Exception as e:
        print(f"Error in recharge transaction process: {e}")

# ==========================================
# 8. خطوات سحب الرصيد
# ==========================================
def process_withdraw_amount(message):
    try:
        if message.text and message.text.startswith('/'):
            bot.reply_to(message, "⚠️ تم إلغاء العملية.")
            return
            
        try:
            amount = float(message.text)
        except ValueError:
            msg = bot.reply_to(message, "⚠️ خطأ! يرجى إدخال <b>أرقام فقط</b>. أرسل المبلغ الذي تريد سحبه مجدداً:", parse_mode="HTML")
            bot.register_next_step_handler(msg, process_withdraw_amount)
            return

        user_id = message.from_user.id
        temp_withdraw_states[user_id] = {'amount': amount}
        
        msg = bot.reply_to(message, "📝 ممتاز، الآن أرسل <b>كود شام كاش</b> الخاص بك لتحويل الرصيد إليه:", parse_mode="HTML")
        bot.register_next_step_handler(msg, process_withdraw_code)
    except Exception as e:
        print(f"Error in withdraw amount process: {e}")

def process_withdraw_code(message):
    try:
        if message.text and message.text.startswith('/'):
            bot.reply_to(message, "⚠️ تم إلغاء العملية.")
            return
            
        user_id = message.from_user.id
        if user_id in temp_withdraw_states:
            amount = temp_withdraw_states[user_id]['amount']
            user_code = message.text
            first_name = message.from_user.first_name
            
            deducted_amount = amount - (amount * 0.10)
            
            bot.reply_to(message, 
                         f"⏳ <b>تم تسجيل طلب السحب بنجاح:</b>\n\n"
                         f"💵 المبلغ المطلوب سحبه: <code>{amount:g}</code>\n"
                         f"📉 الصافي للتحويل (بعد خصم 10% عمولة): <code>{deducted_amount:g}</code>\n\n"
                         f"تم إرسال طلبك للإدارة، يرجى انتظار الموافقة...", 
                         parse_mode="HTML")
            
            admin_markup = types.InlineKeyboardMarkup()
            approve_btn = types.InlineKeyboardButton("قبول السحب ✅", callback_data=f"withd_app_{user_id}")
            reject_btn = types.InlineKeyboardButton("رفض السحب ❌", callback_data=f"withd_rej_{user_id}")
            admin_markup.row(reject_btn, approve_btn)
            
            admin_text = (
                f"💸 <b>طلب سحب رصيد جديد</b>\n\n"
                f"💵 المبلغ المطلوب: <code>{amount:g}</code>\n"
                f"📉 الصافي المطلوب تحويله (خصم 10%): <code>{deducted_amount:g}</code>\n"
                f"💳 كود شام كاش للعميل (اضغط للنسخ):\n<code>{html.escape(user_code)}</code>"
            )
            
            thread_id = get_or_create_topic(user_id, first_name)
            bot.send_message(ADMIN_ID, admin_text, reply_markup=admin_markup, parse_mode="HTML", message_thread_id=thread_id)
            del temp_withdraw_states[user_id]
            
    except Exception as e:
        print(f"Error in withdraw code process: {e}")

# ==========================================
# 9. لوحة تحكم الإدارة (القرارات)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_") or call.data.startswith("reject_") or call.data.startswith("rech_app_") or call.data.startswith("rech_rej_") or call.data.startswith("withd_app_") or call.data.startswith("withd_rej_"))
def admin_decision_handler(call):
    try:
        bot.answer_callback_query(call.id)
        data_parts = call.data.split("_")
        original_text = call.message.html_text
        
        if call.data.startswith("approve_") or call.data.startswith("reject_"):
            action = data_parts[0]
            target_user_id = int(data_parts[1])
            
            if action == "approve":
                if target_user_id in temp_registration_states:
                    user_data = temp_registration_states[target_user_id]
                    username = user_data.get('temp_username', 'غير معروف')
                    password = user_data.get('temp_password', 'غير معروف')
                    
                    add_user_to_db(target_user_id, username, password)
                    
                    success_text = (f"🎉 <b>تمت الموافقة على إنشاء حسابك بنجاح!</b>\n\n"
                                    f"✉️ اسم المستخدم: <code>{html.escape(username)}</code>\n"
                                    f"🔒 كلمة المرور: <code>{html.escape(password)}</code>")
                    bot.send_message(target_user_id, success_text, parse_mode="HTML")
                    bot.send_message(target_user_id, "🔄 تم تحديث القائمة:\n\n✨ <b>Ichancy BETA bot</b> ✨", reply_markup=build_main_keyboard(target_user_id), parse_mode="HTML")
                    del temp_registration_states[target_user_id]
                    
                bot.edit_message_text(chat_id=ADMIN_ID, message_id=call.message.message_id, text=f"{original_text}\n\n🟢 <b>الحالة: تم قبول الحساب وتفعيله.</b>", parse_mode="HTML")
                
            elif action == "reject":
                if target_user_id in temp_registration_states:
                    del temp_registration_states[target_user_id]
                bot.send_message(target_user_id, "❌ عذراً، تم رفض طلب إنشاء الحساب الخاص بك من قبل الإدارة.")
                bot.edit_message_text(chat_id=ADMIN_ID, message_id=call.message.message_id, text=f"{original_text}\n\n🔴 <b>الحالة: تم رفض الطلب.</b>", parse_mode="HTML")

        elif call.data.startswith("rech_app_") or call.data.startswith("rech_rej_"):
            action = data_parts[1]
            target_user_id = int(data_parts[2])
            
            if action == "app":
                bot.send_message(target_user_id, "🎉 <b>تمت الموافقة على طلب الشحن الخاص بك!</b> تم إضافة الرصيد إلى حسابك.", parse_mode="HTML")
                bot.edit_message_text(chat_id=ADMIN_ID, message_id=call.message.message_id, text=f"{original_text}\n\n🟢 <b>الحالة: تم قبول الشحن.</b>", parse_mode="HTML")
            
            elif action == "rej":
                bot.send_message(target_user_id, "❌ <b>تم رفض طلب الشحن الخاص بك.</b> يرجى التأكد من صحة رقم العملية، أو تواصل مع الدعم.", parse_mode="HTML")
                bot.edit_message_text(chat_id=ADMIN_ID, message_id=call.message.message_id, text=f"{original_text}\n\n🔴 <b>الحالة: تم رفض الشحن.</b>", parse_mode="HTML")

        elif call.data.startswith("withd_app_") or call.data.startswith("withd_rej_"):
            action = data_parts[1]
            target_user_id = int(data_parts[2])
            
            if action == "app":
                bot.send_message(target_user_id, "🎉 <b>تمت الموافقة على طلب السحب الخاص بك!</b> تم تحويل الرصيد الصافي إلى كود شام كاش الخاص بك.", parse_mode="HTML")
                bot.edit_message_text(chat_id=ADMIN_ID, message_id=call.message.message_id, text=f"{original_text}\n\n🟢 <b>الحالة: تم قبول السحب وتم التحويل للعميل.</b>", parse_mode="HTML")
            
            elif action == "rej":
                bot.send_message(target_user_id, "❌ <b>تم رفض طلب السحب الخاص بك.</b> يرجى التواصل مع الدعم لمعرفة السبب (قد يكون الرصيد غير كافٍ).", parse_mode="HTML")
                bot.edit_message_text(chat_id=ADMIN_ID, message_id=call.message.message_id, text=f"{original_text}\n\n🔴 <b>الحالة: تم رفض السحب.</b>", parse_mode="HTML")

    except Exception as e:
        print(f"Error in admin decision: {e}")

# ==========================================
# 10. نظام الدعم الفني الذكي
# ==========================================
def forward_to_admin(message):
    try:
        if message.text and message.text.startswith('/'):
            bot.reply_to(message, "⚠️ تم إلغاء الطلب.")
            return

        user_id = message.from_user.id
        first_name = message.from_user.first_name
        
        support_text = f"📩 <b>رسالة دعم جديدة:</b>\n\n{html.escape(message.text)}"
        thread_id = get_or_create_topic(user_id, first_name)
        bot.send_message(ADMIN_ID, support_text, parse_mode="HTML", message_thread_id=thread_id)
        
        bot.reply_to(message, "✅ تم إرسال رسالتك للدعم بنجاح.")
    except Exception as e:
        print(f"Error in forward: {e}")

@bot.message_handler(func=lambda message: str(message.chat.id) == str(ADMIN_ID) and message.message_thread_id is not None and not message.from_user.is_bot)
def reply_to_user_via_topic(message):
    try:
        if message.text and message.text.startswith('/'): 
            return
            
        thread_id = message.message_thread_id
        
        conn = sqlite3.connect('bot_database.db')
        c = conn.cursor()
        c.execute("SELECT user_id FROM user_topics WHERE thread_id=?", (thread_id,))
        result = c.fetchone()
        conn.close()
        
        if result:
            user_id = result[0]
            if message.text:
                bot.send_message(user_id, f"📩 <b>رد من الدعم الفني:</b>\n\n{html.escape(message.text)}", parse_mode="HTML")
                bot.reply_to(message, "✅ تم توصيل ردك للمستخدم بنجاح!")
    except Exception as e:
        print(f"Error in topic reply handler: {e}")

# ==========================================
# 11. تنظيف وإعادة تشغيل البوت مع حلقة الاتصال المستمر
# ==========================================
print("🔄 جاري تنظيف خوادم تليجرام ومسح التحديثات القديمة المعلقة...")
bot.remove_webhook()
bot.get_updates(offset=-1) 
time.sleep(1)

bot.set_my_commands([
    types.BotCommand("/start", "القائمة الرئيسية 🏠")
])

print("🚀 البوت جاهز للعمل ومربوط بـ Google Sheets (BETA2)!")
while True:
    try:
        bot.infinity_polling(skip_pending=True)
    except Exception as e:
        print(f"⚠️ حدث خطأ في الاتصال بالسيرفر، سيتم إعادة المحاولة بعد 5 ثوانٍ: {e}")
        time.sleep(5)
