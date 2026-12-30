# Telegram Bot - Telebot Creator (typ)
**ساخت‌شده توسط:** Kilo (AI Agent)  
**پلتفرم:** https://telebotcreator.com  
**زبان:** typ (Python-like)  
**تاریخ آخرین آپدیت:** ۳۰ دسامبر ۲۰۲۶

---

## ۱. بررسی کلی

این ربات تلگرام با پلتفرم Telebot Creator نوشته شده است. دو کامند اصلی دارد:

| کامند | توضیح |
|--------|-----------|
| `/start` | شروع ثبت‌نام پروفایل (انتخاب زبان) |
| `*` (Wildcard) | اجرا می‌شود برای هر ورودی که با کامند naming شده مطابقت ندارد. تمام Callback queryها و پیام‌های متون اینجا پردازش می‌شوند |

تمام منطق ربات در یک فایل پایton-like است که باید در بخش کامند `*` سایت Telebot Creator پیست شود.

---

## ۲. فایل‌های پروژه

| فایل | توضیح |
|------|-----------|
| `telegram_bot_system.txt` | مستندات سیستمی اولیه (منسوخ شده، فقط برای مرجع) |
| `telegram_bot_fixed.py` | کد قبلی با فیکس‌های اولیه |
| `README.md` | **این فایل** - مستندات کامل برای هوش مصنوعی بعدی |
| `privacy_settings.py` | ماژول حریم خصوصی (جدا، برای چت ناشناس) |
| `privacy_integration.py` | ان‌گ레이شن حریم خصوصی با ربات اصلی |

---

## ۳. معماری ربات

### ۳.۱ ذخیره‌سازی حالت (State)
از متدهای پیش‌فرض Telebot Creator استفاده می‌شود:
- `User.saveData(key, value, user=user_id)` — ذخیره مقدار
- `User.getData(key, user=user_id)` — بازیابی مقدار

### ۳.۲ استخراج داده‌های کلبک (Callback)
در Telebot Creator، `message.callback_query.id` مقدار `NoneString` برمی‌گرداند. بنابراین:
- برای `answerCallbackQuery` همیشه از `call.id` استفاده شود.
- `cb_data` باید به صورت ایمن استخراج شود:

```python
cb_data = ""
if hasattr(msg, 'data'):
    cb_data = str(msg.data).strip()
elif hasattr(msg, 'callback_query') and hasattr(msg.callback_query, 'data'):
    cb_data = str(msg.callback_query.data).strip()
elif msg:
    cb_data = str(msg).strip()
```

### ۳.۳ chat_id و message_id
```python
chat_id = message.chat.id if hasattr(message, 'chat') else u
message_id = message.message_id if hasattr(message, 'message_id') else None
```

---

## ۴. قابلیت‌های پیاده‌سازی شده

### ۴.۱ جریان ثبت‌نام پروفایل (Registration Flow)
مراحل به ترتیب:

1. **انتخاب زبان** — کیبورد اینلاین `English` / `فارسی` (`lang_en` / `lang_fa`)
2. **وارد کردن نام** — پیام متنی، ذخیره در `user_name`
3. **انتخاب جنسیت** — `gender_male` / `gender_female` / `gender_other`
4. **انتخاب這樣的 علاقه (Orientation)** — `Girls` / `Boys` / `Both` / `Other`
5. **انتخاب بازه سنی** — ۹ بازه (`range_18_27` تا `range_91_99`)
6. **انتخاب سن فردی** — دکمه‌های عددی (`age_18` و به بالا) + دکمه `Back`
7. **ارسال عکس پروفایل** — بزرگ‌ترین سایز `message.photo[-1].file_id`
8. **ارسال لوکیشن** — `Send Location` یا `Skip`
9. **منوی اصلی** — نمایش کیبورد رپلی (Settings / Profile / Find Person)

### ۴.۲ منوی اصلی
کلیدهای رپلی:
- `Settings` — باز کردن منوی تنظیمات
- `Profile` — نمایش پروفایل کاربر
- `Find Person` — placeholder ("coming soon!")

### ۴.۳ نمایش پروفایل (`show_profile`)
متن پroffile شامل:
- Name, Age, Gender, Orientation, Location
- تعداد لایک (`❤️ X likes`)

