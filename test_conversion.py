"""Exercise Telegram's in-memory file flow without a network connection."""
import unittest
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import AsyncMock

from PIL import Image
from pikepdf import Pdf

from main import convert_png_to_pdf


class ConversionTests(unittest.IsolatedAsyncioTestCase):
    async def test_png_upload_returns_one_page_pdf(self):
        upload = BytesIO()
        Image.new("RGB", (12, 8), "blue").save(upload, format="PNG")
        remote = AsyncMock()
        remote.download_as_bytearray.return_value = bytearray(upload.getvalue())
        bot = AsyncMock()
        bot.get_file.return_value = remote
        context = SimpleNamespace(
            bot=bot, user_data={"file_id": "test", "filename": "page.one.png"}
        )
        message = AsyncMock()
        await convert_png_to_pdf(SimpleNamespace(message=message), context)

        message.reply_document.assert_awaited_once()
        reply = message.reply_document.await_args.kwargs
        self.assertEqual(reply["filename"], "page.one.pdf")
        with Pdf.open(reply["document"]) as pdf:
            self.assertEqual(len(pdf.pages), 1)
            self.assertEqual(len(pdf.pages[0].Resources.XObject), 1)
        message.reply_text.assert_not_awaited()
