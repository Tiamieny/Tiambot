# Telegram Bot - Command: /start
# Platform: Telebot Creator (typ) - https://telebotcreator.com
# Description: Starts the bot and asks user to select language.

# Inline keyboard for language selection
keyboard = {
    "inline_keyboard": [
        [{"text": "English", "callback_data": "lang_en"}],
        [{"text": "فارسی", "callback_data": "lang_fa"}]
    ]
}

bot.sendMessage(
    text="Please select your language",
    reply_markup=keyboard
)

# Set waiting state for name input after language is chosen
User.saveData("waiting_for_name", True, user=u)