دکمه‌های زیر پیام پروفایل:
- `Edit Profile` — باز کردن منوی ویرایش
- `BlackList` — placeholder ("coming soon!")
- **اگر پروفایل شخص دیگری است:** `❤️ Like` / `💔 Unlike` + `❤️ X likes`
- **اگر پروفایل خود کاربر است:** فقط `❤️ X likes` (نمی‌تواند خود را لایک کند)

### ۴.۴ ویرایش پروفایل (`Edit Profile`)
منوی ویرایش شامل:
- `Edit Name` — وارد کردن نام جدید
- `Edit Orientation` — انتخاب دوباره Girls/Boys/Both/Other
- `Edit Photo` — ارسال عکس جدید
- `Edit Age` — انتخاب بازه سنی و سن فردی جدید
- `Back to Profile` — بازگشت به نمایش پروفایل

### ۴.۵ سیستم لایک (Like System)
- هر کاربر می‌تواند پروفایل دیگران را لایک یا 언لایک کند.
- لایک الذاتية **ممنوع** است (`self` action).
- حالت لایک در `my_likes` (به صورت دیکشنری `{target_id: bool}`) ذخیره می‌شود.
- تعداد لایک در `profile_likes` ذخیره می‌شود.
- لیست کسانی که لایک داده‌اند در `liked_by` (لیست) ذخیره می‌شود.
- دکمه لایک کنار دکمه تعداد لایک نمایش داده می‌شود.
- بعد از لایک/ 언لایک، پیام پروفایل در همان message_id ادیت می‌شود.

### ۴.۶ منوی تنظیمات (`Settings`)
کلیدهای تنظیمات (هر کدام تگ‌لایک هستند):
| کلید | label | callback_data | مقدار پیش‌فرض |
|------|-------|---------------|----------------|
| ارسال عکس | ✅ ارسال عکس / ❌ ارسال عکس | `setting_photo` | True |
| ارسال ویس | ✅ ارسال ویس / ❌ ارسال ویس | `setting_voice` | True |
| ارسال اهنگ | ✅ ارسال اهنگ / ❌ ارسال اهنگ | `setting_music` | True |
| ارسال فیلم | ✅ ارسال فیلم / ❌ ارسال فیلم | `setting_video` | True |

- دکمه `🔙 Back to Menu` برای بازگشت به منوی اصلی.
- وقتی روی هر گزینه کلیک می‌شود، مقدار تگ می‌شود (True ↔ False) و پیام تنظیمات با ایموجی جدید (✅/❌) ارسال مجدد می‌شود (حذف پیام قبلی + جدید).
- مقدار settings در `settings_msg_id` ذخیره می‌شود.

---

## ۵. کلیدهای ذخیره‌شده در User (State Keys)

| کلید | توضیح |
|------|-----------|
| `waiting_for_name` | Boolean — در حال انتظار برای نام |
| `user_name` | String — نام کاربر |
| `waiting_for_gender` | Boolean — در حال انتظار برای جنسیت |
| `gender` | String — جنسیت |
| `waiting_for_orientation_edit` | Boolean — در حال ویرایشorientation |
| `orientation` | String — علاقه (Girls/Boys/Both/Other) |
| `waiting_for_age_range` | Boolean — در حال انتخاب بازه سنی |
| `selected_age_range` | String — بازه elect شده (مثل "18-27") |
| `age_range_start` / `age_range_end` | int — بازه سنی |
| `waiting_for_profile_photo` | Boolean — در حال انتظار برای عکس |
| `profile_photo_file_id` | String — file_id عکس پروفایل |
| `waiting_for_location` | Boolean — در حال انتظار برای لوکیشن |
| `user_latitude` / `user_longitude` | float — لوکیشن |
| `waiting_for_menu` | Boolean — منوی اصلی فعال است |
| `bot_message_id` | int — message_id آخرین پیام بات |
| `main_menu_msg_id` | int — message_id پیام منوی اصلی |
| `profile_message_type` | "photo" یا "text" — نوع پیام پروفایل |
| `waiting_for_edit_name` | Boolean — در حال ویرایش نام |
| `waiting_for_edit_photo` | Boolean — در حال ویرایش عکس |
| `waiting_for_edit_age_range` / `waiting_for_edit_individual_age` | Boolean — در حال ویرایش سن |
| `waiting_for_orientation_edit_temp` | Boolean — فلایر موقت برای ویرایش orientation |
| `settings_msg_id` | int — message_id پیام تنظیمات |
| `profile_likes` | int — تعداد لایک‌های دریافتی |
| `my_likes` | dict — `{target_id: bool}` لایک‌های این کاربر |
| `liked_by` | list — لیست useridهای کسانی که این کاربر را لایک کرده‌اند |

