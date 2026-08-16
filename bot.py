import telebot
from telebot import types
from flask import Flask
from threading import Thread
import os

# خادم وهمي لإبقاء البوت حياً على منصات الاستضافة
app = Flask('')

@app.route('/')
def home():
    return "Bot is running 24/7!"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_flask)
    t.start()

TOKEN = "8981635372:AAEgbA3dZpvGWhgVJQ1RljaAkbfflHEXhtM"
bot = telebot.TeleBot(TOKEN)
bot.remove_webhook()

BOT_INFO = bot.get_me()
BOT_USERNAME = f"@{BOT_INFO.username}"

user_warnings = {}
BAD_WORDS = ["طايح حظك", "كلب", "حيوان", "غبي", "احترم نفسك", "فاشل"]

AUTO_RESPONSES = {
    "السلام عليكم": "وعليكم السلام ورحمة الله وبركاته! أهلاً بك 🌹",
    "سلام عليكم": "وعليكم السلام ورحمة الله وبركاته! 🌸",
    "مرحبا": "أهلاً وسهلاً بك في المجموعة! 👋",
    "هلا": "هلا بيك! نورت الجروب ✨",
    "منور": "بنورك وبنور كل الأعضاء الطيبين! 💡",
    "شلونكم": "الحمد لله بخير، أنت شلونك؟ 😊",
    "بوت": "نعم! أنا في الخدمة، اكتب /help لرؤية الأوامر 🤖"
}

@bot.message_handler(commands=['all', 'tagall'])
def tag_all_cmd(message):
    chat_id = message.chat.id
    custom_msg = message.text.replace("/all", "").replace("/tagall", "").strip()
    if not custom_msg:
        custom_msg = "📢 **تنبيه هام لجميع الأعضاء في المجموعة!**"
    else:
        custom_msg = f"📢 **تنبيه للجميع:**\n{custom_msg}"

    try:
        admins = bot.get_chat_administrators(chat_id)
        admin_mentions = [f"[{a.user.first_name}](tg://user?id={a.user.id})" for a in admins if not a.user.is_bot]
        mentions_text = " ".join(admin_mentions)
        bot.send_message(chat_id, f"{custom_msg}\n\n🔔 **إشارة للمشرفين والأعضاء:**\n{mentions_text}", parse_mode="Markdown")
    except Exception:
        bot.reply_to(message, "📢 **تنبيه لجميع أعضاء المجموعة!**")

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    for member in message.new_chat_members:
        bot.reply_to(message, f"👋 **أهلاً بك يا {member.first_name} في المجموعة!**\nيرجى الالتزام بالقوانين وعدم نشر الإعلانات.", parse_mode="Markdown")

@bot.message_handler(commands=['pin'])
def pin_message_cmd(message):
    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ يرجى الرد على الرسالة التي تريد تثبيتها.")
        return
    try:
        bot.pin_chat_message(message.chat.id, message.reply_to_message.message_id)
        bot.reply_to(message, "📌 تم تثبيت الرسالة بنجاح!")
    except Exception:
        bot.reply_to(message, "❌ تعذر التثبيت. تأكد من منح البوت صلاحيات الإشراف.")

@bot.message_handler(commands=['unpin'])
def unpin_message_cmd(message):
    try:
        bot.unpin_chat_message(message.chat.id)
        bot.reply_to(message, "📌 تم إلغاء التثبيت.")
    except Exception:
        pass

@bot.message_handler(commands=['warn'])
def manual_warn(message):
    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ رد على رسالة العضو لتحذيره.")
        return
    add_warning(message.chat.id, message.reply_to_message.from_user.id, message.reply_to_message.from_user.first_name, message)

@bot.message_handler(commands=['unwarn'])
def clear_warns(message):
    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ رد على رسالة العضو لمسح تحذيراته.")
        return
    chat_id = message.chat.id
    user_id = message.reply_to_message.from_user.id
    if chat_id in user_warnings and user_id in user_warnings[chat_id]:
        user_warnings[chat_id][user_id] = 0
    bot.reply_to(message, f"✅ تم تصفير سجل التحذيرات للـعضو {message.reply_to_message.from_user.first_name}.")

def add_warning(chat_id, user_id, user_name, message):
    if chat_id not in user_warnings:
        user_warnings[chat_id] = {}
    current_warns = user_warnings[chat_id].get(user_id, 0) + 1
    user_warnings[chat_id][user_id] = current_warns
    
    if current_warns >= 3:
        try:
            bot.ban_chat_member(chat_id, user_id)
            bot.reply_to(message, f"🚫 **تم حظر {user_name} لتجاوزه 3 تحذيرات.**")
            user_warnings[chat_id][user_id] = 0
        except Exception:
            bot.reply_to(message, f"⚠️ وصل {user_name} إلى (3/3) تحذيرات!")
    else:
        bot.reply_to(message, f"⚠️ **تنبيه لـ {user_name}!** ({current_warns}/3)")

@bot.message_handler(func=lambda m: True)
def handle_group_logic(message):
    if not message.text:
        return

    text = message.text.strip()
    chat_id = message.chat.id
    user_id = message.from_user.id
    user_name = message.from_user.first_name

    if text in ["تاك", "تاك للجميع", "تاغ", "تغ للجميع", "تاق"]:
        tag_all_cmd(message)
        return

    if message.reply_to_message and text == "تثبيت":
        try:
            bot.pin_chat_message(chat_id, message.reply_to_message.message_id)
            bot.reply_to(message, "📌 تم تثبيت الرسالة!")
            return
        except Exception:
            pass

    if "http://" in text or "https://" in text or "t.me/" in text or "telegram.me/" in text:
        try:
            bot.delete_message(chat_id, message.message_id)
            bot.send_message(chat_id, f"🚫 **ممنوع نشر الروابط والإعلانات هنا يا {user_name}!**")
            add_warning(chat_id, user_id, user_name, message)
            return
        except Exception:
            pass

    for bad_word in BAD_WORDS:
        if bad_word in text.lower():
            try:
                bot.delete_message(chat_id, message.message_id)
                bot.send_message(chat_id, f"🛑 **يرجى الالتزام بالأدب يا {user_name}!**")
                add_warning(chat_id, user_id, user_name, message)
                return
            except Exception:
                pass

    if text in AUTO_RESPONSES:
        bot.reply_to(message, AUTO_RESPONSES[text])

if __name__ == "__main__":
    keep_alive()
    bot.infinity_polling(skip_pending=True)
