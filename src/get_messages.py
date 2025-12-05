#!/usr/bin/env python3
import argparse
import logging
import os
from datetime import datetime, timezone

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


def parse_date(date_str):
    """Преобразует строку YYYY-MM-DD в объект datetime с UTC."""
    if not date_str:
        return None
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.replace(tzinfo=timezone.utc)
    except ValueError:
        logger.error(f"Неверный формат даты: {date_str}. Используйте YYYY-MM-DD.")
        exit(1)


def get_chat_id(title):
    logger.info(f"Searching for chat: '{title}'...")
    for dialog in client.iter_dialogs():
        if dialog.name == title:
            logger.info(f"Found chat ID: {dialog.id}")
            return dialog.id
    return None


def fetch_and_save_messages(chat_id, min_date=None, max_date=None, limit=None):
    if not chat_id:
        logger.error("Chat ID not found. Aborting.")
        return

    logger.info(
        f"Starting fetch | After: {min_date} | Before: {max_date} | Limit: {limit}"
    )

    scanned_count = 0
    saved_count = 0

    with open("messages.txt", "w", encoding="utf-8") as file:
        # iter_messages идет от новых к старым.
        # offset_date=max_date заставляет начать с "max_date" и идти в прошлое.
        for message in client.iter_messages(chat_id, offset_date=max_date, limit=limit):
            # Если мы дошли до сообщения, которое старее, чем min_date, останавливаемся
            if min_date and message.date < min_date:
                logger.info(f"Reached limit date ({min_date}). Stopping.")
                break

            scanned_count += 1

            if message.text:
                sender = message.sender_id or "Unknown"
                clean_text = message.text.replace("\n", " ")
                file.write(f"{message.date} - {sender}: {clean_text}\n")
                saved_count += 1

            if scanned_count % 1000 == 0:
                logger.info(
                    f"Progress: Scanned {scanned_count} messages... (Saved {saved_count} texts)"
                )

    logger.info(
        f"Finished! Total scanned: {scanned_count}. Total saved: {saved_count}."
    )


def main():
    # 1. Парсинг аргументов командной строки
    parser = argparse.ArgumentParser(description="Telegram Chat Scraper")
    parser.add_argument(
        "--after", type=str, help="Искать сообщения ПОСЛЕ этой даты (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--before", type=str, help="Искать сообщения ДО этой даты (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--limit", type=int, help="Максимальное количество сообщений для проверки"
    )

    args = parser.parse_args()

    min_date = parse_date(args.after)
    max_date = parse_date(args.before)

    client.start(phone=PHONE_NUMBER)

    chat_id = get_chat_id(CHAT_TITLE)

    # Передаем параметры фильтрации
    fetch_and_save_messages(
        chat_id, min_date=min_date, max_date=max_date, limit=args.limit
    )

    client.disconnect()
    logger.info("Client disconnected.")


if __name__ == "__main__":
    main()
