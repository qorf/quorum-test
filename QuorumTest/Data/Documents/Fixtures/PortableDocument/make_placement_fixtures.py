#!/usr/bin/env python3
"""
Writes structure-placement.pdf, the hand-made tagged PDF that
Scripts/Documents/Pass/PortableDocumentPlacementReadingTests reads, to
check more of how the reader keeps where and how text was set: alignment
on an element inside a heading, layout attributes, left indents, actual
text, a page with no tags, and a page break before a picture. Its text is
made up.

The font is F1, Helvetica, a standard 14 font with WinAnsiEncoding, not
embedded, with its /Widths from its AFM file (Adobe Core14 metrics),
shared with make_format_fixtures.py. Text is 12 points, except the title,
20; lines in one block are 14.4 points apart, single spacing (1.2 times
the font size). The pages are 612 by 792 points.

- Page 1:
  - H: an H1 whose text is in a Span child with the class center, as
    LaTeX's files put a centered title's class on the text inside its
    heading (ISO 32000-1, 14.7.5.2 and 14.8.5.4.3). The title is centered
    on x 306 at a baseline of 720.
  - A: a P with its own Layout attribute object: TextAlign Start,
    SpaceBefore 24, SpaceAfter 6, StartIndent 36 and TextIndent 18
    (14.8.5.4.2 and 14.8.5.4.3). Its two lines are drawn where those say:
    the first at x 126 (72 + 36 + 18), the second at x 108, from 672.
  - B: a P with no attributes, three lines at x 72 from 620. With the
    other lines at x 72 on odd pages, they make x 72 the left margin of
    odd pages.
  - C: a P with no attributes, two lines at x 117 from 560: 45 points
    past the margin, on both lines.
  - D: a P on one line at x 72 and baseline 100, the lowest on any page,
    "By Ada Lovelace & friends." drawn as small capitals are: "A" at 12
    points, then "DA" at 9.6 points (0.8 times 12) in a Span marked
    content sequence whose ActualText is "da", then " Lovelace " and,
    in a Span whose ActualText is "and", "&" (14.9.4).
- Page 2, a copyright page with no tags: its two lines are /Artifact
  marked content, as LaTeX's files draw such pages, centered on x 306 at
  baselines 400 and 385.6, with a page number "2" in /Artifact marked
  content of /Type /Pagination at the foot of the page.
- Page 3: F, a Figure (/Alt "A small square.") tagged before the text and
  drawn first, 100 by 100 points at x 72 from 620 to 720, then E, a P of
  two lines at x 72 from 590.

Run it from anywhere: python3 make_placement_fixtures.py
The file is written beside this script. Check it with
qpdf --check structure-placement.pdf.

This file and the test's expected results are fixed: don't change them to
make a test pass.

Python 3, standard library only.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from make_format_fixtures import (HELVETICA_32_TO_126, FIRST_CODE, LAST_CODE, Objects,
                                  stream, build_pdf, pdf_text, number, width)

BODY_SIZE = 12
TITLE_SIZE = 20
SMALL_SIZE = 9.6
LINE = 14.4
LEFT = 72
PAGE_CENTER = 306


def shown(tag, identifier, x, y, value, size=BODY_SIZE):
    """Marked content showing one line of Helvetica at x, y."""
    return "/%s <</MCID %d>> BDC BT /F1 %s Tf %s %s Td %s Tj ET EMC\n" % (
        tag, identifier, number(size), number(x), number(y), pdf_text(value))


def centered(y, value):
    return PAGE_CENTER - width(value, BODY_SIZE) / 2, y


def main():
    objects = Objects()
    catalog = objects.reserve()
    pages = objects.reserve()
    tree_root = objects.reserve()

    widths = " ".join(str(w) for w in HELVETICA_32_TO_126)
    font = objects.add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                       "/Encoding /WinAnsiEncoding /FirstChar %d /LastChar %d "
                       "/Widths [%s] >>" % (FIRST_CODE, LAST_CODE, widths))
    image = objects.add(stream("/Type /XObject /Subtype /Image /Width 2 /Height 2 "
                               "/ColorSpace /DeviceRGB /BitsPerComponent 8",
                               bytes([255, 0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 255])))

    # Page 1: H, A, B, C and D.
    title = "A Centered Title"
    one = shown("Span", 0, PAGE_CENTER - width(title, TITLE_SIZE) / 2, 720, title, TITLE_SIZE)
    one += shown("P", 1, LEFT + 36 + 18, 672, "A paragraph whose layout attributes say")
    one += shown("P", 2, LEFT + 36, 672 - LINE, "where it goes.")
    one += shown("P", 3, LEFT, 620, "A plain paragraph at the left margin,")
    one += shown("P", 4, LEFT, 620 - LINE, "three lines long, which sets where")
    one += shown("P", 5, LEFT, 620 - 2 * LINE, "the margin is.")
    one += shown("P", 6, LEFT + 45, 560, "An indented paragraph, all of its lines")
    one += shown("P", 7, LEFT + 45, 560 - LINE, "set in from the margin.")
    one += ("/P <</MCID 8>> BDC BT /F1 12 Tf %d 100 Td (By A) Tj "
            "/Span << /ActualText (da) >> BDC /F1 %s Tf (DA) Tj EMC "
            "/F1 12 Tf ( Lovelace ) Tj "
            "/Span << /ActualText (and) >> BDC (&) Tj EMC "
            "( friends.) Tj ET EMC\n" % (LEFT, number(SMALL_SIZE)))

    # Page 2: untagged.
    two = ""
    for y, value in ((400, "Copyright 2026 A. Writer"), (400 - LINE, "All rights reserved.")):
        x, y = centered(y, value)
        two += "/Artifact BMC BT /F1 12 Tf %s %s Td %s Tj ET EMC\n" % (number(x), number(y), pdf_text(value))
    two += ("/Artifact << /Type /Pagination >> BDC BT /F1 12 Tf %s 50 Td (2) Tj ET EMC\n" %
            number(PAGE_CENTER - width("2", BODY_SIZE) / 2))

    # Page 3: F, then E.
    three = "/Figure <</MCID 0>> BDC q 100 0 0 100 %d 620 cm /Im1 Do Q EMC\n" % LEFT
    three += shown("P", 1, LEFT, 590, "Text below the picture, which starts")
    three += shown("P", 2, LEFT, 590 - LINE, "this page.")

    page_numbers = []
    for content in (one, two, three):
        content_number = objects.add(stream("", content))
        page = objects.add("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 612 792] "
                           "/Resources << /Font << /F1 %d 0 R >> /XObject << /Im1 %d 0 R >> >> "
                           "/Contents %d 0 R >>" % (pages, font, image, content_number))
        page_numbers.append(page)
    first, second, third = page_numbers

    document = objects.reserve()

    def element(tag, parent, page, kids, extra=""):
        return objects.add("<< /Type /StructElem /S /%s /P %d 0 R /Pg %d 0 R /K [%s]%s >>" %
                           (tag, parent, page, " ".join(str(k) for k in kids), extra))

    heading = objects.reserve()
    title_text = element("Span", heading, first, [0], " /C /center")
    objects.set(heading, "<< /Type /StructElem /S /H1 /P %d 0 R /Pg %d 0 R /K [%d 0 R] >>" %
                (document, first, title_text))
    kids = [
        heading,
        element("P", document, first, [1, 2],
                " /A << /O /Layout /TextAlign /Start /SpaceBefore 24 /SpaceAfter 6 "
                "/StartIndent 36 /TextIndent 18 >>"),
        element("P", document, first, [3, 4, 5]),
        element("P", document, first, [6, 7]),
        element("P", document, first, [8]),
        element("Figure", document, third, [0], " /Alt (A small square.)"),
        element("P", document, third, [1, 2]),
    ]

    objects.set(document, "<< /Type /StructElem /S /Document /P %d 0 R /K [%s] >>" %
                (tree_root, " ".join("%d 0 R" % k for k in kids)))
    objects.set(tree_root, "<< /Type /StructTreeRoot /K [%d 0 R] /ClassMap << "
                "/center << /O /Layout /TextAlign /Center >> >> >>" % document)
    objects.set(pages, "<< /Type /Pages /Kids [%s] /Count 3 >>" %
                " ".join("%d 0 R" % p for p in page_numbers))
    objects.set(catalog, "<< /Type /Catalog /Pages %d 0 R /StructTreeRoot %d 0 R "
                "/MarkInfo << /Marked true >> >>" % (pages, tree_root))

    path = os.path.join(HERE, "structure-placement.pdf")
    with open(path, "wb") as handle:
        handle.write(build_pdf(objects))
    print("wrote " + path)


if __name__ == "__main__":
    main()