---

## ۶. مرجع Callback Data (همه callback_dataها)

| callback_data | بخش | توضیح |
|---------------|------|-----------|
| `lang_en`, `lang_fa` | زبان | انتخاب زبان |
| `gender_male`, `gender_female`, `gender_other` | جنسیت | انتخاب جنسیت |
| `orient_girls`, `orient_boys`, `orient_both`, `orient_other` | اینترست | انتخاب Orientation |
| `range_18_27` … `range_91_99` | بازه سنی | انتخاب بازه سنی |
| `age_18` … `age_99` | سن فردی | انتخاب سن دقیق |
| `back_to_ranges` | بازگشت | بازگشت به بازه‌های سنی |
| `profile_edit` | پروفایل | منوی ویرایش پروفایل |
| `profile_blacklist` | پروفایل | BlackList (placeholder) |
| `profile_like` | لایک | تگ لایک/ 언لایک پروفایل |
| `profile_likes_count` | لایک | نمایش تعداد لایک (alert) |
| `edit_name` | ویرایش | ویرایش نام |
| `edit_orientation` | ویرایش | ویرایش Orientation |
| `edit_photo` | ویرایش | ویرایش عکس |
| `edit_age` | ویرایش | ویرایش سن |
| `back_to_profile` | ویرایش | بازگشت به پروفایل |
| `profile_back_to_menu` | پروفایل | بازگشت به منوی اصلی |
| `setting_photo`, `setting_voice`, `setting_music`, `setting_video` | تنظیمات | تگ هر گزینه تنظیمات |
| `settings_back` | تنظیمات | بازگشت به منوی اصلی |

---

## ۷. نکات مهم Telebot Creator (نکات sculptor)

### ۷.۱ editMessageText روی پیام عکس خطا می‌دهد
اگر پیام قبلی بات دارای عکس (`sendPhoto`) باشد، `editMessageText` با خطا `400: there is no text in the message to edit` مواجه می‌شود. راه‌حل:
- برای متن پروفایل: ابتدا سعی کنید `editMessageCaption` بزنید (اگر عکس است) یا `editMessageText` (اگر متن است).
- اگر هر دو شکست خوردند: پیام قبلی را `deleteMessage` کنید و پیام جدید بفرستید.

### ۷.۲ answerCallbackQuery
همیشه `call.id` استفاده کنید، نه `message.callback_query.id`.

### ۷.۳ استخراج cb_data
هرگز فرض نکنید `msg` مستقیماً رشته است. از الگو بالا (hasattr data / callback_query.data / str(msg)) استفاده کنید.

### ۷.۴ deleting messages
وقتی کاربر روی دکمه‌ای کلیک می‌کند که باید پیام قبلی پاک شود، همیشه `deleteMessage` را در یک try/except بزنید.

### ۷.۵ waiting_for_menu
وقتی کاربر روی دکمه منوی اصلی (Settings/Profile/Find Person) کلیک می‌کند، `waiting_for_menu` روی `False` می‌شود و **باید در پایان هر branch دوباره روی `True` تنظیم شود**، ورنه دفعه دوم کلیک کار نمی‌کند.

---

## ۸. باگ‌های شناخته شده و مواردی که باید اجتناب شود

| مشکل | راه‌حل |
|-------|-----------|
| فیکس-made `editMessageText` روی پیام عکس باعث خطای 400 می‌شود | از `editMessageCaption` استفاده کنید یا delete+resend |
| `waiting_for_menu` بعد از نمایش پروفایلfalse می‌ماند و دفعه دوم کار نمی‌کند | در انتهای هر بخش Profile/Settings/FindPerson دوباره `User.saveData("waiting_for_menu", True, user=u)` بزنید |
| کاربر می‌تواند خودش را لایک کند | در `toggle_like` بررسی کنید `if liker_id == target_id: return "self", ...` |
| `cb_data` شناسایی نمی‌شود | از `startswith("setting_")` و `hasattr` برای استخراج ایمن استفاده کنید |
| تنظیمات ایموجی عوض نمی‌شود | قبل از نمایش جدید، پیام قبلی را با `settings_msg_id` حذف کنید |

