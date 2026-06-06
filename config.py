from dotenv import load_dotenv
import os

load_dotenv()

API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
DEVELOPER_ID = int(os.getenv("DEVELOPER_ID", "0"))

BOT_NAME = "Group Security"
DEVELOPER_NAME = "𝐀𝐋 𝐃𝐔𝐋𝐀𝐈𝐌𝐈"
DEVELOPER_URL = "https://t.me/AL_Dulaimiq"

SOURCE_NAME = "𝐒𝐎𝐔𝐑𝐂𝐄 𝐀𝐋 𝐃𝐔𝐋𝐀𝐈𝐌𝐈"
SOURCE_URL = "https://t.me/Al_DulaimiQQ"

START_PHOTO = "assets/start.jpg"
DEVELOPER_PHOTO = "assets/developer.jpg"
SOURCE_PHOTO = "assets/source.jpg"

AUTO_TAG_INTERVAL = 15 * 60
DB_PATH = "data/group_guard.db"