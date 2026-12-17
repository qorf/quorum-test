#!/usr/bin/env python3
"""
Writes structure-format.pdf, the hand-made tagged PDF that
Scripts/Documents/Pass/PortableDocumentFormatReadingTests reads, to check
that the reader keeps how blocks were set: alignment, line spacing, space
between blocks, first line indents, page breaks, and fonts. Its text is
made up.

Fonts, all with WinAnsiEncoding, not embedded, with Helvetica's /Widths
from its AFM file (Adobe Core14 metrics):

- F1 Helvetica, F2 Helvetica-Oblique and F3 Helvetica-Bold, standard 14
  fonts.
- F4 LMRomanCaps10-Regular, a font with no file whose name says it draws
  small capitals, as Latin Modern's small capitals font in LaTeX's files
  is named.

Alignment comes from the structure tree's class map (ISO 32000-1, 14.7.5.2
and 14.8.5.4.3): the classes center and justify, each a Layout attribute
object with a TextAlign of Center or Justify, as LaTeX's files hold
them. One paragraph has its own attribute object instead, with a TextAlign
of End.

The text is 12 points, except the title, 20. Body lines are 21.6 points
apart: 1.5 times single spacing (1.2 times the font size). The pages are
612 by 792 points, and full pages start at a baseline of 720.

- Page 1, a title page: the title (P, class center) at a baseline of 600,
  and below it "By " in Helvetica and "A. Writer" in the small capitals
  font (P, class center) at 560. The page ends far above where other
  pages end.
- Page 2: three paragraphs of class justify and one more:
  - A: three lines from 720, the first starting 18 points in (x 90, the
    others at 72). Its second line has the word "slanted" in
    Helvetica-Oblique and "heavy" in Helvetica-Bold, with no Em or Strong
    tags.
  - B: three lines from 655.2, right after A, with no space between them,
    the first line also 18 points in.
  - C: one line, its own attribute object with TextAlign End, ending at
    x 540, with a baseline 24 points below where a line after B would go
    (566.4).
  - D: three lines, no class, all at x 72, from 12 points below where a
    line after C would go (532.8). Its last line, at 489.6, is the lowest
    on any page.
- Page 3: E, two lines from 720 at x 72, no class.

Run it from anywhere: python3 make_format_fixtures.py
The file is written beside this script. Check it with
qpdf --check structure-format.pdf.

This file and the test's expected results are fixed: don't change them to
make a test pass.

Python 3, standard library only.
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# Helvetica's advance widths for codes 32 to 126, from its AFM file
# (Adobe Core14 metrics), in thousandths of a text space unit.
HELVETICA_32_TO_126 = [
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556,
    278, 278, 584, 584, 584, 556,
    1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
    333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
    556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584,
]
assert len(HELVETICA_32_TO_126) == 95

FIRST_CODE = 32
LAST_CODE = 126
BODY_SIZE = 12
TITLE_SIZE = 20
LINE = 21.6
LEFT = 72
INDENT = 18
RIGHT = 540
PAGE_CENTER = 306
TOP = 720
SMALL_CAPS_FONT = "LMRomanCaps10-Regular"


class Objects:
    """PDF objects, numbered from 1 in the order they are reserved."""

    def __init__(self):
        self.bodies = []

    def reserve(self):
        self.bodies.append(None)
        return len(self.bodies)

    def set(self, number, body):
        self.bodies[number - 1] = body

    def add(self, body):
        number = self.reserve()
        self.set(number, body)
        return number


def stream(dictionary, data):
    if isinstance(data, str):
        data = data.encode("latin-1")
    return (b"<< " + dictionary.encode("latin-1") + b" /Length " + str(len(data)).encode() +
            b" >>\nstream\n" + data + b"\nendstream")


def build_pdf(objects, version="1.7"):
    """Object 1 is the catalog."""
    out = bytearray()
    out += ("%PDF-" + version + "\n").encode()
    out += b"%\xe2\xe3\xcf\xd3\n"
    offsets = []
    for index, body in enumerate(objects.bodies):
        if isinstance(body, str):
            body = body.encode("latin-1")
        offsets.append(len(out))
        out += str(index + 1).encode() + b" 0 obj\n" + body + b"\nendobj\n"
    table = len(out)
    out += b"xref\n0 " + str(len(objects.bodies) + 1).encode() + b"\n"
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += ("%010d 00000 n \n" % offset).encode()
    out += ("trailer\n<< /Size %d /Root 1 0 R /ID [<00112233445566778899AABBCCDDEEFF> "
            "<00112233445566778899AABBCCDDEEFF>] >>\nstartxref\n%d\n%%%%EOF\n" %
            (len(objects.bodies) + 1, table)).encode()
    return bytes(out)


def pdf_text(value):
    """A PDF literal string, with its special characters escaped."""
    return "(" + value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") + ")"


def number(value):
    """A PDF number, with no more places than it needs."""
    return ("%.2f" % value).rstrip("0").rstrip(".")


def width(value, size):
    """How wide Helvetica draws a text, in points."""
    return sum(HELVETICA_32_TO_126[ord(c) - 32] for c in value) * size / 1000.0


def line(identifier, x, y, runs):
    """Marked content showing one line at x, y: runs are (font, size, text)."""
    text = "/P <</MCID %d>> BDC BT %s %s Td" % (identifier, number(x), number(y))
    for font, size, value in runs:
        text += " /%s %d Tf %s Tj" % (font, size, pdf_text(value))
    return text + " ET EMC\n"


def plain(identifier, x, y, value):
    return line(identifier, x, y, [("F1", BODY_SIZE, value)])


def main():
    objects = Objects()
    catalog = objects.reserve()
    pages = objects.reserve()
    tree_root = objects.reserve()

    widths = " ".join(str(w) for w in HELVETICA_32_TO_126)
    fonts = {}
    for key, name in (("F1", "Helvetica"), ("F2", "Helvetica-Oblique"), ("F3", "Helvetica-Bold")):
        fonts[key] = objects.add("<< /Type /Font /Subtype /Type1 /BaseFont /%s "
                                 "/Encoding /WinAnsiEncoding /FirstChar %d /LastChar %d "
                                 "/Widths [%s] >>" % (name, FIRST_CODE, LAST_CODE, widths))
    descriptor = objects.add("<< /Type /FontDescriptor /FontName /%s /Flags 4 "
                             "/FontBBox [0 -200 1000 800] /ItalicAngle 0 /Ascent 800 "
                             "/Descent -200 /CapHeight 700 /StemV 80 >>" % SMALL_CAPS_FONT)
    fonts["F4"] = objects.add("<< /Type /Font /Subtype /Type1 /BaseFont /%s "
                              "/Encoding /WinAnsiEncoding /FirstChar %d /LastChar %d "
                              "/Widths [%s] /FontDescriptor %d 0 R >>" %
                              (SMALL_CAPS_FONT, FIRST_CODE, LAST_CODE, widths, descriptor))
    font_entries = " ".join("/%s %d 0 R" % (key, fonts[key]) for key in sorted(fonts))

    # Page 1: the title page.
    title = "A Title Page"
    one = line(0, PAGE_CENTER - width(title, TITLE_SIZE) / 2, 600, [("F1", TITLE_SIZE, title)])
    by, name = "By ", "A. Writer"
    one += line(1, PAGE_CENTER - width(by + name, BODY_SIZE) / 2, 560,
                [("F1", BODY_SIZE, by), ("F4", BODY_SIZE, name)])

    # Page 2: A, B, C and D.
    two = plain(0, LEFT + INDENT, TOP, "Body text set in justified lines, a line and a half apart,")
    two += line(1, LEFT, TOP - LINE, [("F1", BODY_SIZE, "with one "), ("F2", BODY_SIZE, "slanted"),
                                      ("F1", BODY_SIZE, " word and one "), ("F3", BODY_SIZE, "heavy"),
                                      ("F1", BODY_SIZE, " word in it, and")])
    two += plain(2, LEFT, TOP - 2 * LINE, "a first line indented.")
    b_top = TOP - 3 * LINE
    two += plain(3, LEFT + INDENT, b_top, "A second paragraph follows with no space between,")
    two += plain(4, LEFT, b_top - LINE, "and its first line is indented as well, by eighteen")
    two += plain(5, LEFT, b_top - 2 * LINE, "points.")
    c_top = b_top - 3 * LINE - 24
    signed = "Signed at the end."
    two += plain(6, RIGHT - width(signed, BODY_SIZE), c_top, signed)
    d_top = c_top - LINE - 12
    two += plain(7, LEFT, d_top, "A paragraph with space above it and no indent at all,")
    two += plain(8, LEFT, d_top - LINE, "set left, on three lines, which end the page lower")
    two += plain(9, LEFT, d_top - 2 * LINE, "than any other page does.")

    # Page 3: E.
    three = plain(0, LEFT, TOP, "The last page starts at the usual top, so it has")
    three += plain(1, LEFT, TOP - LINE, "no page break before it.")

    page_numbers = []
    for content in (one, two, three):
        content_number = objects.add(stream("", content))
        page = objects.add("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 612 792] "
                           "/Resources << /Font << %s >> >> /Contents %d 0 R >>" %
                           (pages, font_entries, content_number))
        page_numbers.append(page)
    first, second, third = page_numbers

    document = objects.reserve()

    def paragraph(page, kids, extra=""):
        return str(objects.add("<< /Type /StructElem /S /P /P %d 0 R /Pg %d 0 R /K [%s]%s >>" %
                               (document, page, " ".join(str(k) for k in kids), extra)))

    kids = [
        paragraph(first, [0], " /C /center"),
        paragraph(first, [1], " /C /center"),
        paragraph(second, [0, 1, 2], " /C /justify"),
        paragraph(second, [3, 4, 5], " /C /justify"),
        paragraph(second, [6], " /A << /O /Layout /TextAlign /End >>"),
        paragraph(second, [7, 8, 9]),
        paragraph(third, [0, 1]),
    ]

    objects.set(document, "<< /Type /StructElem /S /Document /P %d 0 R /K [%s] >>" %
                (tree_root, " ".join(k + " 0 R" for k in kids)))
    objects.set(tree_root, "<< /Type /StructTreeRoot /K [%d 0 R] /ClassMap << "
                "/center << /O /Layout /TextAlign /Center >> "
                "/justify << /O /Layout /TextAlign /Justify >> >> >>" % document)
    objects.set(pages, "<< /Type /Pages /Kids [%s] /Count 3 >>" %
                " ".join("%d 0 R" % p for p in page_numbers))
    objects.set(catalog, "<< /Type /Catalog /Pages %d 0 R /StructTreeRoot %d 0 R "
                "/MarkInfo << /Marked true >> >>" % (pages, tree_root))

    path = os.path.join(HERE, "structure-format.pdf")
    with open(path, "wb") as handle:
        handle.write(build_pdf(objects))
    print("wrote " + path)


if __name__ == "__main__":
    main()
