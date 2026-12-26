"""Telegram channel adapter for the MiniOpenClaw gateway."""

from __future__ import annotations

import asyncio
import logging

from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

logger = logging.getLogger(__name__)
TELEGRAM_MAX_LENGTH = 4096


class TelegramAdapter:
    def __init__(self, bot_token: str, allow_from: list[str], queue: asyncio.Queue) -> None:
        self._allow_from = {str(user) for user in allow_from}
        self._queue = queue
        self._app = Application.builder().token(bot_token).build()
        self._app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self._on_message))

    async def _on_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not update.effective_user or not update.effective_chat or not update.message:
            return
        sender_id = str(update.effective_user.id)
        if self._allow_from and sender_id not in self._allow_from:
            logger.warning("Ignored message from unauthorized user %s", sender_id)
            return
        await self._queue.put({
            "channel": "telegram",
            "chat_id": str(update.effective_chat.id),
            "sender_id": sender_id,
            "text": update.message.text or "",
        })

    async def send(self, chat_id: str, text: str) -> None:
        while text:
            chunk, text = text[:TELEGRAM_MAX_LENGTH], text[TELEGRAM_MAX_LENGTH:]
            await self._app.bot.send_message(chat_id=chat_id, text=chunk)

    async def start(self) -> None:
        await self._app.initialize()
        await self._app.start()
        await self._app.updater.start_polling()

    async def stop(self) -> None:
        await self._app.updater.stop()
        await self._app.stop()
        await self._app.shutdown()
