"""
Makes the fake documents for Tests/KnownLoss*.quorum. Every file here was
made by this script from made-up text; none comes from a real document.

Run once:  python3 -I Tests/Fixtures/Loss/make-fixtures.py
The output is kept in this folder. Don't change the files or this script to
make a test pass: the tests describe what should happen, and the fix
belongs in the readers and writers.

Uses only the Python standard library, and /usr/bin/sips (macOS) to turn
the PNG into a JPEG.
"""
import os
import struct
import subprocess
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
FIXED_TIME = (2026, 1, 1, 0, 0, 0)

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
V = "urn:schemas-microsoft-com:vml"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
CT = "application/vnd.openxmlformats-officedocument.wordprocessingml."


def png(width, height, rgb):
    """A small solid-color PNG."""
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    row = b"\x00" + bytes(rgb) * width
    raw = row * height
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def write(name, data):
    path = os.path.join(HERE, name)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, newline="" if mode == "w" else None) as f:
        f.write(data)
    return path


def docx(name, body, parts=None, relations="", types="", section=""):
    """A minimal Word file: body is the XML inside w:body."""
    parts = parts or {}
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W}" xmlns:r="{R}" xmlns:wp="{WP}" xmlns:a="{A}" '
        f'xmlns:pic="{PIC}" xmlns:c="{C}" xmlns:m="{M}" xmlns:v="{V}">'
        f"<w:body>{body}{section}</w:body></w:document>")
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Default Extension="jpeg" ContentType="image/jpeg"/>'
        f'<Override PartName="/word/document.xml" ContentType="{CT}document.main+xml"/>'
        f"{types}</Types>")
    package_relations = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="{PKG}">'
        f'<Relationship Id="rId1" Type="{REL}officeDocument" Target="word/document.xml"/>'
        "</Relationships>")
    document_relations = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="{PKG}">{relations}</Relationships>')
    path = os.path.join(HERE, name)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        def add(entry, data):
            info = zipfile.ZipInfo(entry, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
        add("[Content_Types].xml", content_types)
        add("_rels/.rels", package_relations)
        add("word/document.xml", document)
        add("word/_rels/document.xml.rels", document_relations)
        for entry, data in parts.items():
            add(entry, data)


def paragraph(words, properties="", run_properties=""):
    run = f"<w:rPr>{run_properties}</w:rPr>" if run_properties else ""
    pp = f"<w:pPr>{properties}</w:pPr>" if properties else ""
    return f'<w:p>{pp}<w:r>{run}<w:t xml:space="preserve">{words}</w:t></w:r></w:p>'


def picture_run(relation, description, floating):
    graphic = (
        f'<a:graphic><a:graphicData uri="{PIC}"><pic:pic>'
        f'<pic:nvPicPr><pic:cNvPr id="1" name="fake"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{relation}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="381000" cy="381000"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        "</pic:pic></a:graphicData></a:graphic>")
    properties = f'<wp:extent cx="381000" cy="381000"/><wp:docPr id="1" name="fake" descr="{description}"/>'
    if floating:
        frame = (
            '<wp:anchor distT="0" distB="0" distL="114300" distR="114300" simplePos="0" '
            'relativeHeight="1" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1">'
            '<wp:simplePos x="0" y="0"/>'
            '<wp:positionH relativeFrom="page"><wp:posOffset>2743200</wp:posOffset></wp:positionH>'
            '<wp:positionV relativeFrom="page"><wp:posOffset>1828800</wp:posOffset></wp:positionV>'
            f"{properties}<wp:wrapSquare wrapText=\"bothSides\"/>{graphic}</wp:anchor>")
    else:
        frame = f"<wp:inline>{properties}{graphic}</wp:inline>"
    return f"<w:r><w:drawing>{frame}</w:drawing></w:r>"


def image_relation(relation, target):
    return f'<Relationship Id="{relation}" Type="{REL}image" Target="{target}"/>'


def main():
    red = png(4, 4, (200, 30, 30))
    write("picture.png", red)
    jpeg = os.path.join(HERE, "picture.jpeg")
    subprocess.run(["/usr/bin/sips", "-s", "format", "jpeg", os.path.join(HERE, "picture.png"),
                    "--out", jpeg], check=True, capture_output=True)
    with open(jpeg, "rb") as f:
        jpeg_bytes = f.read()

    # ----- Markdown -----
    write("front-matter.md", "---\ntitle: A Fake Report\nauthor: Nobody Real\n---\n\n# Body\n\nSome text.\n")
    write("html-block.md", '# Notes\n\n<div class="fake-note">\nA made-up note.\n</div>\n\nAfter the note.\n')
    write("html-comment.md", "# Notes\n\n<!-- a made-up hidden comment -->\n\nVisible text.\n")
    write("inline-html.md", "Press <kbd>Ctrl</kbd> and read <span title=\"fake\">this</span>.\n")
    write("soft-breaks.md", "This fake paragraph is\nwrapped over three\nsource lines.\n")
    write("reference-links.md", "Read the [fake guide][guide] first.\n\n[guide]: https://example.com/guide \"Guide\"\n")
    write("emphasis-markers.md", "Some _emphasis_ and __strong__ text.\n")
    write("bullet-markers.md", "+ first fake item\n+ second fake item\n")
    write("setext-heading.md", "A Fake Heading\n==============\n\nText.\n")
    write("indented-code.md", "Code:\n\n    let x = 1\n")
    write("entities.md", "Copyright &copy; nobody.\n")
    write("crlf.md", "# Windows file\r\n\r\nA line.\r\n")

    # ----- Word -----
    docx("tracked-changes.docx", (
        '<w:p><w:r><w:t xml:space="preserve">Kept </w:t></w:r>'
        '<w:ins w:id="1" w:author="Fake Editor" w:date="2026-01-01T00:00:00Z"><w:r><w:t xml:space="preserve">added </w:t></w:r></w:ins>'
        '<w:del w:id="2" w:author="Fake Editor" w:date="2026-01-01T00:00:00Z"><w:r><w:delText xml:space="preserve">removed </w:delText></w:r></w:del>'
        "<w:r><w:t>words.</w:t></w:r></w:p>"))

    header = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr xmlns:w="{W}">{paragraph("Fake Header Text")}</w:hdr>'
    footer = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="{W}">{paragraph("Fake Footer Text")}</w:ftr>'
    docx("header-footer.docx", paragraph("Body text."),
         parts={"word/header1.xml": header, "word/footer1.xml": footer},
         relations=(f'<Relationship Id="rId2" Type="{REL}header" Target="header1.xml"/>'
                    f'<Relationship Id="rId3" Type="{REL}footer" Target="footer1.xml"/>'),
         types=(f'<Override PartName="/word/header1.xml" ContentType="{CT}header+xml"/>'
                f'<Override PartName="/word/footer1.xml" ContentType="{CT}footer+xml"/>'),
         section='<w:sectPr><w:headerReference w:type="default" r:id="rId2"/><w:footerReference w:type="default" r:id="rId3"/></w:sectPr>')

    docx("landscape.docx", paragraph("A wide fake page."),
         section='<w:sectPr><w:pgSz w:w="15840" w:h="12240" w:orient="landscape"/><w:pgMar w:top="720" w:right="720" w:bottom="720" w:left="720" w:header="360" w:footer="360" w:gutter="0"/></w:sectPr>')

    chart = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><c:chartSpace xmlns:c="{C}" xmlns:a="{A}">'
             '<c:chart><c:plotArea><c:layout/><c:barChart><c:barDir val="col"/><c:grouping val="clustered"/>'
             '<c:ser><c:idx val="0"/><c:order val="0"/><c:val><c:numLit><c:ptCount val="2"/>'
             '<c:pt idx="0"><c:v>3</c:v></c:pt><c:pt idx="1"><c:v>5</c:v></c:pt></c:numLit></c:val></c:ser>'
             '<c:axId val="1"/><c:axId val="2"/></c:barChart></c:plotArea></c:chart></c:chartSpace>')
    docx("chart.docx", paragraph("Before the chart.") + (
        '<w:p><w:r><w:drawing><wp:inline><wp:extent cx="3000000" cy="2000000"/>'
        '<wp:docPr id="1" name="Fake Chart" descr="A made-up bar chart"/>'
        f'<a:graphic><a:graphicData uri="{C}"><c:chart r:id="rId2"/></a:graphicData></a:graphic>'
        "</wp:inline></w:drawing></w:r></w:p>") + paragraph("After the chart."),
         parts={"word/charts/chart1.xml": chart},
         relations=f'<Relationship Id="rId2" Type="{REL}chart" Target="charts/chart1.xml"/>',
         types='<Override PartName="/word/charts/chart1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/>')

    docx("formatting.docx", paragraph("Fake red Georgia words.", run_properties=
         '<w:rFonts w:ascii="Georgia" w:hAnsi="Georgia"/><w:color w:val="FF0000"/><w:sz w:val="32"/>'))

    docx("centered.docx", paragraph("A centered fake line.", properties='<w:jc w:val="center"/>'))

    docx("highlight-green.docx", paragraph("Fake green highlight.", run_properties='<w:highlight w:val="green"/>'))

    docx("bookmark.docx", (
        '<w:p><w:bookmarkStart w:id="0" w:name="FakeResults"/><w:r><w:t>Fake Results</w:t></w:r><w:bookmarkEnd w:id="0"/></w:p>'
        + paragraph("Filler.")
        + '<w:p><w:hyperlink w:anchor="FakeResults"><w:r><w:t>Go to the results</w:t></w:r></w:hyperlink></w:p>'))

    docx("field.docx", '<w:p><w:fldSimple w:instr=" DATE "><w:r><w:t>1/1/2026</w:t></w:r></w:fldSimple></w:p>')

    docx("floating-picture.docx", "<w:p>" + picture_run("rId2", "A fake red square", True) + "</w:p>",
         parts={"word/media/picture.png": red},
         relations=image_relation("rId2", "media/picture.png"))

    docx("jpeg-picture.docx", "<w:p>" + picture_run("rId2", "A fake red square", False) + "</w:p>",
         parts={"word/media/picture.jpeg": jpeg_bytes},
         relations=image_relation("rId2", "media/picture.jpeg"))

    docx("equation.docx", '<w:p><m:oMath><m:r><m:t>x=2</m:t></m:r></m:oMath></w:p>')

    docx("text-box.docx", (
        '<w:p><w:r><w:pict><v:shape style="width:200pt;height:50pt"><v:textbox><w:txbxContent>'
        + paragraph("Fake text box words.") + "</w:txbxContent></v:textbox></v:shape></w:pict></w:r></w:p>"))

    styles = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="{W}">'
              '<w:style w:type="paragraph" w:styleId="FakeCallout"><w:name w:val="Fake Callout"/>'
              '<w:pPr><w:ind w:left="360"/></w:pPr><w:rPr><w:i/></w:rPr></w:style></w:styles>')
    docx("custom-style.docx", paragraph("A fake callout.", properties='<w:pStyle w:val="FakeCallout"/>'),
         parts={"word/styles.xml": styles},
         relations=f'<Relationship Id="rId2" Type="{REL}styles" Target="styles.xml"/>',
         types=f'<Override PartName="/word/styles.xml" ContentType="{CT}styles+xml"/>')

    docx("indent-spacing.docx", paragraph("Indented fake paragraph.",
         properties='<w:spacing w:after="480"/><w:ind w:left="720"/>'))

    comments = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:comments xmlns:w="{W}">'
                '<w:comment w:id="0" w:author="Fake Reviewer" w:date="2026-01-01T00:00:00Z">'
                + paragraph("Fake comment text.") + "</w:comment></w:comments>")
    docx("comments.docx", (
        '<w:p><w:commentRangeStart w:id="0"/><w:r><w:t>Commented fake words.</w:t></w:r>'
        '<w:commentRangeEnd w:id="0"/><w:r><w:commentReference w:id="0"/></w:r></w:p>'),
         parts={"word/comments.xml": comments},
         relations=f'<Relationship Id="rId2" Type="{REL}comments" Target="comments.xml"/>',
         types=f'<Override PartName="/word/comments.xml" ContentType="{CT}comments+xml"/>')


if __name__ == "__main__":
    main()
