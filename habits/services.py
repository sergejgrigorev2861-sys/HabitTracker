import os

import requests
from django.conf import settings


def send_telegram_message(chat_id: str, text: str) -> None:
    token = getattr(settings, "TELEGRAM_BOT_TOKEN", None) or os.getenv("TELEGRAM_BOT_TOKEN")
    if not token or not chat_id:
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    requests.post(
        url,
        data={"chat_id": chat_id, "text": text},
        timeout=10,
    )
    