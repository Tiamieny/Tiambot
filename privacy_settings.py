# privacy.py - privacy settings for matched/connected users
# Integrates with the existing bot code style (User.getData / User.saveData / bot.sendMessage)

PRIVACY_ITEMS = [
    ("photo", "📸 ارسال عکس"),
    ("voice", "🎤 ارسال ویس"),
    ("music", "🎵 ارسال موزیک"),
    ("video", "🎬 ارسال ویدیو"),
    ("file", "📎 ارسال فایل"),
    ("sticker", "😀 ارسال استیکر"),
]

def _get_privacy(user_id):
    data = User.getData("privacy") or {}
    if not isinstance(data, dict):
        data = {}
    for key, _ in PRIVACY_ITEMS:
        data.setdefault(key, True)
    return data

def _save_privacy(data):
    User.saveData("privacy", data)

def open_privacy_menu():
    data = _get_privacy(None)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [{"text": ("✅ " if data[k] else "❌ ") + label, "callback_data": "privacy_toggle_" + k} for k, label in [PRIVACY_ITEMS[i]]] if False else []
    ])
    # build rows: one item per row for clarity
    rows = []
    for k, label in PRIVACY_ITEMS:
        mark = "✅" if data.get(k, True) else "❌"
        rows.append([{"text": mark + " " + label, "callback_data": "privacy_toggle_" + k}])
    rows.append([{"text": "🔙 بازگشت", "callback_data": "settings_back"}])
    kb = InlineKeyboardMarkup(inline_keyboard=rows)
    bot.sendMessage("🔒 حریم خصوصی: مشخص کنید طرف مقابل چه چیزهایی می‌تواند برای شما بفرستد:", reply_markup=kb)

def toggle_privacy(item):
    data = _get_privacy(None)
    data[item] = not data.get(item, True)
    _save_privacy(data)
    open_privacy_menu()

def is_allowed(item):
    data = _get_privacy(None)
    return bool(data.get(item, True))

# --- callback handler snippet (add to your main callback dispatcher) ---
# if callback_data == "settings_privacy":
#     open_privacy_menu()
# elif callback_data.startswith("privacy_toggle_"):
#     toggle_privacy(callback_data.replace("privacy_toggle_", ""))

# --- message gate example: before forwarding media from a connected user ---
# if msg has photo and not is_allowed("photo"): bot.sendMessage("ارسال عکس توسط طرف مقابل غیرفعال است."); return
# if msg has voice and not is_allowed("voice"): ...
# if msg has audio/music and not is_allowed("music"): ...
# if msg has video and not is_allowed("video"): ...
# if msg has document and not is_allowed("file"): ...
# if msg has sticker and not is_allowed("sticker"): ...
