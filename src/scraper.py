from telethon.errors import UsernameNotOccupiedError
from src.telegram_client import client
from src.channels import CHANNELS
import json
from pathlib import Path
from datetime import datetime
import logging
from telethon.errors import FloodWaitError
import asyncio
from pathlib import Path

# Create logs directory if it doesn't exist
Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    filename="logs/scraper.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def save_messages(channel_name, messages):
    today = datetime.now().strftime("%Y-%m-%d")

    folder = Path(f"data/raw/telegram_messages/{today}")
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / f"{channel_name}.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=4)

async def download_image(message, channel_name):
    """
    Download an image from a Telegram message if it exists.
    Returns the image path or None.
    """

    if not message.photo:
        return None

    image_folder = Path(f"data/raw/images/{channel_name}")
    image_folder.mkdir(parents=True, exist_ok=True)

    image_path = image_folder / f"{message.id}.jpg"

    await client.download_media(
        message.photo,
        file=str(image_path)
    )

    return str(image_path)

async def main():
    await client.start()

    for channel in CHANNELS:
        try:
            entity = await client.get_entity(channel)

            logging.info(f"Started scraping {entity.title}")
            print(f"Scraping {entity.title}...")

            messages = []

            async for message in client.iter_messages(entity, limit=100):

                image_path = await download_image(
                    message,
                    entity.username
                )

                messages.append({
                    "message_id": message.id,
                    "channel_name": entity.title,
                    "message_date": message.date.isoformat() if message.date else None,
                    "message_text": message.text,
                    "views": message.views,
                    "forwards": message.forwards,
                    "has_media": message.media is not None,
                    "image_path": image_path
                })

            save_messages(entity.username, messages)

            logging.info(f"Saved {len(messages)} messages from {entity.title}")

        except UsernameNotOccupiedError:
            print(f"{channel} not found.")

        except FloodWaitError as e:
            logging.warning(
                f"Flood wait for {e.seconds} seconds while scraping {channel}"
            )
            print(f"Waiting {e.seconds} seconds...")
            await asyncio.sleep(e.seconds)

with client:
    client.loop.run_until_complete(main())
