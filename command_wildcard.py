# Telegram Bot - Command: * (Wildcard)
# Platform: Telebot Creator (typ) - https://telebotcreator.com
# Description: Handles all callback queries and regular text messages.
#              Full bot logic: registration, profile, edit, like system, settings.

# ---------------------------------------------------------------------------
# Age range definitions: (label, start_age, end_age, callback_prefix)
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Like system helpers
# ---------------------------------------------------------------------------
def get_likes_count(user_id):
    return User.getData("profile_likes", user=user_id) or 0

def has_user_liked(liker_id, target_id):
    my_likes = User.getData("my_likes", user=liker_id) or {}
    if not isinstance(my_likes, dict):
        my_likes = {}
    return bool(my_likes.get(str(target_id), False))

def toggle_like(liker_id, target_id):
    # Cannot like yourself
    if liker_id == target_id:
        return "self", get_likes_count(target_id)

    my_likes = User.getData("my_likes", user=liker_id) or {}
    if not isinstance(my_likes, dict):
        my_likes = {}

    key = str(target_id)
    current_likes = User.getData("profile_likes", user=target_id) or 0
    liked_by = User.getData("liked_by", user=target_id) or []
    if not isinstance(liked_by, list):
        liked_by = []

    if my_likes.get(key, False):
        # Unlike
        my_likes[key] = False
        current_likes = max(0, current_likes - 1)
        if liker_id in liked_by:
            liked_by.remove(liker_id)
        action = "unliked"
    else:
        # Like
        my_likes[key] = True
        current_likes += 1
        if liker_id not in liked_by:
            liked_by.append(liker_id)
        action = "liked"

    User.saveData("my_likes", my_likes, user=liker_id)
    User.saveData("profile_likes", current_likes, user=target_id)
    User.saveData("liked_by", liked_by, user=target_id)
    return action, current_likes

# ---------------------------------------------------------------------------
# Settings helpers
# ---------------------------------------------------------------------------
SETTING_ITEMS = [
    ("setting_photo", "ارسال عکس", "setting_photo"),
    ("setting_voice", "ارسال ویس", "setting_voice"),
    ("setting_music", "ارسال اهنگ", "setting_music"),
    ("setting_video", "ارسال فیلم", "setting_video"),
]

def get_setting(user_id, key):
    val = User.getData(key, user=user_id)
    return True if val is None else bool(val)

def toggle_setting(user_id, key):
    current = get_setting(user_id, key)
    User.saveData(key, not current, user=user_id)
    return not current

# ---------------------------------------------------------------------------
# Main menu function
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Show settings menu (delete old + send new with updated emoji)
# ---------------------------------------------------------------------------
def show_settings(user_id, c_chat_id):
    rows = []
    for key, label, _ in SETTING_ITEMS:
        enabled = get_setting(user_id, key)
        mark = "✅" if enabled else "❌"
        rows.append([{"text": mark + " " + label, "callback_data": key}])
    rows.append([{"text": "🔙 Back to Menu", "callback_data": "settings_back"}])

    settings_keyboard = {"inline_keyboard": rows}

    # Delete previous settings message if exists
    msg_id = User.getData("settings_msg_id", user=user_id)
    if msg_id:
        try:
            bot.editMessageText(
                text="⚙️ Settings\n\nChoose what to allow in anonymous chat:",
                chat_id=c_chat_id,
                message_id=msg_id,
                reply_markup=settings_keyboard
            )
            User.saveData("settings_msg_id", msg_id, user=user_id)
            return
        except Exception:
            try:
                bot.editMessageReplyMarkup(
                    chat_id=c_chat_id,
                    message_id=msg_id,
                    reply_markup=settings_keyboard
                )
                User.saveData("settings_msg_id", msg_id, user=user_id)
                return
            except Exception:
                pass

    new_msg = bot.sendMessage(
        text="⚙️ Settings\n\nChoose what to allow in anonymous chat:",
        chat_id=c_chat_id,
        reply_markup=settings_keyboard
    )
    try:
        new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
    except Exception:
        new_msg_id = None
    if new_msg_id:
        User.saveData("settings_msg_id", new_msg_id, user=user_id)

