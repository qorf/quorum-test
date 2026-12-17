#!/usr/bin/env python3
"""
Writes structure-namespaces.pdf, the hand-made tagged PDF that
Scripts/Documents/Pass/PortableDocumentNamespaceReadingTests reads, to
check how the reader maps structure types through PDF 2.0 namespaces
(ISO 32000-2, 14.7.4): each element's /NS, and each namespace's own role
map, /RoleMapNS. Its text and its two custom namespaces are made up; the
example.org addresses are reserved for examples and name nothing.

Namespaces:

- PDF2: http://iso.org/pdf2/ssn, standard, no role map.
- PDF17: http://iso.org/pdf/ssn, standard, no role map.
- ONE: https://example.org/ns/one, with a role map:
  chapter -> [H1 PDF2], text -> [P PDF2], float -> [Aside PDF2],
  plain -> P (a name alone: a type in the default namespace),
  step-one -> [step-two TWO].
- TWO: https://example.org/ns/two, with a role map:
  step-two -> [H2 PDF2].

The tree's role map, /RoleMap, is for the default namespace only. It maps
chapter -> P, text -> H3 and mystery -> H4, so a reader that uses it for
the elements in ONE gives them the wrong types, and custom -> H2.

The file is PDF 2.0. The page is 612 by 792 points; text is 12 points in Helvetica (F1, not
embedded, WinAnsiEncoding, /Widths shared with make_format_fixtures.py).
Under the Document element, in PDF2, in order:

- A: chapter in ONE, "Chapter Heading": H1 through ONE.
- B: text in ONE, "Mapped paragraph.": P through ONE, not the H3 of the
  tree's role map.
- C: plain in ONE, "Name form paragraph.": P, a name alone in ONE's map.
- D: step-one in ONE, "Chained heading.": step-two in TWO, then H2.
- E: mystery in ONE, "Unmapped text.": ONE's map has no entry, so its
  type stays mystery, not the H4 of the tree's role map. It holds text,
  so it is read as a paragraph.
- F: Artifact in PDF2, "Artifact text.": a PDF 2.0 Artifact element, whose
  content isn't part of the document's text.
- G: DocumentFragment in PDF2, holding a P in PDF2, "Fragment paragraph.".
- H: float in ONE (Aside), holding a P in PDF2, "Aside paragraph.".
- I: custom with no /NS, "Default namespace heading.": the default
  namespace, so the tree's role map makes it H2.
- J: P in PDF17, "Standard paragraph.": a standard namespace, so P as it
  is.

Run it from anywhere: python3 make_namespace_fixtures.py
The file is written beside this script. Check it with
qpdf --check structure-namespaces.pdf.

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
SIZE = 12
TOP = 720
LINE = 24

TEXTS = [
    "Chapter Heading",
    "Mapped paragraph.",
    "Name form paragraph.",
    "Chained heading.",
    "Unmapped text.",
    "Artifact text.",
    "Fragment paragraph.",
    "Aside paragraph.",
    "Default namespace heading.",
    "Standard paragraph.",
]


def main():
    objects = Objects()
    catalog = objects.reserve()
    pages = objects.reserve()
    tree_root = objects.reserve()

    widths = " ".join(str(w) for w in HELVETICA_32_TO_126)
    font = objects.add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                       "/Encoding /WinAnsiEncoding /FirstChar %d /LastChar %d "
                       "/Widths [%s] >>" % (FIRST_CODE, LAST_CODE, widths))

    content = ""
    for identifier, value in enumerate(TEXTS):
        y = TOP - identifier * LINE
        content += "/P <</MCID %d>> BDC BT /F1 %s Tf 1 0 0 1 %s %s Tm %s Tj ET EMC\n" % (
            identifier, number(SIZE), number(LEFT), number(y), pdf_text(value))
    content_number = objects.add(stream("", content))
    page = objects.add("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 612 792] "
                       "/Resources << /Font << /F1 %d 0 R >> >> /Contents %d 0 R >>" %
                       (pages, font, content_number))

    pdf2 = objects.add("<< /Type /Namespace /NS (http://iso.org/pdf2/ssn) >>")
    pdf17 = objects.add("<< /Type /Namespace /NS (http://iso.org/pdf/ssn) >>")
    two = objects.add("<< /Type /Namespace /NS (https://example.org/ns/two) "
                      "/RoleMapNS << /step-two [/H2 %d 0 R] >> >>" % pdf2)
    one = objects.add("<< /Type /Namespace /NS (https://example.org/ns/one) "
                      "/RoleMapNS << /chapter [/H1 %d 0 R] /text [/P %d 0 R] "
                      "/float [/Aside %d 0 R] /plain /P "
                      "/step-one [/step-two %d 0 R] >> >>" % (pdf2, pdf2, pdf2, two))

    document = objects.reserve()

    def element(tag, parent, kids, namespace):
        ns = "" if namespace is None else " /NS %d 0 R" % namespace
        return objects.add("<< /Type /StructElem /S /%s%s /P %d 0 R /Pg %d 0 R /K [%s] >>" %
                           (tag, ns, parent, page, " ".join(str(k) for k in kids)))

    kids = [
        element("chapter", document, [0], one),
        element("text", document, [1], one),
        element("plain", document, [2], one),
        element("step-one", document, [3], one),
        element("mystery", document, [4], one),
        element("Artifact", document, [5], pdf2),
    ]
    fragment = objects.reserve()
    inside = element("P", fragment, [6], pdf2)
    objects.set(fragment, "<< /Type /StructElem /S /DocumentFragment /NS %d 0 R /P %d 0 R "
                "/K [%d 0 R] >>" % (pdf2, document, inside))
    kids.append(fragment)
    aside = objects.reserve()
    inside = element("P", aside, [7], pdf2)
    objects.set(aside, "<< /Type /StructElem /S /float /NS %d 0 R /P %d 0 R "
                "/K [%d 0 R] >>" % (one, document, inside))
    kids.append(aside)
    kids.append(element("custom", document, [8], None))
    kids.append(element("P", document, [9], pdf17))

    objects.set(document, "<< /Type /StructElem /S /Document /NS %d 0 R /P %d 0 R /K [%s] >>" %
                (pdf2, tree_root, " ".join("%d 0 R" % k for k in kids)))
    objects.set(tree_root, "<< /Type /StructTreeRoot /K [%d 0 R] "
                "/RoleMap << /chapter /P /text /H3 /mystery /H4 /custom /H2 >> "
                "/Namespaces [%d 0 R %d 0 R %d 0 R %d 0 R] >>" %
                (document, pdf2, pdf17, one, two))
    objects.set(pages, "<< /Type /Pages /Kids [%d 0 R] /Count 1 >>" % page)
    objects.set(catalog, "<< /Type /Catalog /Pages %d 0 R /StructTreeRoot %d 0 R "
                "/MarkInfo << /Marked true >> >>" % (pages, tree_root))

    path = os.path.join(HERE, "structure-namespaces.pdf")
    with open(path, "wb") as handle:
        handle.write(build_pdf(objects, "2.0"))
    print("wrote " + path)


if __name__ == "__main__":
    main()
