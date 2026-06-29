from telethon import TelegramClient
from src.config import API_ID, API_HASH

client = TelegramClient(
    "medical_scraper",
    API_ID,
    API_HASH
)
