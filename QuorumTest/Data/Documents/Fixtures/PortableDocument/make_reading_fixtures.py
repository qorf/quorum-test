#!/usr/bin/env python3
"""
Writes the small, hand-made PDF files that the PDF reading tests use
(Scripts/Documents/Pass/PortableDocumentDecryptionTests,
PortableDocumentTextPlacementTests, PortableDocumentEncodingTests and
PortableDocumentFormTests). Every file is made from made-up text; none
comes from a real document. The fonts are the standard 14 Helvetica,
not embedded, with the /Widths given here: the reader works on codes,
not glyph outlines.

The encrypted copies are made from reading-original.pdf with qpdf
(Apache-2.0), which must be installed (Homebrew: /opt/homebrew/bin/qpdf).

Run it from anywhere: python3 make_reading_fixtures.py
The files are written beside this script. Check them with
qpdf --check <file> and read the oracle text with pdftotext -layout.

These files and the tests' expected results are fixed: don't change them
to make a test pass.

Python 3, standard library only.
"""

import os
import shutil
import subprocess
import sys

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


def widths_text(values):
    return "[" + " ".join(str(v) for v in values) + "]"


def full_widths():
    """Widths for codes 0 to 255: Helvetica's for 32 to 126, 500 elsewhere."""
    return [500] * 32 + HELVETICA_32_TO_126 + [500] * (256 - 127)


def stream(dictionary, data):
    if isinstance(data, str):
        data = data.encode("latin-1")
    return (b"<< " + dictionary.encode("latin-1") + b" /Length " + str(len(data)).encode() +
            b" >>\nstream\n" + data + b"\nendstream")


def build_pdf(objects, info_number=None, version="1.7"):
    """objects: bodies (bytes or str) numbered from 1; object 1 is the catalog."""
    out = bytearray()
    out += ("%PDF-" + version + "\n").encode()
    out += b"%\xe2\xe3\xcf\xd3\n"
    offsets = []
    for index, body in enumerate(objects):
        if isinstance(body, str):
            body = body.encode("latin-1")
        offsets.append(len(out))
        out += str(index + 1).encode() + b" 0 obj\n" + body + b"\nendobj\n"
    table = len(out)
    out += b"xref\n0 " + str(len(objects) + 1).encode() + b"\n"
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += ("%010d 00000 n \n" % offset).encode()
    trailer = "<< /Size %d /Root 1 0 R" % (len(objects) + 1)
    if info_number is not None:
        trailer += " /Info %d 0 R" % info_number
    trailer += " /ID [<0123456789ABCDEF0123456789ABCDEF> <0123456789ABCDEF0123456789ABCDEF>] >>"
    out += b"trailer\n" + trailer.encode() + b"\n"
    out += b"startxref\n" + str(table).encode() + b"\n%%EOF\n"
    return bytes(out)


def write(name, data):
    path = os.path.join(HERE, name)
    with open(path, "wb") as handle:
        handle.write(data)
    print("wrote", name)


def helvetica(encoding_entry, first, last, widths):
    entry = ""
    if encoding_entry:
        entry = " /Encoding " + encoding_entry
    return ("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica" + entry +
            " /FirstChar %d /LastChar %d /Widths %s >>" % (first, last, widths_text(widths)))


def to_unicode_map(lines):
    """A ToUnicode CMap with two-byte codes; lines are bfchar or bfrange blocks."""
    body = ("/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n"
            "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n"
            "/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n"
            "1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n" + lines +
            "endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend")
    return stream("", body)


def hex_codes(value):
    """Two-byte codes equal to each character's ASCII code, as a hex string."""
    return "<" + "".join("%04X" % ord(c) for c in value) + ">"


# ---------------------------------------------------------------------------
# reading-original.pdf: a tagged one-page file, encrypted by qpdf below.
# ---------------------------------------------------------------------------

