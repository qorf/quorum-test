#!/usr/bin/env python3
"""
Writes structure-layout.pdf, the hand-made tagged PDF that
Scripts/Documents/Pass/PortableDocumentStructureReadingTests reads. Its
text is made up. The font is the standard 14 Helvetica with
WinAnsiEncoding, not embedded, with its /Widths from Helvetica's AFM file
(Adobe Core14 metrics); code 149 is the bullet.

The file has three pages, each starting with a level 1 heading:

- Page 1: a paragraph with an Em and a Strong element (mapped to Span by
  the role map, as LaTeX's files do), a list whose labels are [1] and [2]
  (kept as text: they are not bullets or numbers), a list with bullet
  labels and a list numbered from 3.
- Page 2: a paragraph, a 2 by 2 pixel image drawn 100 points square with
  a caption below it, and a paragraph below the caption.
- Page 3: a paragraph, and a paragraph of three lines, each its own
  marked content: the first ends in a soft hyphen (code 173, which the
  font's ToUnicode map gives as U+00AD, as LaTeX's fonts do) and the
  second in a hyphen, both breaking a word across lines.

The caption is a Lbl ("Figure 1:") and a P, as LaTeX tags captions.

The figure and its caption are tagged at the end of the structure tree,
inside an Aside after page 3's paragraph, as LaTeX tags floats. Nothing
in the text points to them: only their page and place on it say where
they belong.

Run it from anywhere: python3 make_structure_fixtures.py
The file is written beside this script. Check it with
qpdf --check structure-layout.pdf.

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

# Helvetica's bullet, code 149 in WinAnsiEncoding, is 350 wide; its
# hyphen, code 173 (a soft hyphen in the ToUnicode map), is 333.
BULLET_CODE = 149
BULLET_WIDTH = 350
SOFT_HYPHEN_CODE = 173
SOFT_HYPHEN_WIDTH = 333
FIRST_CODE = 32
LAST_CODE = 173


def to_unicode():
    """A ToUnicode CMap: codes 32 to 126 as themselves, the bullet and the soft hyphen."""
    lines = ["/CIDInit /ProcSet findresource begin", "12 dict begin", "begincmap",
             "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
             "/CMapName /Adobe-Identity-UCS def", "/CMapType 2 def",
             "1 begincodespacerange", "<00> <FF>", "endcodespacerange",
             "1 beginbfrange", "<20> <7E> <0020>", "endbfrange",
             "2 beginbfchar", "<95> <2022>", "<AD> <00AD>", "endbfchar",
             "endcmap", "CMapName currentdict /CMap defineresource pop", "end", "end"]
    return "\n".join(lines)

FONT_SIZE = 12
LEFT = 72
INDENT = 96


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


def shown(tag, identifier, x, y, value):
    """Marked content showing one line of text at x, y."""
    return ("/%s <</MCID %d>> BDC BT /F1 %d Tf %d %d Td %s Tj ET EMC\n" %
            (tag, identifier, FONT_SIZE, x, y, pdf_text(value)))


def pieces(tag_and_identifiers, x, y, words):
    """Several pieces of marked content on one line, each after the last."""
    text = "BT /F1 %d Tf %d %d Td\n" % (FONT_SIZE, x, y)
    for (tag, identifier), value in zip(tag_and_identifiers, words):
        text += "/%s <</MCID %d>> BDC %s Tj EMC\n" % (tag, identifier, pdf_text(value))
    return text + "ET\n"


def main():
    objects = Objects()
    catalog = objects.reserve()
    pages = objects.reserve()
    tree_root = objects.reserve()

    widths = []
    for code in range(FIRST_CODE, LAST_CODE + 1):
        if code <= 126:
            widths.append(HELVETICA_32_TO_126[code - 32])
        elif code == BULLET_CODE:
            widths.append(BULLET_WIDTH)
        elif code == SOFT_HYPHEN_CODE:
            widths.append(SOFT_HYPHEN_WIDTH)
        else:
            widths.append(0)
    unicode_map = objects.add(stream("", to_unicode()))
    font = objects.add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                       "/Encoding /WinAnsiEncoding /FirstChar %d /LastChar %d /Widths [%s] "
                       "/ToUnicode %d 0 R >>" %
                       (FIRST_CODE, LAST_CODE, " ".join(str(w) for w in widths), unicode_map))

    # A 2 by 2 pixel RGB image: red, green, blue and white.
    pixels = bytes([255, 0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 255])
    image = objects.add(stream("/Type /XObject /Subtype /Image /Width 2 /Height 2 "
                               "/ColorSpace /DeviceRGB /BitsPerComponent 8", pixels))

    # Page 1. Words in one paragraph are separate pieces of marked content.
    one = shown("H1", 0, LEFT, 720, "First chapter")
    one += pieces([("Span", 1), ("Span", 2), ("Span", 3), ("Span", 4), ("Span", 5)], LEFT, 690,
                  ["Some text with an ", "emphasized", " word and a ", "strong", " word."])
    one += shown("P", 6, LEFT, 670, "References:")
    one += shown("Lbl", 7, LEFT, 650, "[1]")
    one += shown("LBody", 8, INDENT, 650, "Alpha reference.")
    one += shown("Lbl", 9, LEFT, 635, "[2]")
    one += shown("LBody", 10, INDENT, 635, "Beta reference.")
    one += shown("Lbl", 11, LEFT, 615, chr(BULLET_CODE))
    one += shown("P", 12, INDENT, 615, "Bullet one.")
    one += shown("Lbl", 13, LEFT, 600, chr(BULLET_CODE))
    one += shown("P", 14, INDENT, 600, "Bullet two.")
    one += shown("Lbl", 15, LEFT, 580, "3.")
    one += shown("P", 16, INDENT, 580, "Item three.")
    one += shown("Lbl", 17, LEFT, 565, "4.")
    one += shown("P", 18, INDENT, 565, "Item four.")

    # Page 2: the picture is drawn between two paragraphs, its caption below it.
    two = shown("H1", 0, LEFT, 720, "Second chapter")
    two += shown("P", 1, LEFT, 690, "Text before the figure.")
    two += "/Figure <</MCID 2>> BDC q 100 0 0 100 %d 560 cm /Im1 Do Q EMC\n" % LEFT
    two += shown("Lbl", 3, LEFT, 540, "Figure 1:")
    two += shown("P", 5, LEFT + 54, 540, "A small picture.")
    two += shown("P", 4, LEFT, 510, "Text after the figure.")

    three = shown("H1", 0, LEFT, 720, "Third chapter")
    three += shown("P", 1, LEFT, 690, "Last text.")
    three += shown("P", 2, LEFT, 660, "A soft hyphen splits pro" + chr(SOFT_HYPHEN_CODE))
    three += shown("P", 3, LEFT, 645, "fessional words, and a hyphen splits self-")
    three += shown("P", 4, LEFT, 630, "accessibility.")

    page_numbers = []
    for content in (one, two, three):
        content_number = objects.add(stream("", content))
        page = objects.add("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 612 792] "
                           "/Resources << /Font << /F1 %d 0 R >> /XObject << /Im1 %d 0 R >> >> "
                           "/Contents %d 0 R >>" % (pages, font, image, content_number))
        page_numbers.append(page)
    first, second, third = page_numbers

    def element(kind, parent, page, kids, extra=""):
        """A structure element; kids are MCIDs (integers) or element numbers (strings)."""
        number = objects.reserve()
        parts = []
        for kid in kids:
            parts.append(str(kid) if isinstance(kid, int) else kid + " 0 R")
        page_entry = (" /Pg %d 0 R" % page) if page else ""
        objects.set(number, "<< /Type /StructElem /S /%s /P %d 0 R%s /K [%s]%s >>" %
                    (kind, parent, page_entry, " ".join(parts), extra))
        return str(number)

    document = objects.reserve()
    kids = []
    kids.append(element("H1", document, first, [0]))

    paragraph = objects.reserve()
    emphasis = element("Em", paragraph, first, [2])
    strong = element("Strong", paragraph, first, [4])
    objects.set(paragraph, "<< /Type /StructElem /S /P /P %d 0 R /Pg %d 0 R /K [1 %s 0 R 3 %s 0 R 5] >>" %
                (document, first, emphasis, strong))
    kids.append(str(paragraph))
    kids.append(element("P", document, first, [6]))

    def list_of(items):
        """A list of items, each a (label MCID, body MCID, body holds a P) triple."""
        number = objects.reserve()
        entries = []
        for label, body, holds_paragraph in items:
            item = objects.reserve()
            label_element = element("Lbl", item, first, [label])
            body_element = objects.reserve()
            if holds_paragraph:
                inner = element("P", body_element, first, [body])
                objects.set(body_element, "<< /Type /StructElem /S /LBody /P %d 0 R /K [%s 0 R] >>" %
                            (item, inner))
            else:
                objects.set(body_element, "<< /Type /StructElem /S /LBody /P %d 0 R /Pg %d 0 R /K [%d] >>" %
                            (item, first, body))
            objects.set(item, "<< /Type /StructElem /S /LI /P %d 0 R /K [%s 0 R %d 0 R] >>" %
                        (number, label_element, body_element))
            entries.append("%d 0 R" % item)
        objects.set(number, "<< /Type /StructElem /S /L /P %d 0 R /K [%s] >>" % (document, " ".join(entries)))
        return str(number)

    kids.append(list_of([(7, 8, False), (9, 10, False)]))
    kids.append(list_of([(11, 12, True), (13, 14, True)]))
    kids.append(list_of([(15, 16, True), (17, 18, True)]))

    kids.append(element("H1", document, second, [0]))
    kids.append(element("P", document, second, [1]))
    kids.append(element("P", document, second, [4]))
    kids.append(element("H1", document, third, [0]))
    kids.append(element("P", document, third, [1]))
    kids.append(element("P", document, third, [2, 3, 4]))

    aside = objects.reserve()
    caption = objects.reserve()
    caption_label = element("Lbl", caption, second, [3])
    caption_text = element("P", caption, second, [5])
    objects.set(caption, "<< /Type /StructElem /S /Caption /P %d 0 R /K [%s 0 R %s 0 R] >>" %
                (aside, caption_label, caption_text))
    caption = str(caption)
    figure = element("Figure", aside, second, [2], " /Alt (A small square.)")
    objects.set(aside, "<< /Type /StructElem /S /Aside /P %d 0 R /K [%s 0 R %s 0 R] >>" %
                (document, caption, figure))
    kids.append(str(aside))

    objects.set(document, "<< /Type /StructElem /S /Document /P %d 0 R /K [%s] >>" %
                (tree_root, " ".join(k + " 0 R" for k in kids)))
    objects.set(tree_root, "<< /Type /StructTreeRoot /K [%d 0 R] "
                "/RoleMap << /Em /Span /Strong /Span >> >>" % document)
    objects.set(pages, "<< /Type /Pages /Kids [%s] /Count 3 >>" %
                " ".join("%d 0 R" % p for p in page_numbers))
    objects.set(catalog, "<< /Type /Catalog /Pages %d 0 R /StructTreeRoot %d 0 R "
                "/MarkInfo << /Marked true >> >>" % (pages, tree_root))

    path = os.path.join(HERE, "structure-layout.pdf")
    with open(path, "wb") as handle:
        handle.write(build_pdf(objects))
    print("wrote " + path)


if __name__ == "__main__":
    main()
