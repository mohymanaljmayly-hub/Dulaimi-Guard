from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import (
    DEVELOPER_NAME,
    DEVELOPER_URL,
    SOURCE_NAME,
    SOURCE_URL,
    DEVELOPER_PHOTO,
    SOURCE_PHOTO
)


def register_developer(app):

    @app.on_message(filters.text & filters.regex(r"^(المطور|مطور)$"))
    async def developer(client, message):
        try:
            await message.reply_photo(
                photo=DEVELOPER_PHOTO,
                caption=f"👨🏻‍💻 {DEVELOPER_NAME}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(DEVELOPER_NAME, url=DEVELOPER_URL)]
                ])
            )
        except Exception as e:
            print("DEVELOPER PHOTO ERROR:", e)
            await message.reply_text(
                f"👨🏻‍💻 {DEVELOPER_NAME}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(DEVELOPER_NAME, url=DEVELOPER_URL)]
                ])
            )

    @app.on_message(filters.text & filters.regex(r"^(السورس|سورس)$"))
    async def source(client, message):
        try:
            await message.reply_photo(
                photo=SOURCE_PHOTO,
                caption=f"📢 {SOURCE_NAME}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("📢 قناة السورس", url=SOURCE_URL)],
                    [InlineKeyboardButton("👨🏻‍💻 المطور", url=DEVELOPER_URL)]
                ])
            )
        except Exception as e:
            print("SOURCE PHOTO ERROR:", e)
            await message.reply_text(
                f"📢 {SOURCE_NAME}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("📢 قناة السورس", url=SOURCE_URL)],
                    [InlineKeyboardButton("👨🏻‍💻 المطور", url=DEVELOPER_URL)]
                ])
            )