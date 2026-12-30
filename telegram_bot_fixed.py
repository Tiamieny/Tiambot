# Telebot Creator - Wildcard command (*) - Fixed version
# Handles: callback queries (language, gender, orientation, age) + regular text messages
# Fixes: Profile works every time (waiting_for_menu reset after showing profile)
#        Removed "Back to Menu" button from profile message

# Age range definitions: (label, start_age, end_age, callback_prefix)
AGE_RANGES = [
    ("18/27", 18, 27, "range_18_27"),
    ("28/36", 28, 36, "range_28_36"),
    ("37/45", 37, 45, "range_37_45"),
    ("46/54", 46, 54, "range_46_54"),
    ("55/63", 55, 63, "range_55_63"),
    ("64/72", 64, 72, "range_64_72"),
    ("73/81", 73, 81, "range_73_81"),
    ("82/90", 82, 90, "range_82_90"),
    ("91/+99", 91, 99, "range_91_99"),
]

# --- Main menu function ---
def show_main_menu(user_id, c_chat_id):
    menu_keyboard = {
        "keyboard": [
            [{"text": "Settings"}],
            [{"text": "Profile"}],
            [{"text": "Find Person"}]
        ],
        "resize_keyboard": True,
        "one_time_keyboard": False
    }
    new_msg = bot.sendMessage(
        text="Main Menu\n\nChoose an option:",
        chat_id=c_chat_id,
        reply_markup=menu_keyboard
    )
    try:
        new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
    except Exception:
        new_msg_id = None
    if new_msg_id:
        User.saveData("main_menu_msg_id", new_msg_id, user=user_id)
    User.saveData("waiting_for_menu", True, user=user_id)

# --- Handle callback query (button press) ---
is_callback = (update_type == "callback_query")

