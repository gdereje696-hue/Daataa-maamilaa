import telebot
from telebot import types

# ====== TOKEN BOT KEETII AS JALATTI GALCHI ======
API_TOKEN = '8983716076:AAGEsOyvhBRGHVb1-nvXYEcBVcFvLnUPS3Q'
bot = telebot.TeleBot(API_TOKEN)

# Kuusaa daataa maamiloota (Database temporary)
daataa_maamiloota = {}

# Haala hojii maamilaa to'achuuf (User states)
user_step = {}
user_data = {}

# Menuu fiduuf
def main_menu():
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton('👤 Maamila Haaraa Galmeessi')
    btn2 = types.KeyboardButton('🔍 Lakk Bilbilaan Barbaadi')
    btn3 = types.KeyboardButton('📊 Gabaasa Biiroo Hunda')
    markup.add(btn1, btn2, btn3)
    return markup

# Bot yeroo /start jedhamu
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "👋 Akkam Dereje, Gara Bot Hordoffii Fayiila Biirootti Simatteetta!\n\nMaal gochuu barbaadda? Filannoo gadii tuqi:", reply_markup=main_menu())

# Jalqaba galmeessaa
@bot.message_handler(func=lambda message: message.text == '👤 Maamila Haaraa Galmeessi')
def start_registration(message):
    chat_id = message.chat.id
    user_step[chat_id] = 'maqaa'
    bot.send_message(chat_id, "📝 Maaloo maqaa guutuu maamilaa galchi:")

# Barbaachaa (Search) jalqabuuf
@bot.message_handler(func=lambda message: message.text == '🔍 Lakk Bilbilaan Barbaadi')
def start_search(message):
    chat_id = message.chat.id
    user_step[chat_id] = 'search_bilbila'
    bot.send_message(chat_id, "🔍 Maaloo lakkoofsa bilbilaa maamila barbaadduu galchi (Fakkeenya: 0912...):")

# Gabaasa guutuu agarsiisuuf
@bot.message_handler(func=lambda message: message.text == '📊 Gabaasa Biiroo Hunda')
def show_report(message):
    chat_id = message.chat.id
    if not daataa_maamiloota:
        bot.send_message(chat_id, "📭 Kuusaa daataa keessan keessa maamilli galmaaye tokkollee hin jiru.")
        return
    
    hojjetame = sum(1 for m in daataa_maamiloota.values() if m['haala'] == 'Hojjetame')
    hin_hojjetamin = sum(1 for m in daataa_maamiloota.values() if m['haala'] == 'Hin Hojjetamin')
    
    gabaasa = f"📊 **Gabaasa Guutuu Biiroo:**\n\n"
    gabaasa += f"🟢 Fayiila Hojjetame: {hojjetame}\n"
    gabaasa += f"🟡 Fayiila Hin Hojjetamin: {hin_hojjetamin}\n"
    gabaasa += f"🗂 Ida'ama Maamiltootaa: {len(daataa_maamiloota)}\n"
    
    bot.send_message(chat_id, gabaasa, parse_mode='Markdown')

# Ergaa hunda fudhatanii to'achuu
@bot.message_handler(func=lambda message: True, content_types=['text', 'document', 'photo'])
def handle_all_steps(message):
    chat_id = message.chat.id
    step = user_step.get(chat_id)

    if not step:
        return

    if step == 'maqaa':
        user_data[chat_id] = {'maqaa': message.text}
        user_step[chat_id] = 'bilbila'
        bot.send_message(chat_id, "📱 Maaloo lakkoofsa bilbilaa maamilaa galchi:")
        
    elif step == 'bilbila':
        bilbila = message.text.strip()
        user_data[chat_id]['bilbila'] = bilbila
        user_step[chat_id] = 'haala'
        
        markup = types.InlineKeyboardMarkup()
        btn_h = types.InlineKeyboardButton("🟢 Hojjetame (Completed)", callback_data=f"status_Hojjetame_{bilbila}")
        btn_nh = types.InlineKeyboardButton("🟡 Hin Hojjetamin (Pending)", callback_data=f"status_Hin Hojjetamin_{bilbila}")
        markup.add(btn_h, btn_nh)
        
        bot.send_message(chat_id, "📊 Haala fayiila maamila kanaa filadhu:", reply_markup=markup)

    elif step == 'search_bilbila':
        bilbila_search = message.text.strip()
        user_step[chat_id] = None
        
        if bilbila_search in daataa_maamiloota:
            m = daataa_maamiloota[bilbila_search]
            haala_bifa = "🟢 HOJJETAMEERA" if m['haala'] == 'Hojjetame' else "🟡 HIN HOJJETAMNE (PENDING)"
            
            gabaasa_m = f"🔍 **Maamila Argame:**\n\n"
            gabaasa_m += f"👤 Maqaa: {m['maqaa']}\n"
            gabaasa_m += f"📱 Bilbila: {m['bilbila']}\n"
            gabaasa_m += f"📊 Haala Fayiilaa: {haala_bifa}\n"
            
            markup = types.InlineKeyboardMarkup()
            jijjiiri_btn = types.InlineKeyboardButton("🔄 Haala Hojii Jijjiiri", callback_data=f"jijjiiri_{bilbila_search}")
            markup.add(jijjiiri_btn)
            
            bot.send_message(chat_id, gabaasa_m, reply_markup=markup, parse_mode='Markdown')
        else:
            bot.send_message(chat_id, "❌ Maamilli lakkoofsa bilbila kanaan galmaa'e hin argamne!", reply_markup=main_menu())

# Inline Button Callback
@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    chat_id = call.message.chat.id
    data = call.data.split('_')
    
    if data[0] == 'status':
        haala_filatame = data[1]
        bilbila_maamilaa = data[2]
        
        daataa_maamiloota[bilbila_maamilaa] = {
            'maqaa': user_data[chat_id]['maqaa'],
            'bilbila': bilbila_maamilaa,
            'haala': haala_filatame
        }
        
        user_step[chat_id] = None
        bot.answer_callback_query(call.id, "Galmeen xumurameera!")
        bot.send_message(chat_id, f"✅ Maamilli bifa kanaan galmeeffameera:\n\n👤 Maqaa: {user_data[chat_id]['maqaa']}\n📱 Bilbila: {bilbila_maamilaa}\n📊 Status: {haala_filatame}", reply_markup=main_menu())

    elif data[0] == 'jijjiiri':
        bilbila_j = data[1]
        if daataa_maamiloota[bilbila_j]['haala'] == 'Hojjetame':
            daataa_maamiloota[bilbila_j]['haala'] = 'Hin Hojjetamin'
        else:
            daataa_maamiloota[bilbila_j]['haala'] = 'Hojjetame'
            
        haala_haaraa = daataa_maamiloota[bilbila_j]['haala']
        bot.answer_callback_query(call.id, "Haalli fayiilaa jijjiurameera!")
        bot.send_message(chat_id, f"🔄 Haalli fayiila maamila ({daataa_maamiloota[bilbila_j]['maqaa']}) gara **{haala_haaraa}** tti jijjiirameera.", reply_markup=main_menu(), parse_mode='Markdown')

bot.polling(none_stop=True)
