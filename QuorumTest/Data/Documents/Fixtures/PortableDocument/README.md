Small hand-written PDF files for the PDF reading tests in
Scripts/Documents/Pass (PortableDocumentDecryptionTests,
PortableDocumentTextPlacementTests, PortableDocumentEncodingTests and
PortableDocumentFormTests). make_reading_fixtures.py writes them all from
made-up text (python3 make_reading_fixtures.py); the encrypted
reading-*.pdf copies are made from reading-original.pdf with qpdf
(Apache-2.0). None comes from a real document.

The tests were written before the reader had these features, so they
fail until each one is added. These files and the tests' expected results
are fixed: don't change them to make a test pass; fix the reader instead.
The expected values come from ISO 32000-1 and ISO 32000-2 and from qpdf
--check and poppler's pdftotext, never from the reader's own output.

structure-layout.pdf is made by make_structure_fixtures.py (python3
make_structure_fixtures.py), also from made-up text, for
PortableDocumentStructureReadingTests: lists, emphasis mapped to Span, a
figure tagged at the end of the structure tree, and headings that start
pages. The same rules apply to it.

structure-format.pdf is made by make_format_fixtures.py (python3
make_format_fixtures.py), also from made-up text, for
PortableDocumentFormatReadingTests: alignment from a class map and an
attribute object, line spacing, first line indents, space between
blocks, a title page that ends early, and italic, bold and small capitals
fonts. Its expected values come from where the script draws each line.
The same rules apply to it.

structure-placement.pdf is made by make_placement_fixtures.py (python3
make_placement_fixtures.py), from made-up text, for
PortableDocumentPlacementReadingTests: a centered class on an element
inside a heading, a paragraph's own layout attributes, a paragraph set in
from the left margin, ActualText over small capitals and over a symbol, a
copyright page drawn with no tags, and a page that starts with a picture.
It uses the helpers of make_format_fixtures.py. Its expected values come
from where the script draws each line and from the attributes it writes.
The same rules apply to it.

structure-lines.pdf is made by make_line_fixtures.py (python3
make_line_fixtures.py), from made-up text, for
PortableDocumentLineReadingTests: a chapter heading whose label and title
are drawn on separate lines, a heading in a regular font, words broken
across lines inside one marked content sequence by a soft hyphen and by
a hyphen, two runs in different fonts that touch, and text in a font
named QuorumTestMissing-Regular, which no computer has. It uses the
helpers of make_format_fixtures.py. The same rules apply to it.

structure-namespaces.pdf is made by make_namespace_fixtures.py (python3
make_namespace_fixtures.py), from made-up text, for
PortableDocumentNamespaceReadingTests: a PDF 2.0 file whose elements name
the two standard structure namespaces and two made-up ones at example.org,
with role maps (/RoleMapNS) that map a type in one step, as a name alone,
and in a chain through a second namespace; a type a namespace doesn't map;
a tree role map that disagrees with the namespaces; and Artifact,
DocumentFragment and Aside elements. It uses the helpers of
make_format_fixtures.py. The same rules apply to it.
