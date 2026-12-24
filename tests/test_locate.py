"""Exercise the installed command with synthetic documents only."""
from importlib.util import find_spec
from pathlib import Path
from subprocess import run
import sys
import tempfile
import unittest
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve().parents[1] / "reading" / "scripts" / "locate.py"


class LocateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def locate(self, *args, status=0):
        result = run([sys.executable, "-B", str(SCRIPT), *args], cwd=self.root,
                     encoding="utf-8", capture_output=True)
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        return result

    def test_characters_and_follow_on(self):
        (self.root / "文字 样例.md").write_text("甲\n\n看见 月\n光照窗台", encoding="utf-8")
        hit = self.locate("文字 样例.md", "月光")
        self.assertIn("段落 2 · 命中 [3,6)", hit.stdout)
        part = self.locate("文字 样例.md", "--unit", "2", "--read", "--start", "3", "--chars", "3")
        self.assertIn("\n月 光\n", part.stdout)
        self.assertIn("--start 6", part.stdout)

    def test_word_breaks(self):
        (self.root / "text.txt").write_text("notable\n\nNOT\nable", encoding="utf-8")
        hit = self.locate("text.txt", "not able")
        self.assertIn("段落 2", hit.stdout)
        self.assertNotIn("段落 1", hit.stdout)

    def test_sources(self):
        for name in ["a.md", "b.md"]:
            (self.root / name).write_text("信号\n\n信号", encoding="utf-8")
        result = self.locate("a.md", "信号", "--also", "a.md", "--also", "b.md",
                             "--also", "missing.md", "--limit", "1", status=2)
        self.assertEqual(result.stdout.count("段落 1"), 2)
        self.assertNotIn("段落 2", result.stdout)
        self.assertIn("missing.md", result.stdout)
        self.locate("a.md", "无匹配", "--also", "b.md", status=1)

    def test_epub(self):
        with ZipFile(self.root / "demo.epub", "w") as z:
            z.writestr("META-INF/container.xml",
                       '<container><rootfiles><rootfile full-path="book/index.opf"/></rootfiles></container>')
            z.writestr("book/index.opf",
                       '<package xmlns="http://www.idpf.org/2007/opf"><manifest>'
                       '<item id="b" href="last.xhtml"/><item id="a" href="first%20page.xhtml"/>'
                       '</manifest><spine><itemref idref="a"/><itemref idref="b"/></spine></package>')
            z.writestr("book/first page.xhtml",
                       '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>隐藏</title></head>'
                       '<body><script>隐藏</script><p><![CDATA[河]]><b>岸</b></p></body></html>')
            z.writestr("book/last.xhtml", "<html><p>往&nbsp;事</p></html>")
        self.assertIn("EPUB 1 · book/first page.xhtml", self.locate("demo.epub", "河岸").stdout)
        self.assertIn("EPUB 2", self.locate("demo.epub", "往事").stdout)
        self.locate("demo.epub", "隐藏", status=1)

    @unittest.skipUnless(find_spec("pypdf"), "PDF tests require pypdf")
    def test_pdf(self):
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        page = writer.add_blank_page(width=200, height=200)
        font = DictionaryObject({NameObject(k): NameObject(v) for k, v in (
            ("/Type", "/Font"), ("/Subtype", "/Type1"), ("/BaseFont", "/Helvetica"))})
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 10 80 Td (river bank) Tj ET")
        page[NameObject("/Contents")] = stream
        with (self.root / "sample.pdf").open("wb") as handle:
            writer.write(handle)
        result = self.locate("sample.pdf", "river bank")
        self.assertIn("PDF 页序 2", result.stdout)
        self.assertIn("1 个单元无可提取文本", result.stderr)


if __name__ == "__main__":
    unittest.main()
