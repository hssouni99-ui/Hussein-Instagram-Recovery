import os
import re
import logging
import requests
import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton

TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not TOKEN:
    raise RuntimeError("Set BOT_TOKEN in your hosting environment.")

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")
logging.basicConfig(level=logging.INFO)

WELCOME = (
    "👋 أهلاً بك في <b>Hussein Instagram Recovery</b>\n\n"
    "أساعدك في فحص ظهور الحساب للعامة، فهم رسالة التعطيل، "
    "وتجهيز مسودة استئناف.\n\n"
    "⚠️ لا أستطيع فك الحظر أو تأكيد حالة التعطيل من اسم المستخدم وحده."
)

def menu():
    m = ReplyKeyboardMarkup(resize_keyboard=True)
    m.row(KeyboardButton("🔍 فحص حساب"), KeyboardButton("📝 تجهيز استئناف"))
    m.row(KeyboardButton("ℹ️ المساعدة"), KeyboardButton("🔗 الاستئناف الرسمي"))
    return m

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(message.chat.id, WELCOME, reply_markup=menu())

@bot.message_handler(commands=["help"])
def help_cmd(message):
    bot.reply_to(message,
        "الأوامر المتاحة:\n"
        "/check - فحص ظهور الحساب للعامة\n"
        "/appeal - تجهيز مسودة استئناف\n"
        "/help - المساعدة\n\n"
        "لا ترسل كلمة المرور أو رمز التحقق.")

@bot.message_handler(commands=["check"])
def check_cmd(message):
    msg = bot.reply_to(message, "أرسل اسم المستخدم فقط، مثال: @username")
    bot.register_next_step_handler(msg, check_username)

def check_username(message):
    username = message.text.strip().lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
        bot.reply_to(message, "اسم المستخدم غير صالح. أرسل اليوزر فقط بدون رابط.")
        return
    url = f"https://www.instagram.com/{username}/"
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=12,
                         allow_redirects=True)
        if r.status_code == 200 and "instagram.com" in r.url:
            result = "الرابط استجاب، وقد تكون صفحة الحساب متاحة للعامة."
        elif r.status_code in (404, 410):
            result = "لم أتمكن من العثور على صفحة عامة بهذا اليوزر."
        elif r.status_code in (401, 403, 429):
            result = "إنستغرام قيّد طلب الفحص أو طلب تسجيل الدخول؛ النتيجة غير حاسمة."
        else:
            result = f"استجابة غير حاسمة من إنستغرام (HTTP {r.status_code})."
    except requests.RequestException:
        result = "تعذر الوصول إلى إنستغرام حالياً؛ حاول لاحقاً."
    bot.reply_to(message,
        f"🔎 نتيجة فحص @{username}\n\n{result}\n\n"
        "⚠️ هذه ليست نتيجة رسمية لحالة الحظر. قد يكون الحساب خاصاً أو محذوفاً "
        "أو مغيراً لليوزر أو أن إنستغرام منع الفحص.")

@bot.message_handler(commands=["appeal"])
def appeal_cmd(message):
    msg = bot.reply_to(message,
        "أرسل نص رسالة التعطيل الظاهرة لك (من دون كلمة مرور أو رموز تحقق).")
    bot.register_next_step_handler(msg, draft_appeal)

def draft_appeal(message):
    details = message.text.strip()
    if len(details) < 5:
        bot.reply_to(message, "النص قصير. أرسل رسالة التعطيل كما تظهر لك.")
        return
    draft = (
        "مرحباً فريق Instagram،\n\n"
        "أرجو مراجعة القرار المتعلق بتعطيل حسابي. أعتقد أن القرار قد يكون ناتجاً "
        "عن خطأ، وأرغب في معرفة السبب ومراجعة الحساب وفقاً لإرشادات المجتمع "
        "وشروط الاستخدام. أنا مستعد لتقديم أي معلومات تحقق مطلوبة عبر قنوات "
        "Instagram الرسمية.\n\n"
        "رسالة التعطيل الظاهرة:\n"
        f"{details[:1200]}\n\n"
        "شكراً لكم."
    )
    bot.send_message(message.chat.id,
        "📝 هذه مسودة أولية قابلة للتعديل، وليست ضماناً لقبول الاستئناف:\n\n" + draft)

@bot.message_handler(func=lambda m: m.text == "🔍 فحص حساب")
def menu_check(message):
    check_cmd(message)

@bot.message_handler(func=lambda m: m.text == "📝 تجهيز استئناف")
def menu_appeal(message):
    appeal_cmd(message)

@bot.message_handler(func=lambda m: m.text == "ℹ️ المساعدة")
def menu_help(message):
    help_cmd(message)

@bot.message_handler(func=lambda m: m.text == "🔗 الاستئناف الرسمي")
def official(message):
    bot.reply_to(message,
        "استخدم مركز مساعدة Instagram الرسمي:\n"
        "https://help.instagram.com/\n\n"
        "لا تشارك كلمة المرور أو رموز التحقق مع أي جهة.")

@bot.message_handler(func=lambda m: True)
def fallback(message):
    bot.reply_to(message, "استخدم /check لفحص ظهور الحساب أو /appeal لتجهيز مسودة.")

if __name__ == "__main__":
    logging.info("Hussein Instagram Recovery started")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
