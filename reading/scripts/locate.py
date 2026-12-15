"""Read-only local lookup. Unit numbers are 1-based, never printed page numbers."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import posixpath
import re
import sys
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('head', 'script', 'style'):
            self.hidden += 1
        elif tag in ('p', 'div', 'li', 'br', 'h1', 'h2', 'h3', 'section'):
            self.parts.append(' ')

    def handle_endtag(self, tag):
        if tag in ('head', 'script', 'style'):
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def epub(path, unit):
    with ZipFile(path) as z:
        def read(name):
            if z.getinfo(name).file_size > 32 * 1024**2:
                raise ValueError('EPUB 内单个文档过大，请只提供所需章节')
            return z.read(name)

        meta = ET.fromstring(read('META-INF/container.xml'))
        opf = meta.find('.//{*}rootfile')
        if opf is None:
            raise ValueError('找不到 EPUB 书目文件')
        name = opf.attrib['full-path']
        book = ET.fromstring(read(name))
        files = {x.attrib['id']: x.attrib['href'] for x in book.findall('.//{*}manifest/{*}item')}
        for i, ref in enumerate(book.findall('.//{*}spine/{*}itemref'), 1):
            if unit and unit != i:
                continue
            href = files[ref.attrib['idref']]
            member = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(urlsplit(href).path)))
            data = read(member)
            html = Text()
            html.feed(data.decode('utf-16' if data.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'))
            html.close()
            yield f'EPUB {i} · {member}', ''.join(html.parts)


def units(path, unit):
    kind = path.suffix.lower()
    if kind == '.epub':
        yield from epub(path, unit)
    elif kind == '.pdf':
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError('此 Python 环境缺少 pypdf，请使用本地 PDF 阅读工具')
        pdf = PdfReader(path)
        if pdf.is_encrypted and not pdf.decrypt(''):
            raise ValueError('PDF 已加密，请提供可读摘录')
        for i in ([unit] if unit else range(1, len(pdf.pages) + 1)):
            if i <= len(pdf.pages):
                yield f'PDF 页序 {i}', pdf.pages[i - 1].extract_text() or ''
    elif kind in ('.txt', '.md', '.markdown'):
        for i, block in enumerate(re.split(r'\n\s*\n', path.read_text(encoding='utf-8-sig').strip()), 1):
            if not unit or unit == i:
                yield f'段落 {i}', block
    else:
        raise ValueError('支持 EPUB、PDF、UTF-8 TXT 和 Markdown')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('book', type=Path)
    parser.add_argument('term', nargs='?', default='')
    parser.add_argument('--unit', type=int)
    parser.add_argument('--limit', type=int, default=8)
    args = parser.parse_args()
    if args.limit < 1 or (args.unit is not None and args.unit < 1):
        parser.error('单元序号和条数必须为正数')
    needle = re.sub(r'\s+', '', args.term)
    pattern = re.compile(r'\s*'.join(map(re.escape, needle)), re.I) if needle else None
    count = hits = empty = 0
    for label, raw in units(args.book, args.unit):
        count += 1
        text = ' '.join(raw.split())
        if not text:
            empty += 1
        if not pattern:
            print(label, text[:240 if args.unit else 70] or '［无可提取文本］')
            hits += 1
        else:
            for match in pattern.finditer(text):
                print(label, text[max(0, match.start()-100):match.end()+100])
                hits += 1
                if hits >= args.limit:
                    break
        if hits >= args.limit:
            print('达到条数上限，未展示其余结果。', file=sys.stderr)
            break
    if not count:
        raise ValueError('没有此单元或未找到正文目录')
    if empty:
        print(f'{empty} 个单元无可提取文本，可能有空白页或扫描页，需查看原页。', file=sys.stderr)
    if not hits:
        print('在已提取文本中未命中，请核对版本、同义词或扫描页。', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(f'读取未完成（{type(exc).__name__}）：{exc}')