def reading_original():
    content = ("/H1 << /MCID 0 >> BDC BT /F1 18 Tf 1 0 0 1 72 720 Tm (Reading Test) Tj ET EMC\n"
               "/P << /MCID 1 >> BDC BT /F1 12 Tf 1 0 0 1 72 690 Tm (Plain words for decryption.) Tj ET EMC")
    objects = [
        "<< /Type /Catalog /Pages 2 0 R /StructTreeRoot 5 0 R /MarkInfo << /Marked true >> /Lang (en-US) >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> "
        "/Contents 6 0 R /StructParents 0 >>",
        helvetica("/WinAnsiEncoding", 32, 126, HELVETICA_32_TO_126),
        "<< /Type /StructTreeRoot /K 7 0 R /ParentTree 10 0 R /ParentTreeNextKey 1 >>",
        stream("", content),
        "<< /Type /StructElem /S /Document /P 5 0 R /K [8 0 R 9 0 R] >>",
        "<< /Type /StructElem /S /H1 /P 7 0 R /Pg 3 0 R /K 0 >>",
        "<< /Type /StructElem /S /P /P 7 0 R /Pg 3 0 R /K 1 >>",
        "<< /Nums [0 [8 0 R 9 0 R]] >>",
        "<< /Title (Reading Test) /Producer (make_reading_fixtures.py) >>",
    ]
    write("reading-original.pdf", build_pdf(objects, info_number=11))


def encrypted_copies():
    qpdf = shutil.which("qpdf") or "/opt/homebrew/bin/qpdf"
    original = os.path.join(HERE, "reading-original.pdf")
    # Empty user password, owner password "owner", printing and copying
    # restricted: the common case of a file anyone can open.
    variants = [
        ("reading-rc4-40.pdf", ["", "owner", "40", "--print=n", "--extract=n"], True),
        ("reading-rc4-128.pdf", ["", "owner", "128", "--use-aes=n", "--print=none", "--extract=n"], True),
        ("reading-aes-128.pdf", ["", "owner", "128", "--use-aes=y", "--print=none", "--extract=n"], False),
        ("reading-aes-256.pdf", ["", "owner", "256", "--print=none", "--extract=n"], False),
        # A file that needs a user password to open.
        ("reading-user-password.pdf", ["user", "owner", "256"], False),
    ]
    for name, arguments, weak in variants:
        command = [qpdf, "--static-id"]
        if weak:
            command.append("--allow-weak-crypto")
        command += ["--encrypt"] + arguments + ["--", original, os.path.join(HERE, name)]
        subprocess.run(command, check=True)
        print("wrote", name)


# ---------------------------------------------------------------------------
# text-placement.pdf: character and word spacing, horizontal scaling, rise,
# and advancing by glyph widths (ISO 32000-1, 9.3, 9.4.4, 9.7.4).
# ---------------------------------------------------------------------------

