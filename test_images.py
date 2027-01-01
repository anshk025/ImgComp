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
