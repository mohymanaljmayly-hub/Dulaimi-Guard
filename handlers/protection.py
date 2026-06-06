from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from database import add_group, get_group, set_setting, get_member, save_member, delete_member
from config import DEVELOPER_ID


COMMANDS = [
    "الاوامر",
    "الحالة",
    "تفعيل وضع الحماية",
    "تعطيل وضع الحماية",
    "تفعيل الفحص",
    "تعطيل الفحص",
    "تفعيل الحماية الصارمة",
    "تعطيل الحماية الصارمة",
    "تفعيل التاكات",
    "تعطيل التاكات",
]


def status_is_admin(status):
    status = str(status).lower()
    return "administrator" in status or "owner" in status


def mention_text(name, user_id):
    safe_name = name or "عضو"
    return f"[{safe_name}](tg://user?id={user_id})"


def user_link(user):
    if user.username:
        return f"https://t.me/{user.username}"
    return f"tg://openmessage?user_id={user.id}"


def user_button(user):
    name = user.first_name or "العضو"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"👤 {name}", url=user_link(user))]
    ])


def format_username(username):
    if not username or username == "لا يوجد":
        return "لا يوجد"
    return f"@{username}"


async def is_admin(client, chat_id, user_id):
    if user_id == DEVELOPER_ID:
        return True

    try:
        member = await client.get_chat_member(chat_id, user_id)
        return status_is_admin(member.status)
    except Exception as e:
        print("ADMIN CHECK ERROR:", e)
        return False


async def bot_permissions_text(client, chat_id, bot_id):
    try:
        member = await client.get_chat_member(chat_id, bot_id)

        if not status_is_admin(member.status):
            return "الصلاحيات: عضو عادي"

        p = member.privileges
        lines = ["الصلاحيات:"]
        lines.append(f"حذف الرسائل: {'✅' if p.can_delete_messages else '❌'}")
        lines.append(f"حظر الأعضاء: {'✅' if p.can_restrict_members else '❌'}")
        lines.append(f"إضافة مشرفين: {'✅' if p.can_promote_members else '❌'}")
        lines.append(f"تثبيت الرسائل: {'✅' if p.can_pin_messages else '❌'}")
        lines.append(f"تغيير معلومات الكروب: {'✅' if p.can_change_info else '❌'}")
        return "\n".join(lines)

    except Exception as e:
        print("BOT PERMISSIONS ERROR:", e)
        return "الصلاحيات: لم يتم الفحص"


