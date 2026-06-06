import aiosqlite
from config import DB_PATH


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:

        await db.execute("""
        CREATE TABLE IF NOT EXISTS groups (
            chat_id INTEGER PRIMARY KEY,
            protection INTEGER DEFAULT 0,
            checking INTEGER DEFAULT 0,
            strict_mode INTEGER DEFAULT 0,
            auto_tags INTEGER DEFAULT 0
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS members (
            chat_id INTEGER,
            user_id INTEGER,
            first_name TEXT,
            username TEXT,
            PRIMARY KEY(chat_id, user_id)
        )
        """)

        await db.commit()


async def add_group(chat_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO groups(chat_id) VALUES(?)",
            (chat_id,)
        )
        await db.commit()


async def set_setting(chat_id, field, value):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"UPDATE groups SET {field} = ? WHERE chat_id = ?",
            (value, chat_id)
        )
        await db.commit()


async def get_group(chat_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT protection, checking, strict_mode, auto_tags
            FROM groups
            WHERE chat_id = ?
            """,
            (chat_id,)
        )
        return await cursor.fetchone()


async def save_member(chat_id, user_id, first_name, username):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT OR REPLACE INTO members
            (chat_id, user_id, first_name, username)
            VALUES (?, ?, ?, ?)
            """,
            (
                chat_id,
                user_id,
                first_name,
                username
            )
        )
        await db.commit()


async def get_member(chat_id, user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT first_name, username
            FROM members
            WHERE chat_id = ? AND user_id = ?
            """,
            (chat_id, user_id)
        )
        return await cursor.fetchone()


async def get_members(chat_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT user_id, first_name, username
            FROM members
            WHERE chat_id = ?
            """,
            (chat_id,)
        )
        return await cursor.fetchall()
    
async def delete_member(chat_id, user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM members WHERE chat_id = ? AND user_id = ?",
            (chat_id, user_id)
        )
        await db.commit()