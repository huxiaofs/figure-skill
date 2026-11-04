"""Embed a subset of a system TTF into a PDF page as a new Type0/Identity-H font resource.

Use when the figure's own embedded subset lacks glyphs you need (e.g. bold 'C', 'V', 'b', '-')
AND the system font is the same family (verify outlines match first: see verify_same_outlines).

    from addfont import embed_ttf_subset, verify_same_outlines
    embed_ttf_subset(pdf, pg, "/System/Library/Fonts/Supplemental/Comic Sans MS Bold.ttf",
                     "Behavior-Contrastive Calibration Teacher Set Value", "/F20", "ComicSansMS-Bold")
    ts = Typeset(pdf)            # AFTER embedding, so font_info() sees /F20
    ts.T("Value", size, res="/F20")

Codes in the content stream are the font's own glyph ids (CIDToGIDMap Identity, gids retained).
"""
import io
import pikepdf
from fontTools import subset
from fontTools.ttLib import TTFont


def embed_ttf_subset(pdf, pg, ttf_path, chars, res_name, psname):
    src = TTFont(ttf_path)
    fstype = src['OS/2'].fsType
    if fstype & 0x0002:
        raise RuntimeError("font %s has restricted embedding (fsType=%d)" % (ttf_path, fstype))
    upem = src['head'].unitsPerEm
    cmap = src.getBestCmap()
    chars = sorted(set(chars) | {' '})
    missing = [c for c in chars if ord(c) not in cmap]
    if missing:
        raise KeyError("chars not in %s: %r" % (ttf_path, missing))
    gid_of = {c: src.getGlyphID(cmap[ord(c)]) for c in chars}
    adv = {c: src['hmtx'][cmap[ord(c)]][0] for c in chars}

    opts = subset.Options()
    opts.retain_gids = True
    opts.layout_features = []
    opts.notdef_outline = True
    opts.hinting = False
    opts.glyph_names = False
    opts.drop_tables += ['DSIG', 'GPOS', 'GSUB', 'GDEF', 'kern']
    sb = subset.Subsetter(opts)
    sb.populate(text=''.join(chars))
    sb.subset(src)
    buf = io.BytesIO(); src.save(buf); data = buf.getvalue()

    ff = pdf.make_stream(data)          # pikepdf flate-compresses on save
    ff['/Length1'] = len(data)

    head, hhea = src['head'], src['hhea']
    sc = 1000.0 / upem
    desc = pdf.make_indirect(pikepdf.Dictionary(
        Type=pikepdf.Name('/FontDescriptor'), FontName=pikepdf.Name('/' + psname),
        Flags=4, ItalicAngle=0, Ascent=int(hhea.ascent * sc), Descent=int(hhea.descent * sc),
        CapHeight=700, StemV=80,
        FontBBox=[int(head.xMin * sc), int(head.yMin * sc), int(head.xMax * sc), int(head.yMax * sc)],
        FontFile2=ff))
    W = pikepdf.Array()
    for c in chars:
        W.append(gid_of[c]); W.append(pikepdf.Array([round(adv[c] * sc)]))
    cid = pdf.make_indirect(pikepdf.Dictionary(
        Type=pikepdf.Name('/Font'), Subtype=pikepdf.Name('/CIDFontType2'),
        BaseFont=pikepdf.Name('/' + psname),
        CIDSystemInfo=pikepdf.Dictionary(Registry=pikepdf.String('Adobe'),
                                         Ordering=pikepdf.String('Identity'), Supplement=0),
        FontDescriptor=desc, CIDToGIDMap=pikepdf.Name('/Identity'), DW=1000, W=W))
    lines = ["/CIDInit /ProcSet findresource begin 12 dict begin begincmap",
             "/CMapName /Adobe-Identity-UCS def /CMapType 2 def",
             "1 begincodespacerange <0000> <FFFF> endcodespacerange",
             "%d beginbfchar" % len(chars)]
    for c in chars:
        lines.append("<%04x> <%04x>" % (gid_of[c], ord(c)))
    lines += ["endbfchar", "endcmap CMapName currentdict /CMap defineresource pop end end"]
    tu = pdf.make_stream('\n'.join(lines).encode())
    font = pdf.make_indirect(pikepdf.Dictionary(
        Type=pikepdf.Name('/Font'), Subtype=pikepdf.Name('/Type0'),
        BaseFont=pikepdf.Name('/' + psname), Encoding=pikepdf.Name('/Identity-H'),
        DescendantFonts=pikepdf.Array([cid]), ToUnicode=tu))
    pg.Resources.Font[res_name] = font
    return gid_of


def verify_same_outlines(pdf, pg, res, ttf_path):
    """Compare every glyph of an embedded CID subset with the system font. Returns mismatch list."""
    from fontTools.pens.recordingPen import RecordingPen
    from pdfstream import font_info
    fi = font_info(pdf, pg)[res]
    F = pg.Resources.Font[res]
    emb = TTFont(io.BytesIO(F.DescendantFonts[0].FontDescriptor.FontFile2.read_bytes()))
    sys_ = TTFont(ttf_path)
    cmap = sys_.getBestCmap(); ge = emb.getGlyphSet(); gs = sys_.getGlyphSet(); order = emb.getGlyphOrder()
    bad = []
    for cid, ch in fi['tu'].items():
        gn = cmap.get(ord(ch))
        if gn is None or cid >= len(order):
            bad.append((ch, 'missing')); continue
        a = RecordingPen(); ge[order[cid]].draw(a)
        b = RecordingPen(); gs[gn].draw(b)
        if a.value != b.value:
            bad.append((ch, 'outline'))
    return bad