if is_callback:
    cb_data = str(msg) if msg else ""

    chat_id = message.chat.id if hasattr(message, 'chat') else u
    message_id = message.message_id if hasattr(message, 'message_id') else None

    try:
        bot.answerCallbackQuery(call.id)
    except Exception:
        pass

    # Language selection
    if cb_data in ("lang_en", "lang_fa"):
        if message_id:
            bot.editMessageText(
                text="Please enter your name",
                chat_id=chat_id,
                message_id=message_id
            )
        else:
            bot.sendMessage("Please enter your name")
        User.saveData("waiting_for_name", True, user=u)
        User.saveData("bot_message_id", message_id, user=u)

    # Gender selection
    elif cb_data in ("gender_male", "gender_female", "gender_other"):
        gender_map = {
            "gender_male": "Male",
            "gender_female": "Female",
            "gender_other": "Other"
        }
        gender = gender_map.get(cb_data, "Unknown")
        User.saveData("gender", gender, user=u)
        User.saveData("waiting_for_name", False, user=u)
        User.saveData("waiting_for_gender", False, user=u)

        orientation_keyboard = {
            "inline_keyboard": [
                [{"text": "Girls", "callback_data": "orient_girls"}],
                [{"text": "Boys", "callback_data": "orient_boys"}],
                [{"text": "Both", "callback_data": "orient_both"}],
                [{"text": "Other", "callback_data": "orient_other"}]
            ]
        }

        if message_id:
            bot.editMessageText(
                text="Who are you interested in?",
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=orientation_keyboard
            )

    # Orientation selection
    elif cb_data in ("orient_girls", "orient_boys", "orient_both", "orient_other"):
        orient_map = {
            "orient_girls": "Girls",
            "orient_boys": "Boys",
            "orient_both": "Both",
            "orient_other": "Other"
        }
        orientation = orient_map.get(cb_data, "Unknown")
        User.saveData("orientation", orientation, user=u)
        User.saveData("waiting_for_gender", False, user=u)

        # Show age ranges (3x3 grid)
        keyboard_rows = []
        for i in range(0, len(AGE_RANGES), 3):
            row = []
            for j in range(3):
                if i + j < len(AGE_RANGES):
                    label, start_age, end_age, cb = AGE_RANGES[i + j]
                    row.append({"text": label, "callback_data": cb})
            keyboard_rows.append(row)

        age_range_keyboard = {"inline_keyboard": keyboard_rows}

        if message_id:
            bot.editMessageText(
                text="Select your age range",
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=age_range_keyboard
            )

    # Age range selection
    elif cb_data.startswith("range_"):
        selected_range = None
        for label, start_age, end_age, cb in AGE_RANGES:
            if cb == cb_data:
                selected_range = (label, start_age, end_age)
                break

        if selected_range:
            label, start_age, end_age = selected_range
            User.saveData("selected_age_range", f"{start_age}-{end_age}", user=u)
            User.saveData("waiting_for_age_range", True, user=u)
            User.saveData("age_range_start", start_age, user=u)
            User.saveData("age_range_end", end_age, user=u)

            # Show individual ages (up to 9) + back button
            ages = list(range(start_age, min(end_age + 1, start_age + 9)))
            keyboard_rows = []
            for i in range(0, len(ages), 3):
                row = []
                for j in range(3):
                    if i + j < len(ages):
                        age = ages[i + j]
                        row.append({"text": str(age), "callback_data": "age_" + str(age)})
                keyboard_rows.append(row)
            # Back button row
            keyboard_rows.append([{"text": "Back", "callback_data": "back_to_ranges"}])

            age_keyboard = {"inline_keyboard": keyboard_rows}

            if message_id:
                bot.editMessageText(
                    text="Select your age (" + label + ")",
                    chat_id=chat_id,
                    message_id=message_id,
                    reply_markup=age_keyboard
                )

    # Individual age selection
    elif cb_data.startswith("age_"):
        age_str = cb_data.replace("age_", "")
        try:
            age = int(age_str)
        except ValueError:
            age = 0
        User.saveData("user_age", age, user=u)
        User.saveData("waiting_for_age_range", False, user=u)

        if message_id:
            bot.editMessageText(
                text="Age selected: " + str(age) + "\n\nPlease send your profile photo",
                chat_id=chat_id,
                message_id=message_id
            )
        User.saveData("waiting_for_profile_photo", True, user=u)

    # Back to age ranges
    elif cb_data == "back_to_ranges":
        keyboard_rows = []
        for i in range(0, len(AGE_RANGES), 3):
            row = []
            for j in range(3):
                if i + j < len(AGE_RANGES):
                    label, start_age, end_age, cb = AGE_RANGES[i + j]
                    row.append({"text": label, "callback_data": cb})
            keyboard_rows.append(row)

        age_range_keyboard = {"inline_keyboard": keyboard_rows}

        if message_id:
            bot.editMessageText(
                text="Select your age range",
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=age_range_keyboard
            )

    # Back to main menu from profile (kept for safety, but button removed from profile UI)
    elif cb_data == "profile_back_to_menu":
        menu_keyboard = {
            "keyboard": [
                [{"text": "Settings"}],
                [{"text": "Profile"}],
                [{"text": "Find Person"}]
            ],
            "resize_keyboard": True,
            "one_time_keyboard": False
        }
        if message_id:
            try:
                bot.editMessageText(
                    text="Main Menu\n\nChoose an option:",
                    chat_id=chat_id,
                    message_id=message_id,
                    reply_markup=menu_keyboard
                )
            except Exception:
                pass
        User.saveData("waiting_for_menu", True, user=u)

    raise ReturnCommand

# --- Handle regular text/message ---
chat_id = message.chat.id if hasattr(message, 'chat') else u
waiting_for_name = User.getData("waiting_for_name", user=u)
waiting_for_photo = User.getData("waiting_for_profile_photo", user=u)
waiting_for_location = User.getData("waiting_for_location", user=u)
waiting_for_menu = User.getData("waiting_for_menu", user=u)

# Check if this is a photo message
is_photo = hasattr(message, 'photo') and message.photo

