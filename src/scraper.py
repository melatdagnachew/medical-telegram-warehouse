from src.telegram_client import client

async def main():
    await client.start()
    print("Telegram Connected!")

with client:
    client.loop.run_until_complete(main())