# ---------------------------------------------------------------------------
# Show profile (send new or edit existing message)
# ---------------------------------------------------------------------------
def show_profile(user_id, c_chat_id, message_id=None, viewer_id=None):
    if viewer_id is None:
        viewer_id = user_id
    is_owner = (viewer_id == user_id)

    likes_count = get_likes_count(user_id)
    
    # Build location string: Country, State, City (English)
    country = User.getData("user_country", user=user_id)
    state = User.getData("user_state", user=user_id)
    city = User.getData("user_city", user=user_id)

    loc_parts = [x for x in [country, state, city] if x]
    if loc_parts:
        loc_str = ", ".join(loc_parts)
    else:
        lat = User.getData("user_latitude", user=user_id)
        lon = User.getData("user_longitude", user=user_id)
        if lat is not None and lon is not None:
            loc_str = str(lat) + ", " + str(lon)
        else:
            loc_str = "Not specified"

    profile_text = ("Your Profile\n\n"
                    "Name: " + str(User.getData("user_name", user=user_id)) + "\n"
                    "Age: " + str(User.getData("user_age", user=user_id)) + "\n"
                    "Gender: " + str(User.getData("gender", user=user_id)) + "\n"
                    "Orientation: " + str(User.getData("orientation", user=user_id)) + "\n"
                    "Location: " + loc_str)

    keyboard_rows = [
        [{"text": "Edit Profile", "callback_data": "profile_edit"}],
        [{"text": "BlackList", "callback_data": "profile_blacklist"}]
    ]

    if not is_owner:
        already_liked = has_user_liked(viewer_id, user_id)
        like_btn_text = "💔 Unlike" if already_liked else "❤️ Like"
        keyboard_rows.append([{"text": like_btn_text, "callback_data": "profile_like"}, {"text": "❤️ " + str(likes_count) + " likes", "callback_data": "profile_likes_count"}])
    else:
        keyboard_rows.append([{"text": "❤️ " + str(likes_count) + " likes", "callback_data": "profile_likes_count"}])

    profile_keyboard = {"inline_keyboard": keyboard_rows}
    photo_file_id = User.getData("profile_photo_file_id", user=user_id)
    msg_type = "photo" if photo_file_id else "text"

    if message_id:
        if msg_type == "photo":
            try:
                bot.editMessageCaption(
                    caption=profile_text,
                    chat_id=c_chat_id,
                    message_id=message_id,
                    reply_markup=profile_keyboard
                )
                User.saveData("profile_message_type", "photo", user=user_id)
                return
            except Exception:
                pass
        else:
            try:
                bot.editMessageText(
                    text=profile_text,
                    chat_id=c_chat_id,
                    message_id=message_id,
                    reply_markup=profile_keyboard
                )
                User.saveData("profile_message_type", "text", user=user_id)
                return
            except Exception:
                pass
        try:
            bot.deleteMessage(chat_id=c_chat_id, message_id=message_id)
        except Exception:
            pass

    if photo_file_id:
        new_msg = bot.sendPhoto(
            photo=photo_file_id,
            caption=profile_text,
            chat_id=c_chat_id,
            reply_markup=profile_keyboard
        )
        User.saveData("profile_message_type", "photo", user=user_id)
    else:
        new_msg = bot.sendMessage(
            text=profile_text,
            chat_id=c_chat_id,
            reply_markup=profile_keyboard
        )
        User.saveData("profile_message_type", "text", user=user_id)

    try:
        new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
    except Exception:
        new_msg_id = None
    if new_msg_id:
        User.saveData("bot_message_id", new_msg_id, user=user_id)

# ---------------------------------------------------------------------------
# Handle callback query (button press)
# ---------------------------------------------------------------------------
is_callback = (update_type == "callback_query")

