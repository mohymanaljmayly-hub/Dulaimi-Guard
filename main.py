import asyncio

from pyrogram import Client

from config import API_ID, API_HASH, BOT_TOKEN
from database import init_db

from handlers.start import register_start
from handlers.developer import register_developer
from handlers.protection import register_protection
from handlers.auto_tags import register_auto_tags, auto_tag_worker


app = Client(
    "group_security_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)


async def startup():
    await init_db()
    asyncio.create_task(auto_tag_worker(app))


register_start(app)
register_developer(app)
register_protection(app)
register_auto_tags(app)


if __name__ == "__main__":
    app.loop.run_until_complete(startup())
    print("✅ Group Security Bot Started")
    app.run()