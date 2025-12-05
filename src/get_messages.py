#!/usr/bin/env python3
import logging
import os

from dotenv import load_dotenv
from telethon.sync import TelegramClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("get_messages.log", mode="w", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

load_dotenv()

API_ID = int(os.getenv("TG_API_ID"))
API_HASH = os.getenv("TG_API_HASH")
PHONE_NUMBER = os.getenv("TG_PHONE")
CHAT_TITLE = os.getenv("TG_CHAT_TITLE")

client = TelegramClient("session_name", API_ID, API_HASH)


def get_chat_id(title):
    logger.info(f"Searching for chat: '{title}'...")
    for dialog in client.iter_dialogs():
        if dialog.name == title:
            logger.info(f"Found chat ID: {dialog.id}")
            return dialog.id
    return None


def fetch_and_save_messages(chat_id):
    if not chat_id:
        logger.error("Chat ID not found. Aborting.")
        return

    logger.info(f"Starting message fetch for ID: {chat_id}...")

    scanned_count = 0
    saved_count = 0

    with open("messages.txt", "w", encoding="utf-8") as file:
        for message in client.iter_messages(chat_id):
            scanned_count += 1

            if message.text:
                sender = message.sender_id or "Unknown"
                clean_text = message.text.replace("\n", " ")
                file.write(f"{message.date} - {sender}: {clean_text}\n")
                saved_count += 1

            if scanned_count % 10000 == 0:
                logger.info(
                    f"Progress: Scanned {scanned_count} messages... (Saved {saved_count} texts)"
                )

    logger.info(
        f"Finished! Total scanned: {scanned_count}. Total saved: {saved_count}."
    )


def main():
    client.start(phone=PHONE_NUMBER)

    chat_id = get_chat_id(CHAT_TITLE)
    fetch_and_save_messages(chat_id)

    client.disconnect()
    logger.info("Client disconnected.")


if __name__ == "__main__":
    main()
