"""All user-facing strings in Uzbek."""

WELCOME_MSG = (
    "👋 Assalomu alaykum, {first_name}!\n\n"
    "Men — R.I.Z.E, sizning AI yordamchingiz.\n"
    "Menga to'g'ridan-to'g'ri yozing, javob beraman.\n\n"
    "Yaqin orada:\n"
    "📅 Google Kalendar\n"
    "✉️ Gmail\n"
    "📁 Google Drive\n\n"
    "Pastdagi tugmalar — tezkor harakatlar uchun."
)

SETTINGS_MSG = (
    "⚙️ Sozlamalar\n\n"
    "👤 Profil:\n"
    "ID: {telegram_id}\n"
    "Ism: {full_name}\n"
    "Username: {username_display}\n"
    "Til: 🇺🇿 O'zbekcha\n"
    "Ro'yxatdan o'tgan: {created_at}"
)

HELP_MSG = (
    "ℹ️ Yordam\n\n"
    "R.I.Z.E — AI asosida ishlaydigan Telegram yordamchi bot.\n\n"
    "Foydalanish:\n"
    "Shunchaki menga yozing, men javob beraman.\n\n"
    "Buyruqlar:\n"
    "/start — botni qayta ishga tushirish\n"
    "/help — yordam\n"
    "/settings — profil\n\n"
    "Savol yoki taklif bo'lsa: @{support_username}\n\n"
    "Versiya: {app_version}"
)

COMING_SOON = "🔒 Bu funksiya tez orada qo'shiladi"

FEATURE_HELP_CALENDAR = (
    "📅 *Calendar*\n\n"
    "Menga oddiy gap bilan ayting, men o'zim qo'shaman:\n\n"
    "• _Ertaga 15:00 ga Davron bilan uchrashuv qo'sh, 30 daqiqa_\n"
    "• _Yakshanba 10:00 da yig'ilish bor_\n"
    "• _Mening yaqin uchrashuvlarimni ko'rsat_\n"
    "• _Bugun nima rejam bor?_\n\n"
    "Eslatma Google Calendar app/email orqali avtomatik keladi (10 daqiqa oldin)."
)

FEATURE_HELP_GMAIL = (
    "✉️ *Gmail*\n\n"
    "Misol:\n\n"
    "• _ahmed@example.com ga 'Salom, ertaga uchrashamizmi?' deb xat yubor_\n"
    "• _Oxirgi 5 ta xatimni ko'rsat_\n"
    "• _Bossimdan kelgan oxirgi emailni ko'rsat_"
)

FEATURE_HELP_DRIVE = (
    "💾 *Drive*\n\n"
    "Misol:\n\n"
    "• _eslatma.txt nomi bilan saqla: TODO ro'yxati 1. Sotuv 2. Hisobot_\n"
    "• _'hisobot' so'zli fayllarimni topib ber_\n\n"
    "Eslatma: bot faqat o'zi yaratgan fayllarni ko'ra oladi."
)

RATE_LIMITED_MSG = "⏱ Juda tez yozyapsiz. Iltimos, biroz kuting va qayta urinib ko'ring."

GENERIC_ERROR_MSG = (
    "⚠️ Kutilmagan xato yuz berdi. Iltimos, qayta urinib ko'ring.\n"
    "Agar muammo davom etsa, /start bosing."
)

AI_UNAVAILABLE_MSG = "⚠️ AI hozir mavjud emas. Iltimos, biroz vaqtdan keyin qayta urinib ko'ring."

NON_TEXT_MSG = (
    "Hozir men faqat matn va ovoz bilan ishlayman.\nRasm va fayllar yaqin orada qo'shiladi."
)

VOICE_LISTENING_MSG = "🎙 Eshityapman..."
VOICE_TRANSCRIBED_PREFIX = "🎙 Sizning ovozingiz: "
VOICE_ERROR_MSG = "⚠️ Ovozni tushunolmadim. Iltimos, qayta urinib ko'ring yoki matn yozing."

GOOGLE_LINK_PROMPT = (
    "🔐 Google akkauntingizni ulash uchun pastdagi havoladan o'ting:\n\n"
    "{url}\n\n"
    "Ruxsat berganingizdan so'ng, brauzerda muvaffaqiyat sahifasi ko'rinadi va shu yerga "
    "qaytishingiz mumkin. Havola 10 daqiqada amal qiladi."
)
GOOGLE_NOT_CONFIGURED_MSG = (
    "⚠️ Google integratsiyasi hozir sozlanmagan. Administrator bilan bog'laning."
)
GOOGLE_ALREADY_CONNECTED_MSG = (
    "✅ Sizning Google akkauntingiz allaqachon ulangan.\n"
    "Boshqa akkauntga ulash uchun /disconnect yuboring, keyin qayta urinib ko'ring."
)
GOOGLE_DISCONNECTED_MSG = "✅ Google akkaunti uzildi."
GOOGLE_NOTHING_TO_DISCONNECT = "ℹ️ Hech qanday Google akkaunti ulanmagan."
GOOGLE_LINKED_LABEL = "🟢 Bog'langan"
GOOGLE_UNLINKED_LABEL = "⚪️ Bog'lanmagan"

REMINDER_MSG = "🔔 *{minutes} daqiqadan keyin uchrashuvingiz bor*\n\n" "📌 {title}\n" "🕒 {time}"

CLEAR_CONFIRM_MSG = "🧹 Suhbat tarixini o'chirishga aminmisiz?"
CLEAR_DONE_MSG = "✨ Suhbat tarixi tozalandi. Yangi suhbatni boshlashingiz mumkin."
CLEAR_CANCELLED_MSG = "Bekor qilindi."

# Action panel button labels
BTN_CALENDAR = "📅 Calendar"
BTN_GMAIL = "✉️ Gmail"
BTN_DRIVE = "💾 Drive"
BTN_GOOGLE_LINK = "🔐 Google ulash"
BTN_HELP = "💡 Yordam"
BTN_CLEAR = "🧹 Tarixni tozalash"

# Confirm buttons
BTN_CONFIRM_YES = "✅ Ha, tozalash"
BTN_CONFIRM_NO = "❌ Yo'q"

USERNAME_NONE = "yo'q"