def text_placement():
    reset = "0 Tc 0 Tw 100 Tz 0 Ts "
    lines = [
        # 0: two pieces of one word, shown one after the other.
        "/P << /MCID 0 >> BDC BT " + reset + "/F1 10 Tf 1 0 0 1 100 700 Tm (Hel) Tj (lo) Tj ET EMC",
        # 1: character spacing 2.
        "/P << /MCID 1 >> BDC BT " + reset + "/F1 10 Tf 2 Tc 1 0 0 1 100 680 Tm (Wor) Tj (ld) Tj ET EMC",
        # 2: word spacing 5, applied to the single-byte code 32.
        "/P << /MCID 2 >> BDC BT " + reset + "/F1 10 Tf 5 Tw 1 0 0 1 100 660 Tm (Big ) Tj (cat) Tj ET EMC",
        # 3: horizontal scaling 50.
        "/P << /MCID 3 >> BDC BT " + reset + "/F1 10 Tf 50 Tz 1 0 0 1 100 640 Tm (Sm) Tj (all) Tj ET EMC",
        # 4: text rise 5, then back to 0.
        "/P << /MCID 4 >> BDC BT " + reset + "/F1 10 Tf 1 0 0 1 100 600 Tm 5 Ts (Up) Tj 0 Ts (level) Tj ET EMC",
        # 5: the second piece placed by Td exactly where the first ends.
        "/P << /MCID 5 >> BDC BT " + reset + "/F1 10 Tf 1 0 0 1 100 560 Tm (Pie) Tj 14.45 0 Td (ces) Tj ET EMC",
        # 6: the second piece placed by Tm exactly where the first ends.
        "/P << /MCID 6 >> BDC BT " + reset + "/F1 10 Tf 1 0 0 1 100 540 Tm (Fra) Tj 1 0 0 1 115 540 Tm (gment) Tj ET EMC",
        # 7: two words far apart on one line.
        "/P << /MCID 7 >> BDC BT " + reset + "/F1 10 Tf 1 0 0 1 100 520 Tm (Left) Tj 1 0 0 1 300 520 Tm (Right) Tj ET EMC",
        # 8: TJ with a 1000 adjustment, then Tj.
        "/P << /MCID 8 >> BDC BT " + reset + "/F1 10 Tf 1 0 0 1 100 500 Tm [(Ki) -1000 (te)] TJ (Tail) Tj ET EMC",
        # 9: a font whose /Widths are 1000 for A to Z.
        "/P << /MCID 9 >> BDC BT " + reset + "/F3 10 Tf 1 0 0 1 100 480 Tm (AB) Tj (CD) Tj ET EMC",
        # 10: a CID font's /W widths.
        "/P << /MCID 10 >> BDC BT " + reset + "/F2 10 Tf 1 0 0 1 100 460 Tm <00010002> Tj <0003> Tj ET EMC",
        # 11: a CID font's /DW default width.
        "/P << /MCID 11 >> BDC BT " + reset + "/F2 10 Tf 1 0 0 1 100 440 Tm <0003> Tj <00010001> Tj ET EMC",
        # 12: word spacing doesn't apply to the two-byte code 0x0020.
        "/P << /MCID 12 >> BDC BT " + reset + "/F2 10 Tf 5 Tw 1 0 0 1 100 420 Tm <00040020> Tj <0005> Tj ET EMC",
    ]
    content = "\n".join(lines)
    cid_map = to_unicode_map("6 beginbfchar\n<0001> <0041>\n<0002> <0042>\n<0003> <0043>\n"
                             "<0004> <0044>\n<0005> <0045>\n<0020> <0020>\nendbfchar\n")
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R /F2 5 0 R /F3 6 0 R >> >> "
        "/Contents 7 0 R >>",
        helvetica("/WinAnsiEncoding", 32, 126, HELVETICA_32_TO_126),
        "<< /Type /Font /Subtype /Type0 /BaseFont /Helvetica /Encoding /Identity-H /DescendantFonts [8 0 R] /ToUnicode 10 0 R >>",
        helvetica("/WinAnsiEncoding", 65, 90, [1000] * 26),
        stream("", content),
        "<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Helvetica "
        "/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
        "/FontDescriptor 9 0 R /DW 1000 /W [1 [600 700]] /CIDToGIDMap /Identity >>",
        "<< /Type /FontDescriptor /FontName /Helvetica /Flags 32 /FontBBox [-166 -225 1000 931] "
        "/ItalicAngle 0 /Ascent 718 /Descent -207 /CapHeight 718 /StemV 88 >>",
        cid_map,
    ]
    write("text-placement.pdf", build_pdf(objects))


# ---------------------------------------------------------------------------
# simple-encodings.pdf: simple fonts with no ToUnicode (ISO 32000-1, 9.6.6,
# 9.10.2 and Annex D).
# ---------------------------------------------------------------------------

