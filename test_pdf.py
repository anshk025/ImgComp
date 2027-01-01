import shutil
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from io import BytesIO
from pikepdf import Pdf

from main import compress_pdf


class PdfTests(unittest.IsolatedAsyncioTestCase):
    @unittest.skipUnless(shutil.which("gs"), "Ghostscript required")
    async def test_real_ghostscript_preserves_page_count(self):
        data = BytesIO()
        with Pdf.new() as pdf:
            pdf.add_blank_page()
            pdf.add_blank_page()
            pdf.save(data)
        result = await compress_pdf(data.getvalue(), "low")
        with Pdf.open(result) as pdf:
            self.assertEqual(len(pdf.pages), 2)

    async def test_timeout_cleans_up_both_files(self):
        def timeout(command, **kwargs):
            Path(command[-1]).with_name("output.pdf").write_bytes(b"partial")
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])

        with patch("main.subprocess.run", side_effect=timeout) as run:
            with self.assertRaises(subprocess.TimeoutExpired):
                await compress_pdf(b"test", "medium")
            self.assertFalse(Path(run.call_args.args[0][-1]).parent.exists())