if is_callback:
    # Extract cb_data safely for Telebot Creator
    cb_data = ""
    if hasattr(msg, 'data'):
        cb_data = str(msg.data).strip()
    elif hasattr(msg, 'callback_query') and hasattr(msg.callback_query, 'data'):
        cb_data = str(msg.callback_query.data).strip()
    elif msg:
        cb_data = str(msg).strip()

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

    # Orientation selection (registration OR edit)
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
        User.saveData("waiting_for_orientation_edit", False, user=u)

        if User.getData("waiting_for_orientation_edit_temp", user=u):
            User.saveData("waiting_for_orientation_edit_temp", False, user=u)
            bot_msg_id = User.getData("bot_message_id", user=u)
            show_profile(u, chat_id, bot_msg_id if bot_msg_id else message_id, viewer_id=u)
        else:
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

    # Age range selection (registration OR edit)
    elif cb_data.startswith("range_"):
        selected_range = None
        for label, start_age, end_age, cb in AGE_RANGES:
            if cb == cb_data:
                selected_range = (label, start_age, end_age)
                break

        if selected_range:
            label, start_age, end_age = selected_range
            User.saveData("selected_age_range", f"{start_age}-{end_age}", user=u)
            User.saveData("age_range_start", start_age, user=u)
            User.saveData("age_range_end", end_age, user=u)

            if User.getData("waiting_for_edit_age_range", user=u):
                User.saveData("waiting_for_edit_age_range", False, user=u)
                User.saveData("waiting_for_edit_individual_age", True, user=u)
            else:
                User.saveData("waiting_for_age_range", True, user=u)

            ages = list(range(start_age, min(end_age + 1, start_age + 9)))
            keyboard_rows = []
            for i in range(0, len(ages), 3):
                row = []
                for j in range(3):
                    if i + j < len(ages):
                        age = ages[i + j]
                        row.append({"text": str(age), "callback_data": "age_" + str(age)})
                keyboard_rows.append(row)
            keyboard_rows.append([{"text": "Back", "callback_data": "back_to_ranges"}])

            age_keyboard = {"inline_keyboard": keyboard_rows}

            if message_id:
                bot.editMessageText(
                    text="Select your age (" + label + ")",
                    chat_id=chat_id,
                    message_id=message_id,
                    reply_markup=age_keyboard
                )

    # Individual age selection (registration OR edit)
    elif cb_data.startswith("age_"):
        age_str = cb_data.replace("age_", "")
        try:
            age = int(age_str)
        except ValueError:
            age = 0
        User.saveData("user_age", age, user=u)

        if User.getData("waiting_for_edit_individual_age", user=u):
            User.saveData("waiting_for_edit_individual_age", False, user=u)
            User.saveData("waiting_for_age_range", False, user=u)
            bot_msg_id = User.getData("bot_message_id", user=u)
            show_profile(u, chat_id, bot_msg_id if bot_msg_id else message_id, viewer_id=u)
        else:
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

    # Settings toggle (robust match + delete+resend for emoji update)
    elif cb_data.startswith("setting_"):
        new_state = toggle_setting(u, cb_data)
        mark = "✅" if new_state else "❌"
        label_map = {
            "setting_photo": "ارسال عکس",
            "setting_voice": "ارسال ویس",
            "setting_music": "ارسال اهنگ",
            "setting_video": "ارسال فیلم",
        }
        try:
            bot.answerCallbackQuery(call.id, text=mark + " " + label_map.get(cb_data, cb_data))
        except Exception:
            pass

        # Delete previous settings message and show updated one
        old_settings_id = User.getData("settings_msg_id", user=u)
        show_settings(u, chat_id, old_settings_id)

    # Settings back to menu
    elif cb_data == "settings_back":
        old_settings_id = User.getData("settings_msg_id", user=u)
        if old_settings_id:
            try:
                bot.deleteMessage(chat_id=u, message_id=old_settings_id)
            except Exception:
                pass
        show_main_menu(u, chat_id)

    # BlackList - placeholder
    elif cb_data == "profile_blacklist":
        bot.sendMessage("BlackList feature coming soon!", chat_id=chat_id)

    # Like count button - just show count via answer callback
    elif cb_data == "profile_likes_count":
        likes_count = get_likes_count(u)
        try:
            bot.answerCallbackQuery(call.id, text="❤️ This profile has " + str(likes_count) + " likes", show_alert=True)
        except Exception:
            pass

    # Like / Unlike profile (cannot like yourself)
    elif cb_data == "profile_like":
        action, new_count = toggle_like(u, u)
        if action == "self":
            try:
                bot.answerCallbackQuery(call.id, text="❌ You cannot like yourself!", show_alert=True)
            except Exception:
                pass
        else:
            try:
                if action == "liked":
                    bot.answerCallbackQuery(call.id, text="❤️ You liked this profile!")
                else:
                    bot.answerCallbackQuery(call.id, text="💔 You unliked this profile!")
            except Exception:
                pass
            bot_msg_id = User.getData("bot_message_id", user=u)
            show_profile(u, chat_id, bot_msg_id if bot_msg_id else message_id, viewer_id=u)

    # Edit Profile - show edit options
    elif cb_data == "profile_edit":
        edit_keyboard = {
            "inline_keyboard": [
                [{"text": "Edit Name", "callback_data": "edit_name"}],
                [{"text": "Edit Orientation", "callback_data": "edit_orientation"}],
                [{"text": "Edit Photo", "callback_data": "edit_photo"}],
                [{"text": "Edit Age", "callback_data": "edit_age"}],
                [{"text": "Back to Profile", "callback_data": "back_to_profile"}]
            ]
        }
        if message_id:
            try:
                bot.deleteMessage(chat_id=chat_id, message_id=message_id)
            except Exception:
                pass
        new_msg = bot.sendMessage(
            text="What do you want to edit?",
            chat_id=chat_id,
            reply_markup=edit_keyboard
        )
        try:
            new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
        except Exception:
            new_msg_id = None
        if new_msg_id:
            User.saveData("bot_message_id", new_msg_id, user=u)
            User.saveData("profile_message_type", "text", user=u)

    # Edit Name - ask for new name
    elif cb_data == "edit_name":
        if message_id:
            try:
                bot.deleteMessage(chat_id=chat_id, message_id=message_id)
            except Exception:
                pass
        new_msg = bot.sendMessage(
            text="Please enter your new name",
            chat_id=chat_id,
            reply_markup={"keyboard": [], "resize_keyboard": True, "one_time_keyboard": True}
        )
        try:
            new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
        except Exception:
            new_msg_id = None
        if new_msg_id:
            User.saveData("bot_message_id", new_msg_id, user=u)
        User.saveData("waiting_for_edit_name", True, user=u)

    # Edit Orientation - show orientation options
    elif cb_data == "edit_orientation":
        if message_id:
            try:
                bot.deleteMessage(chat_id=chat_id, message_id=message_id)
            except Exception:
                pass
        orient_keyboard = {
            "inline_keyboard": [
                [{"text": "Girls", "callback_data": "orient_girls"}],
                [{"text": "Boys", "callback_data": "orient_boys"}],
                [{"text": "Both", "callback_data": "orient_both"}],
                [{"text": "Other", "callback_data": "orient_other"}]
            ]
        }
        new_msg = bot.sendMessage(
            text="Who are you interested in?",
            chat_id=chat_id,
            reply_markup=orient_keyboard
        )
        try:
            new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
        except Exception:
            new_msg_id = None
        if new_msg_id:
            User.saveData("bot_message_id", new_msg_id, user=u)
        User.saveData("waiting_for_orientation_edit_temp", True, user=u)

    # Edit Photo - ask for new photo
    elif cb_data == "edit_photo":
        if message_id:
            try:
                bot.deleteMessage(chat_id=chat_id, message_id=message_id)
            except Exception:
                pass
        new_msg = bot.sendMessage(
            text="Please send your new profile photo",
            chat_id=chat_id,
            reply_markup={"keyboard": [], "resize_keyboard": True, "one_time_keyboard": True}
        )
        try:
            new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
        except Exception:
            new_msg_id = None
        if new_msg_id:
            User.saveData("bot_message_id", new_msg_id, user=u)
        User.saveData("waiting_for_edit_photo", True, user=u)

    # Edit Age - show age ranges
    elif cb_data == "edit_age":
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
            try:
                bot.deleteMessage(chat_id=chat_id, message_id=message_id)
            except Exception:
                pass
        new_msg = bot.sendMessage(
            text="Select your new age range",
            chat_id=chat_id,
            reply_markup=age_range_keyboard
        )
        try:
            new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
        except Exception:
            new_msg_id = None
        if new_msg_id:
            User.saveData("bot_message_id", new_msg_id, user=u)
        User.saveData("waiting_for_edit_age_range", True, user=u)

    # Back to Profile from edit menu
    elif cb_data == "back_to_profile":
        bot_msg_id = User.getData("bot_message_id", user=u)
        show_profile(u, chat_id, bot_msg_id if bot_msg_id else message_id, viewer_id=u)

    # Back to main menu from profile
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

