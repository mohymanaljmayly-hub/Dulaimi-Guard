from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import BOT_NAME, START_PHOTO, SOURCE_URL, DEVELOPER_URL, DEVELOPER_ID
from database import add_group, set_setting


def private_start_keyboard(bot_username):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "➕ اضفني لمجموعة",
                url=f"https://t.me/{bot_username}?startgroup=true"
            )
        ],
        [
            InlineKeyboardButton("📢 السورس", url=SOURCE_URL),
            InlineKeyboardButton("👨🏻‍💻 المطور", url=DEVELOPER_URL)
        ]
    ])


def group_activation_keyboard(chat_id):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "⚡️ تفعيل المجموعة",
                callback_data=f"activate_group:{chat_id}"
            )
        ]
    ])


def status_is_admin(status):
    status = str(status).lower()
    return "administrator" in status or "owner" in status


async def is_bot_admin(client, chat_id):
    try:
        me = await client.get_me()
        member = await client.get_chat_member(chat_id, me.id)
        return status_is_admin(member.status)
    except Exception as e:
        print("BOT ADMIN CHECK ERROR:", e)
        return False


async def is_owner_or_admin(client, chat_id, user_id):
    if user_id == DEVELOPER_ID:
        return True

    try:
        member = await client.get_chat_member(chat_id, user_id)
        return status_is_admin(member.status)
    except Exception:
        return False


def register_start(app):

    @app.on_message(filters.private & filters.command("start"))
    async def start_private(client, message):
        me = await client.get_me()

        text = (
            f"🛡️ {BOT_NAME}\n\n"
            "بوت مخصص لحماية المجموعات ومراقبة الأعضاء والبوتات.\n"
            "يحتوي على نظام فحص ذكي ونظام تاكات تلقائية لتنشيط المجموعة.\n\n"
            "قم بإضافة البوت إلى مجموعتك ورفعه مشرف ثم فعّل المجموعة."
        )

        try:
            await message.reply_photo(
                photo=START_PHOTO,
                caption=text,
                reply_markup=private_start_keyboard(me.username)
            )
        except Exception as e:
            print("PRIVATE START PHOTO ERROR:", e)
            await message.reply_text(
                text,
                reply_markup=private_start_keyboard(me.username)
            )

    @app.on_message(filters.group & filters.text & filters.regex(r"^(تفعيل|تفعيل المجموعة)$"))
    async def manual_activation_menu(client, message):
        await add_group(message.chat.id)

        if not await is_bot_admin(client, message.chat.id):
            await message.reply_text("⚠️ يجب رفع البوت مشرف أولاً.")
            return

        try:
            await message.reply_photo(
                photo=START_PHOTO,
                caption=(
                    f"🛡️ {BOT_NAME}\n\n"
                    "البوت مشرف الآن.\n"
                    "اضغط على زر التفعيل بالأسفل."
                ),
                reply_markup=group_activation_keyboard(message.chat.id)
            )
        except Exception as e:
            print("MANUAL ACTIVATION PHOTO ERROR:", e)
            await message.reply_text(
                "البوت مشرف الآن.\nاضغط على زر التفعيل بالأسفل.",
                reply_markup=group_activation_keyboard(message.chat.id)
            )

    @app.on_callback_query(filters.regex(r"^activate_group:"))
    async def activate_group(client, callback_query):
        chat_id = int(callback_query.data.split(":")[1])
        user_id = callback_query.from_user.id

        if not await is_owner_or_admin(client, chat_id, user_id):
            await callback_query.answer(
                "هذا الزر للمشرفين فقط.",
                show_alert=True
            )
            return

        await add_group(chat_id)
        await set_setting(chat_id, "protection", 1)

        try:
            await callback_query.message.edit_caption(
                "✅ تم تفعيل المجموعة بنجاح.\n\nاكتب: الاوامر"
            )
        except Exception:
            await callback_query.message.edit_text(
                "✅ تم تفعيل المجموعة بنجاح.\n\nاكتب: الاوامر"
            )

        await callback_query.answer("تم التفعيل ✅")