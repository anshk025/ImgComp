import unittest
from io import BytesIO

from PIL import Image

from main import compress_image


class ImageTests(unittest.IsolatedAsyncioTestCase):
    async def test_portrait_photo_keeps_display_orientation(self):
        data = BytesIO()
        photo = Image.new("RGB", (40, 20))
        exif = photo.getexif()
        exif[274] = 6
        photo.save(data, "JPEG", exif=exif)
        result = await compress_image(data.getvalue(), ".jpg", "low")
        with Image.open(result) as image:
            self.assertEqual(image.size, (20, 40))
            self.assertNotIn(274, image.getexif())

    async def test_animated_png_is_not_flattened(self):
        data = BytesIO()
        Image.new("RGB", (8, 8)).save(
            data, "PNG", save_all=True, append_images=[Image.new("RGB", (8, 8), "red")]
        )
        with self.assertRaisesRegex(ValueError, "Animated"):
            await compress_image(data.getvalue(), ".png", "low")

    async def test_rejects_renamed_png(self):
        data = BytesIO()
        Image.new("RGB", (8, 8)).save(data, "PNG")
        with self.assertRaisesRegex(ValueError, "filename"):
            await compress_image(data.getvalue(), ".jpeg", "low")

    async def test_png_preserves_transparency_and_skips_quality_prompt(self):
        from types import SimpleNamespace
        from unittest.mock import AsyncMock, patch

        from telegram.ext import ConversationHandler
        from main import select_action

        upload = BytesIO()
        original = Image.new("RGBA", (5, 8), (20, 100, 190, 70))
        original.save(upload, "PNG")
        result = await compress_image(upload.getvalue(), ".png", "lossless")
        with Image.open(result) as decoded:
            self.assertEqual(original.tobytes(), decoded.tobytes())

        message = AsyncMock()
        message.text = "Compress"
        context = SimpleNamespace(user_data={"extension": ".png"})
        with patch("main.compress_file") as process:
            state = await select_action(SimpleNamespace(message=message), context)
        process.assert_awaited_once()
        self.assertEqual(state, ConversationHandler.END)