---

## ۹. نحوه استقرار (Deploy)

1. به سایت [https://telebotcreator.com](https://telebotcreator.com) بروید.
2. به بخش ربات خود بروید.
3. کامند `*` (Wildcard) را باز کنید.
4. کل محتوا را کپی کنید و پیست کنید.
5. کامند `/start` را اگر نیاز دارد، خالی بگذارید یا فقط یک پیام استارت بفرستید (چون野生-manuel استارت در wildcard هم پردازش می‌شود).

> **توجه:** کل منطق در یک فایل است. اگر می‌خواهید ماژول‌های `privacy_settings.py` را هم اضافه کنید، باید آن‌ها را به عنوان فایل‌های مجزا در پروژه Telebot Creator ایمپورت کنید (اگر سایت پشتیبانی می‌کند) یا کدهای مربوط به حریم خصوصی راinline در کامند `*` قرار دهید.

---

## ۱۰. ساختار جریان کد (Main Loop)

```
update_type == "callback_query"
    ├── lang_en / lang_fa → waiting_for_name = True
    ├── gender_* → orientation keyboard
    ├── orient_* → age range keyboard
    ├── range_* → individual age keyboard
    ├── age_* → waiting_for_profile_photo = True (or show_profile if editing)
    ├── back_to_ranges → age range keyboard
    ├── setting_* → toggle setting + resend settings message
    ├── settings_back → show_main_menu
    ├── profile_blacklist → placeholder message
    ├── profile_likes_count → alert with like count
    ├── profile_like → toggle like + show_profile
    ├── profile_edit → edit options keyboard
    ├── edit_name → waiting_for_edit_name = True
    ├── edit_orientation → orient keyboard + waiting_for_orientation_edit_temp
    ├── edit_photo → waiting_for_edit_photo = True
    ├── edit_age → age range keyboard
    ├── back_to_profile → show_profile
    ├── profile_back_to_menu → show_main_menu
    └── raise ReturnCommand

update_type == "message"
    ├── waiting_for_photo + is_photo → save photo + location request
    ├── waiting_for_edit_photo + is_photo → save photo + show_profile
    ├── waiting_for_location + is_location → save location + main menu
    ├── waiting_for_location + "Skip" → main menu
    ├── waiting_for_menu + msg in (Settings, Profile, Find Person)
    ├── waiting_for_edit_name → save name + show_profile
    ├── waiting_for_name → save name + gender keyboard
    └── default → "Please use /start to begin."
```

---

## ۱۱. چگونه هوش مصنوعی بعدی باید با این کد کار کند

1. **نه از ابتدا بنویسید:** تمام منطق ربات در کامند `*` هست. فقط بخش‌های جدید را به `if/elif`های callback_query اضافه کنید.
2. **همیشه `raise ReturnCommand` در انتهای هر branch callback قرار دهید.**
3. **همیشه `waiting_for_menu` را بعد از نمایش هر برگه منویی دوباره `True` کنید.**
4. **برای هر دکمه جدید، یک `callback_data` منحصربه‌فرد انتخاب کنید و در بخش تنظیمات/پروفایل/لایک اضافه کنید.**
5. **در صورت نیاز به ذخیره داده جدید، از `User.saveData` و `User.getData` استفاده کنید.**
6. **بخش تنظیمات برای چت ناشناس آماده است؛ می‌توانید در handler چت ناشناس از `get_setting(user_id, "setting_photo")` و همflowerها استفاده کنید.**

---

### پایان مستندات

---

## ۱۲. نحوه پاسخ هوش مصنوعی (برای هوش مصنوعی بعدی)

- هر بار که کاربر درخواست تغییر کد دارد، **تمام کد فایل `command_wildcard.py` را به صورت کامل** در قالب یک بلوک کد (```python) بفرست تا کاربر بتواند کپی و پیست کند داخل سایت Telebot Creator (کامند `*`).
- فقط توضیح کوتاه بده؛ کد کامل را همیشه بفرست.
- در صورت تغییر `command_start.py` هم همان روال را انجام بده.