def register_protection(app):

    @app.on_message(filters.group & filters.text)
    async def group_text_handler(client, message):
        if not message.text:
            return

        text = message.text.strip()
        chat_id = message.chat.id
        user = message.from_user
        user_id = user.id if user else 0

        await add_group(chat_id)

        owner_cmds = {
            "تفعيل وضع الحماية": ("protection", 1, "✅ تم تفعيل وضع الحماية"),
            "تعطيل وضع الحماية": ("protection", 0, "✅ تم تعطيل وضع الحماية"),
            "تفعيل الفحص": ("checking", 1, "✅ تم تفعيل الفحص"),
            "تعطيل الفحص": ("checking", 0, "✅ تم تعطيل الفحص"),
            "تفعيل الحماية الصارمة": ("strict_mode", 1, "🚨 تم تفعيل الحماية الصارمة"),
            "تعطيل الحماية الصارمة": ("strict_mode", 0, "✅ تم تعطيل الحماية الصارمة"),
            "تفعيل التاكات": ("auto_tags", 1, "✅ تم تفعيل التاكات التلقائية"),
            "تعطيل التاكات": ("auto_tags", 0, "✅ تم تعطيل التاكات التلقائية"),
        }

        if text in owner_cmds:
            if not await is_admin(client, chat_id, user_id):
                return await message.reply_text("⚠️ هذا الأمر للمشرفين فقط.")

            field, value, reply = owner_cmds[text]
            await set_setting(chat_id, field, value)
            return await message.reply_text(reply)

        if text == "الحالة":
            row = await get_group(chat_id)
            if not row:
                return await message.reply_text("⚠️ المجموعة غير مفعلة.")

            protection, checking, strict_mode, auto_tags = row
            return await message.reply_text(
                "⚙️ **حالة المجموعة**\n\n"
                f"وضع الحماية: {'✅' if protection else '❌'}\n"
                f"الفحص: {'✅' if checking else '❌'}\n"
                f"الحماية الصارمة: {'✅' if strict_mode else '❌'}\n"
                f"التاكات التلقائية: {'✅' if auto_tags else '❌'}"
            )

        if text == "الاوامر":
            return await message.reply_text(
                "🛡️ **أوامر Group Security**\n\n"
                "تفعيل وضع الحماية\n"
                "تعطيل وضع الحماية\n\n"
                "تفعيل الفحص\n"
                "تعطيل الفحص\n\n"
                "تفعيل الحماية الصارمة\n"
                "تعطيل الحماية الصارمة\n\n"
                "تفعيل التاكات\n"
                "تعطيل التاكات\n\n"
                "الحالة\n"
                "المطور\n"
                "السورس"
            )

        row = await get_group(chat_id)
        if not row:
            return

        protection, checking, strict_mode, auto_tags = row
        if not protection:
            return

        if not user or user.is_bot or user.is_deleted:
            return

        old = await get_member(chat_id, user.id)
        new_name = user.first_name or "لا يوجد"
        new_username = user.username or "لا يوجد"

        if old:
            old_name, old_username = old

            if old_name != new_name:
                await message.reply_text(
                    "⚠️ **تم تغيير اسم عضو**\n\n"
                    f"العضو: {mention_text(new_name, user.id)}\n"
                    f"الاسم السابق: {old_name}\n"
                    f"الاسم الجديد: {new_name}",
                    reply_markup=user_button(user),
                    disable_web_page_preview=True
                )

            if old_username != new_username:
                await message.reply_text(
                    "⚠️ **تم تغيير معرف عضو**\n\n"
                    f"العضو: {mention_text(new_name, user.id)}\n"
                    f"المعرف السابق: {format_username(old_username)}\n"
                    f"المعرف الجديد: {format_username(new_username)}",
                    reply_markup=user_button(user),
                    disable_web_page_preview=True
                )

        await save_member(chat_id, user.id, new_name, new_username)

    @app.on_message(filters.group & filters.new_chat_members)
    async def new_members(client, message):
        chat_id = message.chat.id
        await add_group(chat_id)

        row = await get_group(chat_id)
        if not row:
            return

        protection, checking, strict_mode, auto_tags = row

        for user in message.new_chat_members:
            if user.is_deleted:
                continue

            if user.is_bot:
                if checking or protection or strict_mode:
                    perms = await bot_permissions_text(client, chat_id, user.id)

                    text = (
                        "🤖 **تم اكتشاف بوت جديد**\n\n"
                        f"اسم البوت: {user.first_name}\n"
                        f"المعرف: {format_username(user.username)}\n"
                        f"الآيدي: `{user.id}`\n\n"
                        f"{perms}"
                    )

                    if strict_mode:
                        try:
                            await client.ban_chat_member(chat_id, user.id)
                            text += "\n\n🚨 تم طرد البوت بسبب الحماية الصارمة."
                        except Exception:
                            text += "\n\n⚠️ لم أستطع طرد البوت، تأكد أن البوت مشرف وعنده صلاحية حظر."

                    await message.reply_text(
                        text,
                        reply_markup=user_button(user),
                        disable_web_page_preview=True
                    )

                continue

            await save_member(
                chat_id,
                user.id,
                user.first_name or "لا يوجد",
                user.username or "لا يوجد"
            )

            if protection:
                await message.reply_text(
                    "➕ **عضو جديد دخل المجموعة**\n\n"
                    f"العضو: {mention_text(user.first_name, user.id)}\n"
                    f"الاسم: {user.first_name or 'لا يوجد'}\n"
                    f"المعرف: {format_username(user.username)}",
                    reply_markup=user_button(user),
                    disable_web_page_preview=True
                )

    @app.on_message(filters.group & filters.left_chat_member)
    async def left_member(client, message):
        chat_id = message.chat.id
        await add_group(chat_id)

        row = await get_group(chat_id)
        if not row:
            return

        protection, checking, strict_mode, auto_tags = row

        if not protection:
            return

        user = message.left_chat_member

        if not user or user.is_bot or user.is_deleted:
            return

        await delete_member(chat_id, user.id)

        await message.reply_text(
            "➖ **عضو غادر المجموعة**\n\n"
            f"العضو: {mention_text(user.first_name, user.id)}\n"
            f"الاسم: {user.first_name or 'لا يوجد'}\n"
            f"المعرف: {format_username(user.username)}",
            reply_markup=user_button(user),
            disable_web_page_preview=True
        )