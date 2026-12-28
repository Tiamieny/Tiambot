# privacy_integration.py
# Drop-in integration for the existing bot. Import and call these from your main handler.

from privacy_settings import open_privacy_menu, toggle_privacy, is_allowed, PRIVACY_ITEMS

# 1) In the "⚙️ تنظیمات" branch, the inline keyboard already has "🔒 حریم خصوصی"
#    with callback_data "settings_privacy". Add to your callback dispatcher:
#
#    if callback_data == "settings_privacy":
#        open_privacy_menu()
#    elif callback_data.startswith("privacy_toggle_"):
#        toggle_privacy(callback_data.replace("privacy_toggle_", ""))

# 2) Gate incoming media from a connected/matched user before forwarding.
#    Call inside your connected-chat message handler, e.g.:
#
#    if message.photo and not is_allowed("photo"):
#        bot.sendMessage("ارسال عکس توسط طرف مقابل غیرفعال است.")
#        return
#    if getattr(message, "voice", None) and not is_allowed("voice"):
#        bot.sendMessage("ارسال ویس توسط طرف مقابل غیرفعال است.")
#        return
#    if getattr(message, "audio", None) and not is_allowed("music"):
#        bot.sendMessage("ارسال موزیک توسط طرف مقابل غیرفعال است.")
#        return
#    if getattr(message, "video", None) and not is_allowed("video"):
#        bot.sendMessage("ارسال ویدیو توسط طرف مقابل غیرفعال است.")
#        return
#    if getattr(message, "document", None) and not is_allowed("file"):
#        bot.sendMessage("ارسال فایل توسط طرف مقابل غیرفعال است.")
#        return
#    if getattr(message, "sticker", None) and not is_allowed("sticker"):
#        bot.sendMessage("ارسال استیکر توسط طرف مقابل غیرفعال است.")
#        return

# 3) Per-connection (two users) variant: store privacy per (user, partner) pair.
#    Replace User.getData("privacy") with User.getData(f"privacy_{partner_id}")
#    in privacy_settings.py if you want settings scoped per matched partner.
