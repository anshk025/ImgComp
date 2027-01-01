import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from telegram.ext import ConversationHandler

from main import SELECTING_COMPRESSION, select_compression, convert_png_to_pdf


class ProcessingTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.message = AsyncMock()
        self.update = SimpleNamespace(message=self.message)
        data = {"file_id": "demo", "filename": "demo.png", "extension": ".png"}
        self.context = SimpleNamespace(user_data=data, bot=AsyncMock())

    async def test_invalid_level_can_be_corrected(self):
        self.message.text = "small"
        state = await select_compression(self.update, self.context)
        self.assertEqual(state, SELECTING_COMPRESSION)
        self.context.bot.get_file.assert_not_awaited()
        self.assertNotIn("compression_level", self.context.user_data)
        self.message.text = " MEDIUM "
        with patch("main.compress_file", new_callable=AsyncMock) as process:
            state = await select_compression(self.update, self.context)
            process.assert_awaited_once()
        self.assertEqual(state, ConversationHandler.END)
        self.assertEqual(self.context.user_data["compression_level"], "medium")

    async def test_download_error_is_reported_without_logging_its_url(self):
        self.message.text = "Low"
        self.context.bot.get_file.side_effect = RuntimeError("private URL")
        for handler in (select_compression, convert_png_to_pdf):
            with self.assertLogs("main", level="ERROR") as logs:
                await handler(self.update, self.context)
            self.assertNotIn("private URL", str(logs.output))
            self.assertIn("try again", self.message.reply_text.await_args.args[0])
            self.message.reply_document.assert_not_awaited()
