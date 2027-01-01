"""Conversation tests with no Telegram connection."""
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from telegram.ext import ConversationHandler

from main import SELECTING_ACTION, handle_document, request_file


class UploadTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.message = AsyncMock()
        self.update = SimpleNamespace(message=self.message)
        self.context = SimpleNamespace(user_data={}, bot=AsyncMock())

    async def test_commands_without_files(self):
        self.message.document = None
        for command, action in [("/compress", "Compress"), ("/convert@ImgBot", "Convert")]:
            self.message.text = command
            result = await request_file(self.update, self.context)
            self.assertEqual(result, ConversationHandler.END)
            self.assertIn(action, self.message.reply_text.await_args.args[0])
        self.context.bot.get_file.assert_not_awaited()

    async def test_unnamed_upload(self):
        self.message.document = SimpleNamespace(file_name=None)
        result = await handle_document(self.update, self.context)
        self.assertEqual(result, ConversationHandler.END)
        self.assertFalse(self.context.user_data)
        self.context.bot.get_file.assert_not_awaited()

    async def test_actions_match_the_file(self):
        for name in ["a.PNG", "b.pdf", "c.Jpeg"]:
            self.message.document = SimpleNamespace(file_name=name, file_id=name)
            result = await handle_document(self.update, self.context)
            self.assertEqual(result, SELECTING_ACTION)
            self.assertEqual(self.context.user_data["file_id"], name)
            keyboard = self.message.reply_text.await_args.kwargs["reply_markup"].keyboard
            expected = ["Compress", "Convert"] if name == "a.PNG" else ["Compress"]
            self.assertEqual([button.text for button in keyboard[0]], expected)
        self.context.bot.get_file.assert_not_awaited()