# ---------------------------------------------------------------------------
# Handle regular text/message
# ---------------------------------------------------------------------------
chat_id = message.chat.id if hasattr(message, 'chat') else u
waiting_for_name = User.getData("waiting_for_name", user=u)
waiting_for_photo = User.getData("waiting_for_profile_photo", user=u)
waiting_for_location = User.getData("waiting_for_location", user=u)
waiting_for_menu = User.getData("waiting_for_menu", user=u)
waiting_for_edit_name = User.getData("waiting_for_edit_name", user=u)
waiting_for_edit_photo = User.getData("waiting_for_edit_photo", user=u)
waiting_for_edit_age_range = User.getData("waiting_for_edit_age_range", user=u)
waiting_for_edit_individual_age = User.getData("waiting_for_edit_individual_age", user=u)

# Check if this is a photo message
is_photo = hasattr(message, 'photo') and message.photo

# Profile photo during registration
if waiting_for_photo and is_photo:
    photo_file_id = None
    try:
        photo_file_id = message.photo[-1].file_id
    except Exception:
        pass
    User.saveData("profile_photo_file_id", photo_file_id, user=u)
    User.saveData("waiting_for_profile_photo", False, user=u)

    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    bot_msg_id = User.getData("bot_message_id", user=u)
    if bot_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=bot_msg_id)
        except Exception:
            pass

    location_text = ("Profile saved!\n\n"
                     "To find people near you, we use your location. "
                     "This location is fully encrypted and secure. "
                     "You can choose to leave this blank, "
                     "but your chance of finding people nearby will be very low.")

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
    try:
        new_msg_id = new_msg.message_id if hasattr(new_msg, 'message_id') else None
    except Exception:
        new_msg_id = None
    if new_msg_id:
        User.saveData("bot_message_id", new_msg_id, user=u)
    User.saveData("waiting_for_location", True, user=u)
    raise ReturnCommand