def simple_encodings():
    # (font, hex codes) for each MCID in order.
    cases = [
        ("F4", "93 51 75 6F 74 65 64 94"),  # 0 WinAnsi: quotedblleft Quoted quotedblright
        ("F4", "41 96 42"),                 # 1 WinAnsi: A endash B
        ("F4", "95 20 49 74 65 6D"),        # 2 WinAnsi: bullet space Item
        ("F4", "80 35"),                    # 3 WinAnsi: Euro 5
        ("F4", "49 92 6D"),                 # 4 WinAnsi: I quoteright m
        ("F5", "D2 4D 61 63 D3"),           # 5 MacRoman: quotedblleft Mac quotedblright
        ("F5", "A5 20 44 6F 74"),           # 6 MacRoman: bullet space Dot
        ("F5", "43 61 66 8E"),              # 7 MacRoman: Caf eacute
        ("F5", "31 D0 32"),                 # 8 MacRoman: 1 endash 2
        ("F6", "60 51 27"),                 # 9 Standard: quoteleft Q quoteright
        ("F6", "AA 53 BA"),                 # 10 Standard: quotedblleft S quotedblright
        ("F6", "B7 20 50"),                 # 11 Standard: bullet space P
        ("F6", "33 B1 34"),                 # 12 Standard: 3 endash 4
        ("F7", "01 20 4E"),                 # 13 Differences: bullet space N
        ("F7", "02 44 03"),                 # 14 Differences: quotedblleft D quotedblright
        ("F7", "31 04 32"),                 # 15 Differences: 1 uni2192 2
        ("F7", "41"),                       # 16 Differences: 65 is /B
        ("F7", "93 57 94"),                 # 17 base WinAnsi for codes not in Differences
        ("F7", "05 39"),                    # 18 Differences: Euro 9
        ("F7", "4C 06"),                    # 19 Differences: L arrowright
        ("F8", "01 60 41 27"),              # 20 Differences over the built-in Standard
    ]
    lines = []
    y = 740
    for identifier, (font, codes) in enumerate(cases):
        lines.append("/P << /MCID %d >> BDC BT /%s 12 Tf 1 0 0 1 72 %d Tm <%s> Tj ET EMC"
                     % (identifier, font, y, codes.replace(" ", "")))
        y -= 20
    content = "\n".join(lines)
    widths = full_widths()
    differences = ("<< /Type /Encoding /BaseEncoding /WinAnsiEncoding /Differences "
                   "[1 /bullet /quotedblleft /quotedblright /uni2192 /Euro /arrowright 65 /B] >>")
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << "
        "/F4 4 0 R /F5 5 0 R /F6 6 0 R /F7 7 0 R /F8 8 0 R >> >> /Contents 9 0 R >>",
        helvetica("/WinAnsiEncoding", 0, 255, widths),
        helvetica("/MacRomanEncoding", 0, 255, widths),
        # No /Encoding: Helvetica's built-in encoding, StandardEncoding.
        helvetica("", 0, 255, widths),
        helvetica(differences, 0, 255, widths),
        helvetica("<< /Type /Encoding /Differences [1 /bullet] >>", 0, 255, widths),
        stream("", content),
    ]
    write("simple-encodings.pdf", build_pdf(objects))


# ---------------------------------------------------------------------------
# form-xobjects.pdf: a tagged file whose text is drawn by form XObjects
# (ISO 32000-1, 8.10 and 14.7.4.3).
# ---------------------------------------------------------------------------

