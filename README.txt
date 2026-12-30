# ============================================================================
# Read-me - Anonymous Chat Telegram Bot (Telebot Creator / TPY)
# ============================================================================
# This file documents everything about the bot so another AI can open it
# and understand what was built.
# ----------------------------------------------------------------------------
# Language: English (with Persian button labels)
# Platform: https://telebotcreator.com/
# Language: TPY (Telebot Python) - Python-based
# Reference: https://help.telebotcreator.com/core-reference/keyboards-and-buttons
# ============================================================================

# ------------------------------------------------------------
# 1. Purpose and Overview
# ------------------------------------------------------------
# Anonymous chat Telegram bot with two commands:
#   - /start  : Language selection (English / فارسی) via inline keyboard
#   - *       : Wildcard command that always runs
#
# Flow:
#   1. User sends /start
#   2. Bot sends a message with two buttons: "English" and "فارسی"
#   3. When user clicks a button, the same message is edited to:
#      "Please enter your name"
#   4. User sends their name; bot deletes the user's message, then edits
#      the bot's message to: "Select your gender" with 3 buttons
#   5. User clicks a gender button; bot edits the same message to:
#      "Who are you interested in?" with 4 orientation buttons
#   6. User clicks an orientation button; bot edits the same message to:
#      "Select your age range" with 9 range buttons (3x3 grid)
#   7. User clicks an age range; bot edits the same message to:
#      "Select your age (range)" with up to 9 individual age buttons + Back button
#   8. User clicks an age; bot edits the message to confirm and asks for profile photo
#   10. User sends location; bot deletes user's location message and the previous
#       bot message (location request), then sends Main Menu directly (no confirmation)
#   10b. User clicks "Skip"; bot deletes user's skip message and the previous bot
#        message (location request), then sends Main Menu directly (no confirmation)
#   11. Main menu: reply keyboard with "Settings", "Profile", "Find Person"
#   12. User clicks "Profile"; bot sends profile photo/message with inline keyboard:
#       Blacklist, Edit Profile, Back to Menu. Does NOT delete the menu message.
#   13. User clicks "Back to Menu"; bot edits current message back to main menu
#       (edit, not delete). No message deletion anywhere in the menu/profile flow.
#   14. User clicks "Settings" or "Find Person"; placeholder message

# ------------------------------------------------------------
# 2. File List and Roles
# ------------------------------------------------------------
#   start.tpy   : Handler for /start command. Sends language selection message.
#   Start.tpy   : Handler for /Start command (case-sensitive variant). Same as start.tpy.
#   star.tpy    : Handler for * (wildcard). Always runs.
#                  - Handles inline keyboard button clicks (edits message)
#                  - Receives user's name text and saves it
#   README.txt  : This documentation file

# ------------------------------------------------------------
# 3. start.tpy Explanation
# ------------------------------------------------------------
# When user sends /start, this file runs.
# Creates an inline keyboard with two buttons:
#   - English  -> callback_data = "lang_en"
#   - فارسی    -> callback_data = "lang_fa"
# Message text (English only): "Please select your language"
# Uses reply_markup to send the buttons.

# ------------------------------------------------------------
# 4. Start.tpy Explanation
# ------------------------------------------------------------
# Same as start.tpy, but for /Start command (capital S).
# Works if Telegram treats commands as case-sensitive.

# ------------------------------------------------------------
# 5. star.tpy Explanation (Wildcard *)
# ------------------------------------------------------------
# This file runs for any input that does not match a named command.
# Handles two cases:

# A) Callback query (button click):
#   - Checks update_type == "callback_query"
#   - Reads callback_data from msg variable ("lang_en", "lang_fa", "gender_male", etc.)
#   - CRITICAL: On Telebot Creator, message.callback_query.id returns NoneString.
#     Do NOT use it. Use call.id instead (the press ID for answerCallbackQuery).
#   - Gets chat_id from message.chat.id directly
#   - Gets message_id from message.message_id directly
#   - Calls bot.answerCallbackQuery(call.id) to stop the loading circle
#   - Language: edits the message to "Please enter your name"
#     Sets User.saveData("waiting_for_name", True, user=u) flag
#     Saves bot_message_id so we can edit the same message later
#   - Gender: saves the selected gender, then edits the message to:
#      "Who are you interested in?" with 4 inline buttons:
#         Girls -> orient_girls
#         Boys -> orient_boys
#         Both -> orient_both
#         Other -> orient_other
#   - Orientation: saves the selected orientation, then edits the message to:
#      "Select your age range" with 9 inline buttons (3x3 grid):
#         18/27 -> range_18_27
#         28/36 -> range_28_36
#         37/45 -> range_37_45
#         46/54 -> range_46_54
#         55/63 -> range_55_63
#         64/72 -> range_64_72
#         73/81 -> range_73_81
#         82/90 -> range_82_90
#         91/+99 -> range_91_99
#   - Age range selection: saves the range, then edits the message to:
#      "Select your age (range)" with up to 9 individual age buttons (e.g. 18,19,20...)
#      plus a "Back" button (back_to_ranges) to return to range selection
#   - Individual age selection: saves the age, edits the message to confirm
#     and asks user to send their profile photo
#   - Profile photo upload: detects photo message, saves file_id, deletes
#     the user's photo message, edits the bot's message to location request,
#     sends reply keyboard with "ارسال لوکیشن" (request_location) and
#     "رد کردن" (skip)
#   - Location upload: detects location message, saves latitude + longitude,
#     deletes the user's location message, edits message to confirm
#   - Location skip: detects "رد کردن" text, skips location step, confirms
#   - Uses raise ReturnCommand to end execution (return is not allowed
#     at top level in TPY)

