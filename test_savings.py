import unittest
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from main import compress_file


class SavingsTests(unittest.IsolatedAsyncioTestCase):
    async def test_only_deliver_smaller_files(self):
        for ext, worker in [(".png", "compress_image"), (".pdf", "compress_pdf")]:
            for size in (75, 100, 101):
                with self.subTest(ext=ext, size=size):
                    message = AsyncMock()
                    bot = AsyncMock()
                    bot.get_file.return_value.download_as_bytearray.return_value = bytes(100)
                    data = dict(file_id="1", filename="demo" + ext, extension=ext,
                                compression_level="high")
                    with patch("main." + worker, return_value=BytesIO(bytes(size))):
                        await compress_file(SimpleNamespace(message=message),
                                            SimpleNamespace(bot=bot, user_data=data))
                    if size == 75:
                        self.assertIn("25.0%", message.reply_document.await_args.kwargs["caption"])
                    else:
                        message.reply_document.assert_not_awaited()
                        message.reply_text.assert_awaited_once()
