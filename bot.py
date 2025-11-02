import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

latin_to_cyrillic = {
    'a': 'а', 'o': 'о', 'u': 'у', 'e': 'е', 'i': 'и',
    'A': 'А', 'O': 'О', 'U': 'У', 'E': 'Е', 'I': 'И',
    'b': 'б', 'd': 'д', 'f': 'ф', 'g': 'г', 'h': 'ҳ',
    'j': 'ж', 'k': 'к', 'l': 'л', 'm': 'м', 'n': 'н',
    'p': 'п', 'q': 'қ', 'r': 'р', 's': 'с', 't': 'т',
    'v': 'в', 'x': 'х', 'y': 'й', 'z': 'з', 'ʼ': 'ъ',
    'B': 'Б', 'D': 'Д', 'F': 'Ф', 'G': 'Г', 'H': 'Ҳ',
    'J': 'Ж', 'K': 'К', 'L': 'Л', 'M': 'М', 'N': 'Н',
    'P': 'П', 'Q': 'Қ', 'R': 'Р', 'S': 'С', 'T': 'Т',
    'V': 'В', 'X': 'Х', 'Y': 'Й', 'Z': 'З',
    'ch': 'ч', 'sh': 'ш', 'ng': 'нг', 'o‘': 'ў', 'g‘': 'ғ',
    'Ch': 'Ч', 'Sh': 'Ш', 'Ng': 'Нг', 'O‘': 'Ў', 'G‘': 'Ғ',
    'CH': 'Ч', 'SH': 'Ш', 'NG': 'НГ', 'O‘': 'Ў', 'G‘': 'Ғ',
}

cyrillic_to_latin = {v: k for k, v in latin_to_cyrillic.items()}
cyrillic_to_latin.update({
    'ч': 'ch', 'ш': 'sh', 'ў': 'o‘', 'ғ': 'g‘', 'қ': 'q', 'ҳ': 'h', 'ъ': 'ʼ',
    'Ч': 'Ch', 'Ш': 'Sh', 'Ў': 'O‘', 'Ғ': 'G‘', 'Қ': 'Q', 'Ҳ': 'H',
    'нг': 'ng', 'Нг': 'Ng', 'НГ': 'NG',
})

def latin_to_krill(text):
    i = 0
    result = []
    while i < len(text):
        if text[i:i+3].lower() in ['ng ', 'ng.', 'ng,', 'ng;', 'ng:']:
            result.append(latin_to_cyrillic.get(text[i:i+2], text[i:i+2]))
            i += 2
        elif text[i:i+2].lower() in ['ch', 'sh', 'o‘', 'g‘']:
            result.append(latin_to_cyrillic.get(text[i:i+2], text[i:i+2]))
            i += 2
        elif text[i:i+2].lower() == 'ng' and (i+2 == len(text) or text[i+2].isspace() or text[i+2] in '.,;:!?'):
            result.append(latin_to_cyrillic.get('ng', 'нг'))
            i += 2
        else:
            result.append(latin_to_cyrillic.get(text[i], text[i]))
            i += 1
    return ''.join(result)

def krill_to_latin(text):
    i = 0
    result = []
    while i < len(text):
        if text[i:i+2] in ['нг', 'Нг', 'НГ']:
            result.append(cyrillic_to_latin.get(text[i:i+2], text[i:i+2]))
            i += 2
        elif text[i:i+2] in ['ч', 'ш', 'ў', 'ғ', 'қ', 'ҳ']:
            result.append(cyrillic_to_latin.get(text[i:i+2], text[i:i+2]))
            i += 2
        elif text[i:i+2] in ['Ч', 'Ш', 'Ў', 'Ғ', 'Қ', 'Ҳ']:
            result.append(cyrillic_to_latin.get(text[i:i+2], text[i:i+2]))
            i += 2
        else:
            result.append(cyrillic_to_latin.get(text[i], text[i]))
            i += 1
    return ''.join(result)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Lotin → Krill", callback_data='to_krill')],
        [InlineKeyboardButton("Krill → Lotin", callback_data='to_latin')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "Salom! Men alifbo o‘zgartiruvchi botman.\n"
        "Quyidagi tugmalardan birini tanlang va matn yuboring:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data['mode'] = query.data
    mode_text = "Lotin → Krill" if query.data == 'to_krill' else "Krill → Lotin"
    await query.edit_message_text(f"Rejim: {mode_text}\nMatn yuboring:")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if 'mode' not in context.user_data:
        await update.message.reply_text("Iltimos, avval rejim tanlang!")
        return

    text = update.message.text
    mode = context.user_data['mode']

    if mode == 'to_krill':
        result = latin_to_krill(text)
    else:
        result = krill_to_latin(text)

    keyboard = [[InlineKeyboardButton("Nusxalash", callback_data=f'copy_{result}')]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"**Natija:**\n{result}",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def copy_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("Nusxalandi!", show_alert=True)

BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN topilmadi! Railway Variables ga qo'shing.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler, pattern='^(to_krill|to_latin)$'))
    app.add_handler(CallbackQueryHandler(copy_handler, pattern='^copy_'))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == '__main__':
    main()