import psycopg2
from src.config import *
import json
from pathlib import Path

connection = psycopg2.connect(
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
)

cursor = connection.cursor()

cursor.execute("""
CREATE SCHEMA IF NOT EXISTS raw;
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS raw.telegram_messages (
    message_id BIGINT,
    channel_name TEXT,
    message_date TIMESTAMP,
    message_text TEXT,
    has_media BOOLEAN,
    image_path TEXT,
    views INT,
    forwards INT,
    PRIMARY KEY (message_id, channel_name)
);
""")
def load_json_to_postgres(cursor, connection):
    base_path = Path("data/raw/telegram_messages")

    for file in base_path.rglob("*.json"):
        print(f"Loading {file}")

        with open(file, "r", encoding="utf-8") as f:
            messages = json.load(f)

        for msg in messages:
            cursor.execute("""
                INSERT INTO raw.telegram_messages (
                    message_id,
                    channel_name,
                    message_date,
                    message_text,
                    has_media,
                    image_path,
                    views,
                    forwards
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (message_id, channel_name) DO NOTHING;
            """, (
                msg["message_id"],
                msg["channel_name"],
                msg["message_date"],
                msg["message_text"],
                msg["has_media"],
                msg["image_path"],
                msg["views"],
                msg["forwards"]
            ))

        connection.commit()

    print("All JSON files loaded successfully!")
connection.commit()
load_json_to_postgres(cursor, connection)
print("Raw table created successfully!")
print("Raw schema created successfully!")

print("Connected to PostgreSQL!")

connection.close()