if waiting_for_photo and is_photo:
    # Save profile photo file_id (largest size is last in the array)
    photo_file_id = None
    try:
        photo_file_id = message.photo[-1].file_id
    except Exception:
        pass
    User.saveData("profile_photo_file_id", photo_file_id, user=u)
    User.saveData("waiting_for_profile_photo", False, user=u)

    # Delete the user's photo message to clean up the chat
    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    # Delete the previous bot message (don't edit - send new message for reply keyboard)
    bot_msg_id = User.getData("bot_message_id", user=u)
    if bot_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=bot_msg_id)
        except Exception:
            pass

    # Send new message with location request and reply keyboard at bottom of chat
    location_text = ("Profile saved!\n\n"
                     "To find people near you, we use your location. "
                     "This location is fully encrypted and secure. "
                     "You can choose to leave this blank, "
                     "but your chance of finding people nearby will be very low.")

    # Reply keyboard: send location or skip
    location_keyboard = {
        "keyboard": [
            [{"text": "Send Location", "request_location": True}],
            [{"text": "Skip"}]
        ],
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    new_msg = bot.sendMessage(
        text=location_text,
        chat_id=u,
        reply_markup=location_keyboard
    )
    # Save new message id for future edits
    try:
        new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
    except Exception:
        new_msg_id = None
    if new_msg_id:
        User.saveData("bot_message_id", new_msg_id, user=u)
    User.saveData("waiting_for_location", True, user=u)
    raise ReturnCommand

# Check if this is a location message
is_location = hasattr(message, 'location') and message.location

if waiting_for_location and is_location:
    # Save location (latitude + longitude)
    try:
        lat = message.location.latitude
        lon = message.location.longitude
    except Exception:
        lat = None
        lon = None
    User.saveData("user_latitude", lat, user=u)
    User.saveData("user_longitude", lon, user=u)
    User.saveData("waiting_for_location", False, user=u)

    # Delete the user's location message
    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    # Delete the previous bot message (location request)
    bot_msg_id = User.getData("bot_message_id", user=u)
    if bot_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=bot_msg_id)
        except Exception:
            pass

    # Show main menu directly (no confirmation message to keep chat clean)
    show_main_menu(u, chat_id)
    raise ReturnCommand

if waiting_for_location and msg == "Skip":
    # Delete the user's skip message
    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    User.saveData("waiting_for_location", False, user=u)

    # Delete the previous bot message (location request)
    bot_msg_id = User.getData("bot_message_id", user=u)
    if bot_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=bot_msg_id)
        except Exception:
            pass

    # Show main menu directly (no confirmation message to keep chat clean)
    show_main_menu(u, chat_id)
    raise ReturnCommand

# Handle menu button clicks
if waiting_for_menu and msg in ("Settings", "Profile", "Find Person"):
    User.saveData("waiting_for_menu", False, user=u)
    if msg == "Settings":
        bot.sendMessage("Settings menu coming soon!", chat_id=u)
        User.saveData("waiting_for_menu", True, user=u)
    elif msg == "Profile":
        profile_text = ("Your Profile\n\n"
                        "Name: " + str(User.getData("user_name", user=u)) + "\n"
                        "Age: " + str(User.getData("user_age", user=u)) + "\n"
                        "Gender: " + str(User.getData("gender", user=u)) + "\n"
                        "Orientation: " + str(User.getData("orientation", user=u)) + "\n"
                        "Location: " + str(User.getData("user_latitude", user=u)) + ", " + str(User.getData("user_longitude", user=u)))
        profile_keyboard = {
            "inline_keyboard": [
                [{"text": "Blacklist", "callback_data": "profile_blacklist"}],
                [{"text": "Edit Profile", "callback_data": "profile_edit"}]
                # Removed: "Back to Menu" button as requested
            ]
        }
        # Send profile photo with caption and inline keyboard
        photo_file_id = User.getData("profile_photo_file_id", user=u)
        if photo_file_id:
            bot.sendPhoto(
                photo=photo_file_id,
                caption=profile_text,
                chat_id=u,
                reply_markup=profile_keyboard
            )
        else:
            bot.sendMessage(
                text=profile_text,
                chat_id=u,
                reply_markup=profile_keyboard
            )
        # IMPORTANT FIX: Re-enable menu waiting so Profile works every time
        User.saveData("waiting_for_menu", True, user=u)
    elif msg == "Find Person":
        bot.sendMessage("Find Person feature coming soon!", chat_id=u)
        User.saveData("waiting_for_menu", True, user=u)
    raise ReturnCommand

if waiting_for_name:
    name = msg
    User.saveData("user_name", name, user=u)
    User.saveData("waiting_for_name", False, user=u)

    # Delete the user's message to clean up the chat
    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    # Edit the bot's previous message to ask for gender
    bot_msg_id = User.getData("bot_message_id", user=u)
    gender_keyboard = {
        "inline_keyboard": [
            [{"text": "Male", "callback_data": "gender_male"}],
            [{"text": "Female", "callback_data": "gender_female"}],
            [{"text": "Other", "callback_data": "gender_other"}]
        ]
    }

    if bot_msg_id:
        bot.editMessageText(
            text="Select your gender",
            chat_id=u,
            message_id=bot_msg_id,
            reply_markup=gender_keyboard
        )
    else:
        bot.sendMessage("Select your gender", reply_markup=gender_keyboard)

    User.saveData("waiting_for_gender", True, user=u)
    raise ReturnCommand

# Default response for any other message
bot.sendMessage("Please use /start to begin.")