# B) Regular text message:
#   - If User.getData("waiting_for_name", user=u) is True, user is sending their name
#   - Saves name with User.saveData("user_name", name, user=u)
#   - Resets waiting_for_name to False
#   - Deletes the user's message with bot.deleteMessage to clean up chat
#   - Edits the bot's previous message (saved as bot_message_id) to:
#      "Select your gender" with 3 inline buttons:
#         Male -> gender_male
#         Female -> gender_female
#         Other -> gender_other
#   - Sets waiting_for_gender to True
#   - Otherwise, sends default: "Please use /start to begin."

# ------------------------------------------------------------
# 6. Key TPY Global Variables
# ------------------------------------------------------------
#   msg             : Raw text of incoming message, or callback_data of a button
#   update_type     : Type of update ("message", "callback_query", etc.)
#   message         : Full Telegram update object
#   call.id         : Press ID when a button started the command (for answerCallbackQuery)
#   u               : Current user ID
#   bot             : Bot object (sendMessage, editMessageText, answerCallbackQuery)
#   Bot             : High-level bot object (broadcast, saveData, etc.)
#   User            : Class for per-user data (User.saveData, User.getData)
#   User.saveData   : Save user data (name, data, user=u)
#   User.getData    : Read user data (name, user=u)
#   bot.sendMessage : Send message to user
#   bot.editMessageText : Edit existing message (text, chat_id, message_id)
#   bot.deleteMessage : Delete a message (chat_id, message_id)
#   bot.answerCallbackQuery : Answer a callback query (call.id, text, show_alert)
#   raise ReturnCommand : End command execution early (instead of return)

# ------------------------------------------------------------
# 7. Known Error and Fix (READ BEFORE DEBUGGING)
# ------------------------------------------------------------
# Error: 'NoneString' object has no attribute 'id'
# Cause: message.callback_query is NoneString on Telebot Creator platform.
#        Accessing .id on it crashes.
# Fix: Never access message.callback_query.id. Use call.id for
#      answerCallbackQuery, and message.chat.id / message.message_id directly
#      for editMessageText. Wrap in hasattr() and try/except for safety.
#
# Reference: https://help.telebotcreator.com/core-reference/keyboards-and-buttons
#   - "call.id" = id of the press, needed by bot.answerCallbackQuery
#   - "call exists only when a button started the command"
#   - "bot.editMessageText changes the message in place"

# ------------------------------------------------------------
# 8. Setup on telebotcreator.com
# ------------------------------------------------------------
#   1. Go to https://telebotcreator.com/ and log in
#   2. Get a bot token from @BotFather on Telegram (/newbot)
#   3. Enter the token in the Telebot Creator dashboard
#   4. Upload start.tpy, Start.tpy, star.tpy in the Commands section
#   5. Click Start to activate the bot
#   6. Send /start in Telegram to test

# ------------------------------------------------------------
# 9. Example Bot Messages
# ------------------------------------------------------------
#   Step 1 (/start):
#     Bot: "Please select your language"
#     Buttons: [English] [فارسی]
#
#   Step 2 (click button):
#     Bot (edits same message): "Please enter your name"
#
#   Step 3 (send name):
#     User: "Ali"
#     Bot (deletes user's message, edits same message): "Select your gender"
#     Buttons: [Male] [Female] [Other]
#
#   Step 4 (click gender):
#     Bot (edits same message): "Who are you interested in?"
#     Buttons: [Girls] [Boys] [Both] [Other]
#
#   Step 5 (click orientation):
#     Bot (edits same message): "Select your age range"
#     Buttons: [18/27] [28/36] [37/45]
#              [46/54] [55/63] [64/72]
#              [73/81] [82/90] [91/+99]
#
#   Step 6 (click age range):
#     Bot (edits same message): "Select your age (18/27)"
#     Buttons: [18] [19] [20]
#              [21] [22] [23]
#              [24] [25] [26]
#              [Back]
#
#   Step 7 (click age):
#     Bot (edits same message): "Age selected: 21"
#                               ""
#                               "Please send your profile photo"
#
#   Step 8 (send photo):
#     User: [photo]
#     Bot (deletes user's photo + previous bot message, sends new message): location request text
#                                                      (in English)
#                        Reply keyboard buttons: [Send Location] [Skip]
#
#   Step 9 (send location):
#     User: [location]
#     Bot (deletes user's location + location request message, sends): Main Menu
#                        Reply keyboard: [Settings] [Profile] [Find Person]
#
#   Step 9b (click skip):
#     User clicks "Skip"
#     Bot (deletes user's skip message + location request message, sends): Main Menu
#                        Reply keyboard: [Settings] [Profile] [Find Person]
#
#   Step 10 (click menu option):
#     User clicks "Settings" / "Profile" / "Find Person"
#     Bot responds with placeholder or profile info
#
#   Step 9 (send location):
#     User: [location]
#     Bot (deletes location message, edits same message): "لوکیشن ذخیره شد!"
#
#   Step 9b (click skip):
#     User clicks "رد کردن"
#     Bot (edits same message): "مرحله لوکیشن رد شد."

# ------------------------------------------------------------
# 10. Age Range Definitions (AGE_RANGES)
# ------------------------------------------------------------
#   9 ranges, each covering a span of ages from 18 to +99:
#     18/27  -> ages 18-27
#     28/36  -> ages 28-36
#     37/45  -> ages 37-45
#     46/54  -> ages 46-54
#     55/63  -> ages 55-63
#     64/72  -> ages 64-72
#     73/81  -> ages 73-81
#     82/90  -> ages 82-90
#     91/+99 -> ages 91-99
#
# When a range is selected, up to 9 individual ages from that range are shown
# as buttons, plus a "Back" button to return to range selection.

# ------------------------------------------------------------
# End of documentation
# ------------------------------------------------------------