# Edit profile photo
if waiting_for_edit_photo and is_photo:
    photo_file_id = None
    try:
        photo_file_id = message.photo[-1].file_id
    except Exception:
        pass
    User.saveData("profile_photo_file_id", photo_file_id, user=u)
    User.saveData("waiting_for_edit_photo", False, user=u)

    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    bot_msg_id = User.getData("bot_message_id", user=u)
    show_profile(u, chat_id, bot_msg_id if bot_msg_id else message_id, viewer_id=u)
    raise ReturnCommand

# Check if this is a location message
is_location = hasattr(message, 'location') and message.location

if waiting_for_location and is_location:
    try:
        lat = message.location.latitude
        lon = message.location.longitude
    except Exception:
        lat = None
        lon = None
    User.saveData("user_latitude", lat, user=u)
    User.saveData("user_longitude", lon, user=u)
    User.saveData("waiting_for_location", False, user=u)

    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    bot_msg_id = User.getData("bot_message_id", user=u)
    if bot_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=bot_msg_id)
        except Exception:
            pass

    show_main_menu(u, chat_id)
    raise ReturnCommand

if waiting_for_location and msg == "Skip":
    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    User.saveData("waiting_for_location", False, user=u)

    bot_msg_id = User.getData("bot_message_id", user=u)
    if bot_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=bot_msg_id)
        except Exception:
            pass

    show_main_menu(u, chat_id)
    raise ReturnCommand

# Handle menu button clicks
if waiting_for_menu and msg in ("Settings", "Profile", "Find Person"):
    User.saveData("waiting_for_menu", False, user=u)
    if msg == "Settings":
        show_settings(u, chat_id)
        User.saveData("waiting_for_menu", True, user=u)
    elif msg == "Profile":
        show_profile(u, chat_id, viewer_id=u)
        User.saveData("waiting_for_menu", True, user=u)
    elif msg == "Find Person":
        bot.sendMessage("Find Person feature coming soon!", chat_id=u)
        User.saveData("waiting_for_menu", True, user=u)
    raise ReturnCommand

# Edit Name input
if waiting_for_edit_name:
    name = msg
    User.saveData("user_name", name, user=u)
    User.saveData("waiting_for_edit_name", False, user=u)

    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

    bot_msg_id = User.getData("bot_message_id", user=u)
    show_profile(u, chat_id, bot_msg_id if bot_msg_id else message_id, viewer_id=u)
    raise ReturnCommand

if waiting_for_name:
    name = msg
    User.saveData("user_name", name, user=u)
    User.saveData("waiting_for_name", False, user=u)

    user_msg_id = message.message_id if hasattr(message, 'message_id') else None
    if user_msg_id:
        try:
            bot.deleteMessage(chat_id=u, message_id=user_msg_id)
        except Exception:
            pass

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