def form_xobjects():
    # The page's own content. The page's resources have no /FX font: the
    # forms' text uses the /FX in their own /Resources.
    page = ("/H1 << /MCID 2 >> BDC BT /F1 18 Tf 1 0 0 1 72 740 Tm (Form XObjects) Tj ET EMC\n"
            "/P << /MCID 0 >> BDC q 1 0 0 1 10 20 cm /Fm1 Do Q EMC\n"
            "/P << /MCID 1 >> BDC /Fm2 Do EMC\n"
            "/Fm4 Do")
    form1 = "BT /FX 12 Tf 5 10 Td " + hex_codes("Inside a form") + " Tj ET"
    form2 = "/Fm3 Do"
    form3 = "BT /FX 12 Tf 0 0 Td " + hex_codes("Nested form text") + " Tj ET"
    form4 = "/P << /MCID 0 >> BDC BT /FX 12 Tf 72 300 Td " + hex_codes("Form own MCID") + " Tj ET EMC"
    fx_map = to_unicode_map("1 beginbfrange\n<0020> <007E> <0020>\nendbfrange\n")
    font_resources = "/Resources << /Font << /FX 12 0 R >> >>"
    objects = [
        # 1
        "<< /Type /Catalog /Pages 2 0 R /StructTreeRoot 5 0 R /MarkInfo << /Marked true >> /Lang (en-US) >>",
        # 2
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        # 3
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> "
        "/XObject << /Fm1 13 0 R /Fm2 14 0 R /Fm4 16 0 R >> >> /Contents 6 0 R /StructParents 0 >>",
        # 4
        helvetica("/WinAnsiEncoding", 32, 126, HELVETICA_32_TO_126),
        # 5
        "<< /Type /StructTreeRoot /K 7 0 R /ParentTree 11 0 R /ParentTreeNextKey 2 >>",
        # 6
        stream("", page),
        # 7
        "<< /Type /StructElem /S /Document /P 5 0 R /K [8 0 R 9 0 R 10 0 R 20 0 R] >>",
        # 8
        "<< /Type /StructElem /S /H1 /P 7 0 R /Pg 3 0 R /K 2 >>",
        # 9
        "<< /Type /StructElem /S /P /P 7 0 R /Pg 3 0 R /K 0 >>",
        # 10
        "<< /Type /StructElem /S /P /P 7 0 R /Pg 3 0 R /K 1 >>",
        # 11: page MCIDs 0, 1, 2; the form Fm4's MCID 0.
        "<< /Nums [0 [9 0 R 10 0 R 8 0 R] 1 [20 0 R]] >>",
        # 12: a font only the forms' resources name.
        "<< /Type /Font /Subtype /Type0 /BaseFont /Helvetica /Encoding /Identity-H /DescendantFonts [17 0 R] /ToUnicode 19 0 R >>",
        # 13: Fm1, moved by its /Matrix.
        stream("/Type /XObject /Subtype /Form /BBox [0 0 300 100] /Matrix [1 0 0 1 100 600] " + font_resources, form1),
        # 14: Fm2, which draws Fm3; only Fm2's resources name Fm3.
        stream("/Type /XObject /Subtype /Form /BBox [0 0 300 100] /Matrix [1 0 0 1 100 400] "
               "/Resources << /XObject << /Fm3 15 0 R >> >>", form2),
        # 15: Fm3, scaled 2 by its /Matrix.
        stream("/Type /XObject /Subtype /Form /BBox [0 0 300 100] /Matrix [2 0 0 2 20 30] " + font_resources, form3),
        # 16: Fm4, with its own marked content, MCID 0 (14.7.4.3).
        stream("/Type /XObject /Subtype /Form /BBox [0 0 612 792] /StructParents 1 " + font_resources, form4),
        # 17
        "<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Helvetica "
        "/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
        "/FontDescriptor 18 0 R /DW 500 /CIDToGIDMap /Identity >>",
        # 18
        "<< /Type /FontDescriptor /FontName /Helvetica /Flags 32 /FontBBox [-166 -225 1000 931] "
        "/ItalicAngle 0 /Ascent 718 /Descent -207 /CapHeight 718 /StemV 88 >>",
        # 19
        fx_map,
        # 20: a paragraph whose content is in Fm4 (a marked-content reference with /Stm).
        "<< /Type /StructElem /S /P /P 7 0 R /Pg 3 0 R /K << /Type /MCR /Pg 3 0 R /Stm 16 0 R /MCID 0 >> >>",
    ]
    write("form-xobjects.pdf", build_pdf(objects))


def main():
    reading_original()
    encrypted_copies()
    text_placement()
    simple_encodings()
    form_xobjects()
    return 0


if __name__ == "__main__":
    sys.exit(main())
