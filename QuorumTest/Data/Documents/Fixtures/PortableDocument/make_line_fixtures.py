#!/usr/bin/env python3
"""
Writes structure-lines.pdf, the hand-made tagged PDF that
Scripts/Documents/Pass/PortableDocumentLineReadingTests reads, to check
how the reader joins text across lines and pieces, the weight of heading
text, and fonts that aren't installed. Its text is made up.

Fonts, all with WinAnsiEncoding, not embedded, with Helvetica's /Widths
from its AFM file (Adobe Core14 metrics), shared with
make_format_fixtures.py:

- F1 Helvetica and F2 Helvetica-Bold, standard 14 fonts.
- F3 QuorumTestMissing-Regular, a font with no file, whose name no font
  installed on a computer has: its family is Quorum Test Missing.

The page is 612 by 792 points; text is 12 points, except headings, 20.

- A: an H1 with two Span children in Helvetica-Bold, "Chapter 1" at a
  baseline of 700 and "Introduction" at 643, 57 points (2.85 times the
  size) below it, as LaTeX draws a chapter's title below its label.
- B: an H1 in Helvetica, not bold, "A Plain Title", at 580.
- C: a P with one marked content sequence over two lines, 14.4 points
  apart: "A word broken by a soft hy" and a soft hyphen (WinAnsiEncoding
  code 173, U+00AD) at 540, then "phen joins again." at 525.6.
- D: a P with one marked content sequence over two lines: "A well-" at
  490, then "known word keeps its hyphen." at 475.6.
- E: a P with one marked content sequence at 440: "Plain and " in
  Helvetica, then "bold" in Helvetica-Bold placed where it ends, so the
  two runs touch.
- F: a P in the missing font: "Text in a missing font." at 400.

Run it from anywhere: python3 make_line_fixtures.py
The file is written beside this script. Check it with
qpdf --check structure-lines.pdf.

This file and the test's expected results are fixed: don't change them to
make a test pass.

Python 3, standard library only.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from make_format_fixtures import (HELVETICA_32_TO_126, FIRST_CODE, LAST_CODE, Objects,
                                  stream, build_pdf, pdf_text, number)

LEFT = 72
SOFT_HYPHEN = "­"
MISSING_FONT = "QuorumTestMissing-Regular"


def shown(tag, identifier, runs):
    """Marked content of runs (font, size, x, y, text), each placed with Tm."""
    text = "/%s <</MCID %d>> BDC BT" % (tag, identifier)
    for font, size, x, y, value in runs:
        text += " /%s %s Tf 1 0 0 1 %s %s Tm %s Tj" % (font, number(size), number(x), number(y), pdf_text(value))
    return text + " ET EMC\n"


def main():
    objects = Objects()
    catalog = objects.reserve()
    pages = objects.reserve()
    tree_root = objects.reserve()

    widths = " ".join(str(w) for w in HELVETICA_32_TO_126)
    fonts = {}
    for key, name in (("F1", "Helvetica"), ("F2", "Helvetica-Bold")):
        fonts[key] = objects.add("<< /Type /Font /Subtype /Type1 /BaseFont /%s "
                                 "/Encoding /WinAnsiEncoding /FirstChar %d /LastChar %d "
                                 "/Widths [%s] >>" % (name, FIRST_CODE, LAST_CODE, widths))
    descriptor = objects.add("<< /Type /FontDescriptor /FontName /%s /Flags 32 "
                             "/FontBBox [0 -200 1000 800] /ItalicAngle 0 /Ascent 800 "
                             "/Descent -200 /CapHeight 700 /StemV 80 >>" % MISSING_FONT)
    fonts["F3"] = objects.add("<< /Type /Font /Subtype /Type1 /BaseFont /%s "
                              "/Encoding /WinAnsiEncoding /FirstChar %d /LastChar %d "
                              "/Widths [%s] /FontDescriptor %d 0 R >>" %
                              (MISSING_FONT, FIRST_CODE, LAST_CODE, widths, descriptor))
    font_entries = " ".join("/%s %d 0 R" % (key, fonts[key]) for key in sorted(fonts))

    plain_width = sum(HELVETICA_32_TO_126[ord(c) - 32] for c in "Plain and ") * 12 / 1000.0
    content = shown("Span", 0, [("F2", 20, LEFT, 700, "Chapter 1")])
    content += shown("Span", 1, [("F2", 20, LEFT, 643, "Introduction")])
    content += shown("H1", 2, [("F1", 20, LEFT, 580, "A Plain Title")])
    content += shown("P", 3, [("F1", 12, LEFT, 540, "A word broken by a soft hy" + SOFT_HYPHEN),
                              ("F1", 12, LEFT, 525.6, "phen joins again.")])
    content += shown("P", 4, [("F1", 12, LEFT, 490, "A well-"),
                              ("F1", 12, LEFT, 475.6, "known word keeps its hyphen.")])
    content += shown("P", 5, [("F1", 12, LEFT, 440, "Plain and "),
                              ("F2", 12, LEFT + plain_width, 440, "bold")])
    content += shown("P", 6, [("F3", 12, LEFT, 400, "Text in a missing font.")])

    content_number = objects.add(stream("", content))
    page = objects.add("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 612 792] "
                       "/Resources << /Font << %s >> >> /Contents %d 0 R >>" %
                       (pages, font_entries, content_number))

    document = objects.reserve()

    def element(tag, parent, kids):
        return objects.add("<< /Type /StructElem /S /%s /P %d 0 R /Pg %d 0 R /K [%s] >>" %
                           (tag, parent, page, " ".join(str(k) for k in kids)))

    chapter = objects.reserve()
    label = element("Span", chapter, [0])
    title = element("Span", chapter, [1])
    objects.set(chapter, "<< /Type /StructElem /S /H1 /P %d 0 R /Pg %d 0 R /K [%d 0 R %d 0 R] >>" %
                (document, page, label, title))
    kids = [chapter, element("H1", document, [2])]
    for identifier in (3, 4, 5, 6):
        kids.append(element("P", document, [identifier]))

    objects.set(document, "<< /Type /StructElem /S /Document /P %d 0 R /K [%s] >>" %
                (tree_root, " ".join("%d 0 R" % k for k in kids)))
    objects.set(tree_root, "<< /Type /StructTreeRoot /K [%d 0 R] >>" % document)
    objects.set(pages, "<< /Type /Pages /Kids [%d 0 R] /Count 1 >>" % page)
    objects.set(catalog, "<< /Type /Catalog /Pages %d 0 R /StructTreeRoot %d 0 R "
                "/MarkInfo << /Marked true >> >>" % (pages, tree_root))

    path = os.path.join(HERE, "structure-lines.pdf")
    with open(path, "wb") as handle:
        handle.write(build_pdf(objects))
    print("wrote " + path)


if __name__ == "__main__":
    main()
