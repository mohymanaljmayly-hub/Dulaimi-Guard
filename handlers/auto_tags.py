import asyncio
import random

from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import AUTO_TAG_INTERVAL
from database import get_group, get_members


TAG_MESSAGES = [
    "🌹 وينك يا {name}؟ الكروب مشتاقلك.",
    "🤍 {name} شخبارك؟ صارلك فترة مختفي.",
    "✨ نورتنه يا {name}، تعال سولف ويانه.",
    "🔥 {name} ها وين الغيبة؟",
    "💙 {name} حضورك ينوّر الكروب.",
    "🫶 {name} مشتاقين لطلتك الحلوة.",
]


tag_cycles = {}
last_tagged = {}


def member_url(user_id, username=None):
    if username:
        return f"https://t.me/{username}"
    return f"tg://openmessage?user_id={user_id}"


def member_button(user_id, name, username=None):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"👤 {name}",
                url=member_url(user_id, username)
            )
        ]
    ])


async def build_cycle(client, chat_id):
    members = await get_members(chat_id)
    valid = []

    for user_id, first_name, username in members:
        try:
            member = await client.get_chat_member(chat_id, user_id)
            user = member.user

            if user.is_bot or user.is_deleted:
                continue

            name = user.first_name or first_name or "عضو"
            uname = user.username or username

            valid.append((user.id, name, uname))

        except Exception:
            continue

    random.shuffle(valid)
    return valid


async def auto_tag_worker(client):
    while True:
        await asyncio.sleep(AUTO_TAG_INTERVAL)

        for chat_id in list(tag_cycles.keys()):
            try:
                row = await get_group(chat_id)
                if not row:
                    continue

                protection, checking, strict_mode, auto_tags = row

                if not auto_tags:
                    continue

                if not tag_cycles.get(chat_id):
                    tag_cycles[chat_id] = await build_cycle(client, chat_id)

                if not tag_cycles.get(chat_id):
                    continue

                user_id, name, username = tag_cycles[chat_id].pop(0)

                if last_tagged.get(chat_id) == user_id and tag_cycles.get(chat_id):
                    tag_cycles[chat_id].append((user_id, name, username))
                    user_id, name, username = tag_cycles[chat_id].pop(0)

                last_tagged[chat_id] = user_id

                mention = f"[{name}](tg://user?id={user_id})"
                text = random.choice(TAG_MESSAGES).format(name=mention)

                await client.send_message(
                    chat_id,
                    text,
                    reply_markup=member_button(user_id, name, username),
                    disable_web_page_preview=True
                )

            except Exception as e:
                print("AUTO TAG ERROR:", e)
                continue


def register_auto_tags(app):

    @app.on_message(filters.group, group=1)
    async def collect_group(client, message):
        chat_id = message.chat.id

        if chat_id not in tag_cycles:
            tag_cycles[chat_id] = []