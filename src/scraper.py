from telethon.errors import UsernameNotOccupiedError
from src.telegram_client import client
from src.channels import CHANNELS
import json
from pathlib import Path
from datetime import datetime

from telethon.errors import UsernameNotOccupiedError
from src.telegram_client import client
from src.channels import CHANNELS

def save_messages(channel_name, messages):
    today = datetime.now().strftime("%Y-%m-%d")

    folder = Path(f"data/raw/telegram_messages/{today}")
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / f"{channel_name}.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=4)

async def main():
    await client.start()

    for channel in CHANNELS:
        try:
            entity = await client.get_entity(channel)

            print(f"\nScraping {entity.title}...")

            messages = []

            async for message in client.iter_messages(entity, limit=100):

                messages.append({
                    "message_id": message.id,
                    "channel_name": entity.title,
                    "message_date": message.date.isoformat() if message.date else None,
                    "message_text": message.text,
                    "views": message.views,
                    "forwards": message.forwards,
                    "has_media": message.media is not None,
                    "image_path": ""
                })

            save_messages(entity.username, messages)

            print(f"Saved {len(messages)} messages.")

        except UsernameNotOccupiedError:
            print(f"{channel} not found.")

        except Exception as e:
            print(f"Error: {e}")

with client:
    client.loop.run_until_complete(main())
