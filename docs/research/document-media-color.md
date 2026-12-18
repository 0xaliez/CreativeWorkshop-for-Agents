# Research: document, media and colour utilities

Domain `document-media-color` covers `document.*`, `media.*` and `color.*`, plus a few image-input colour and OCR utilities filed under `image.*`. The anchors are **pdfcpu** (PDF page and form operations), **ExifTool** (metadata, probing, ICC inspection) and **ColorAide** (colour maths); OCRmyPDF/Tesseract, LibreOffice, Pandoc, Typst, Docling, pypdfium2 and colour-science fill the rest, one project per utility.

Facts (licence, stars, last push, release) were read from the GitHub API, PyPI and exiftool.org on 2026-12-18.

## Utilities


### document.*

| Utility | Priority | Covered by | How |
|---|---|---|---|
| `document.pdf.merge` | P0 | pdfcpu | `pdfcpu merge out.pdf in1.pdf in2.pdf` |
| `document.pdf.split` | P0 | pdfcpu | `pdfcpu split -m span\|page in.pdf outdir [n]` |
| `document.pdf.extract-pages` | P0 | pdfcpu | `pdfcpu trim -pages 1-3,7 in.pdf out.pdf; pdfcpu collect -pages 3,1,2 for custom order` |
| `document.pdf.delete-pages` | P0 | pdfcpu | `pdfcpu pages remove -pages 2,5 in.pdf` |
| `document.pdf.rotate` | P0 | pdfcpu | `pdfcpu rotate -pages odd in.pdf 90` |
| `document.pdf.compress` | P0 | OCRmyPDF | `ocrmypdf --skip-text --optimize 3 in.pdf out.pdf (Ghostscript/pngquant/jbig2enc helpers)` |
| `document.pdf.encrypt` | P1 | pdfcpu | `pdfcpu encrypt -mode aes -key 256 -upw U -opw O in.pdf` |
| `document.pdf.decrypt` | P1 | pdfcpu | `pdfcpu decrypt -upw U in.pdf out.pdf` |
| `document.pdf.watermark` | P1 | pdfcpu | `pdfcpu watermark add \| stamp add -mode text\|image\|pdf` |
| `document.pdf.page-numbers` | P1 | pdfcpu | `pdfcpu stamp add -mode text -- 'Page %p of %P' 'pos:bc' in.pdf out.pdf` |
| `document.pdf.flatten` | P1 | qpdf | `qpdf --generate-appearances --flatten-annotations=all in.pdf out.pdf` |
| `document.pdf.fill-form` | P1 | pdfcpu | `pdfcpu form fill in.pdf data.json out.pdf (multifill for batches)` |
| `document.pdf.read-form` | P1 | pdfcpu | `pdfcpu form export in.pdf out.json / form list --json` |
| `document.pdf.redact` | P1 | PyMuPDF | `page.add_redact_annot(rect) + page.apply_redactions() via a separate process (AGPL)` |
| `document.pdf.repair` | P1 | qpdf | `qpdf in.pdf out.pdf (reconstructs xref; --warning-exit-0)` |
| `document.pdf.to-pdfa` | P1 | OCRmyPDF | `ocrmypdf --skip-text --output-type pdfa-2 in.pdf out.pdf (uses Ghostscript)` |
| `document.pdf.compare` | P2 | diff-pdf | `diff-pdf --output-diff=diff.pdf a.pdf b.pdf (GPL, CLI)` |
| `document.ocr.searchable-pdf` | P0 | OCRmyPDF | `ocrmypdf -l eng+deu in.pdf out.pdf (images: ocrmypdf --image-dpi 300 scan.jpg out.pdf)` |
| `image.analyze.text` | P0 | Tesseract | `tesseract img.png out -l eng [hocr\|alto\|tsv]` |
| `document.extract.text` | P0 | pypdfium2 | `pdf.get_page(i).get_textpage().get_text_bounded()` |
| `document.extract.markdown` | P0 | Docling | `docling in.pdf --to md\|json (DocumentConverter().convert().document.export_to_markdown())` |
| `document.extract.tables` | P1 | Docling | `docling table export (TableFormer): table.export_to_dataframe()` |
| `document.extract.images` | P1 | pdfcpu | `pdfcpu extract -mode image in.pdf outdir` |
| `document.convert.office-to-pdf` | P0 | LibreOffice (headless) | `soffice --headless --convert-to pdf in.docx` |
| `document.convert.office-format` | P1 | LibreOffice (headless) | `soffice --headless --convert-to docx\|odt\|pptx\|csv in.ext` |
| `document.convert.markup` | P0 | Pandoc | `pandoc in.md -o out.docx\|.epub\|.html; -o out.pdf --pdf-engine=typst` |
| `document.convert.html-to-pdf` | P0 | WeasyPrint | `weasyprint in.html out.pdf` |
| `document.convert.pdf-to-docx` | P1 | pdf2docx | `pdf2docx convert in.pdf out.docx (needs PyMuPDF: AGPL, separate process)` |
| `document.generate.typeset` | P0 | Typst | `typst compile doc.typ out.pdf` |
| `document.generate.from-template` | P1 | Typst | `typst compile --input data=@data.json tpl.typ out.pdf (json()/sys.inputs)` |
| `document.render.pages` | P0 | pypdfium2 | `pdf[i].render(scale=dpi/72).to_pil() / pypdfium2 render CLI` |
| `document.sign.apply` | P1 | pyHanko | `pyhanko sign addsig pemder --key k.pem --cert c.pem in.pdf out.pdf` |
| `document.sign.verify` | P1 | pyHanko | `pyhanko sign validate --pretty-print in.pdf` |

### media.*

| Utility | Priority | Covered by | How |
|---|---|---|---|
| `media.probe.info` | P0 | ExifTool | `exiftool -json -n -Composite:all -File:all file` |
| `media.probe.file-type` | P1 | ExifTool | `exiftool -FileType -MIMEType -FileTypeExtension file` |
| `media.metadata.read` | P0 | ExifTool | `exiftool -json -G1 -a file` |
| `media.metadata.write` | P1 | ExifTool | `exiftool -Title=... -XMP-dc:Creator=... file` |
| `media.metadata.strip` | P0 | ExifTool | `exiftool -all= --icc_profile:all -tagsFromFile @ -Orientation file` |
| `media.hash.checksum` | P1 | RHash | `rhash --sha256 --blake3 file / rhash -c sums.txt` |
| `media.provenance.sign` | P1 | c2patool | `c2patool in.jpg -m manifest.json -o out.jpg` |
| `media.provenance.verify` | P1 | c2patool | `c2patool in.jpg (JSON report incl. validation status); --detailed for low-level` |

### color.* (and image-input colour)

| Utility | Priority | Covered by | How |
|---|---|---|---|
| `image.analyze.palette` | P1 | Pylette | `pylette img.jpg --palette-size 6 --export-json / extract_colors()` |
| `image.color.convert-profile` | P0 | libvips | `vips icc_transform in.tif out.tif profile.icc --intent perceptual` |
| `color.profile.inspect` | P1 | ExifTool | `exiftool -json -ICC_Profile:all p.icc; exiftool -icc_profile -b img.jpg > p.icc` |
| `color.convert.values` | P0 | ColorAide | `Color('#ff6600').convert('oklch').to_string(); .fit('srgb')` |
| `color.convert.name` | P2 | color-names (color-name-list) | `nearest entry in color-name-list dataset (npm color-name-list) by ΔE2000 via coloraide` |
| `color.palette.harmony` | P1 | ColorAide | `Color(base).harmony('triad', space='okhsl')` |
| `color.palette.scale` | P1 | ColorAide | `Color.steps([c1, c2], steps=9, space='oklch')` |
| `color.accessibility.contrast` | P0 | ColorAide | `Color(fg).contrast(bg, method='wcag21')` |
| `color.accessibility.simulate-cvd` | P1 | ColorAide | `Color(c).filter('protan', amount, method='brettel\|vienot\|machado')` |
| `color.lut.convert` | P2 | Colour (colour-science) | `colour.write_LUT(colour.read_LUT('in.cube'), 'out.spi3d')` |
| `color.lut.create` | P2 | Colour (colour-science) | `LUT3D(LUT3D.linear_table(33)) → apply colour transform → write_LUT` |
| `image.adjust.apply-lut` | P1 | Colour (colour-science) | `colour.read_LUT('x.cube').apply(colour.read_image('in.exr'), interpolator=table_interpolation_tetrahedral)` |

## Projects

| Name | License | Activity | Role | Reason |
|---|---|---|---|---|
| [pdfcpu](https://github.com/pdfcpu/pdfcpu) | Apache-2.0 | 8949 stars, pushed 2026-11-02, v0.16.4 | chosen (12) | PDF anchor: one static binary for merge/split/pages/rotate/encrypt/stamp/page numbers/forms/image extraction. Risk: Less tolerant than qpdf of badly broken files; route those through document.pdf.repair first. |
| [qpdf](https://github.com/qpdf/qpdf) | Apache-2.0 | 5675 stars, pushed 2026-12-14, v12.4.3 | chosen (2) | Reference for structural PDF work; best repair, also linearises; also flattens annotations. Already a dependency of OCRmyPDF (via pikepdf). |
| [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) | MPL-2.0 | 35579 stars, pushed 2026-12-17, v17.15.1 | chosen (3) | Reference tool for searchable PDFs; its optimiser and PDF/A output also cover compress and archiving. Risk: Requires Ghostscript (AGPL-3.0) as an external program: keep it a separate process. JBIG2 needs jbig2enc installed separately. |
| [Tesseract](https://github.com/tesseract-ocr/tesseract) | Apache-2.0; weights: Apache-2.0 (tessdata_fast/best) | 77966 stars, pushed 2026-12-16, 5.5.5 | chosen (1) | Standard OCR engine; required by OCRmyPDF anyway, so image OCR adds no new dependency. Risk: Weaker than deep-learning OCR on photos of scenes and handwriting. |
| [Docling](https://github.com/docling-project/docling) | MIT; weights: Apache-2.0 (layout: docling-layout-heron); CDLA-Permissive-2.0 / Apache-2.0 (docling-models, TableFormer) | 72138 stars, pushed 2026-12-18, v2.159.1 | chosen (2) | Best permissive structured extraction across PDF/DOCX/PPTX/XLSX/HTML with table structure; permissive weights. Risk: Heavy install (PyTorch, model download); slower than plain text extraction. |
| [pypdfium2](https://github.com/pypdfium2-team/pypdfium2) | Apache-2.0 OR BSD-3-Clause | 885 stars, pushed 2026-12-18, 5.15.2 | chosen (2) | PDFium (Chrome's renderer) in self-contained wheels: fast, accurate rendering and text, permissive, unlike PyMuPDF. |
| [LibreOffice (headless)](https://github.com/LibreOffice/core) | MPL-2.0 | 4803 stars, pushed 2026-12-18, libreoffice-26.8.4.1 (tag) | chosen (2) | Only open-source option with good fidelity for Office→PDF and Office format conversion. Risk: Large install; one soffice process per conversion (use a separate profile dir for parallel runs). GitHub repo is a read-only mirror (main repo on gerrit); GitHub reports GPL-3.0, project licence is MPL-2.0. |
| [Pandoc](https://github.com/jgm/pandoc) | GPL-2.0-or-later | 47314 stars, pushed 2026-12-17, 3.15 | chosen (1) | Universal markup converter (Markdown/HTML/DOCX/ODT/EPUB/LaTeX); with Typst as its PDF engine, no LaTeX install is needed. Risk: GPL: call as a separate process only. |
| [WeasyPrint](https://github.com/Kozea/WeasyPrint) | BSD-3-Clause | 9853 stars, pushed 2026-12-17, v70.0 | chosen (1) | Best permissive HTML/CSS paged-media to PDF without shipping a browser. Risk: No JavaScript execution; JS-heavy pages need a headless browser. |
| [Typst](https://github.com/typst/typst) | Apache-2.0 | 57936 stars, pushed 2026-12-14, v0.15.1 | chosen (2) | Fast single-binary typesetter with data inputs; also Pandoc's PDF engine, so one engine for markup→PDF. Risk: Pre-1.0: syntax can change between minor versions; pin the version. |
| [pyHanko](https://github.com/MatthiasValvekens/pyHanko) | MIT | 825 stars, pushed 2026-12-16, 0.38.2 (PyPI) | chosen (2) | The permissive reference for PAdES signing and validation, incl. timestamps and LTV. Risk: Releases are published to PyPI, not GitHub releases. |
| [PyMuPDF](https://github.com/pymupdf/PyMuPDF) | AGPL-3.0 | 11345 stars, pushed 2026-12-18, 2.3 | chosen (1) | Only mature open-source library that truly removes redacted content; no permissive equivalent. Risk: AGPL-3.0 (commercial licence from Artifex): run only as a separate process, used for redaction only. |
| [pdf2docx](https://github.com/ArtifexSoftware/pdf2docx) | MIT | 3554 stars, pushed 2026-05-01, v0.5.13 | chosen (1) | Best open-source PDF→DOCX with layout and tables. Risk: Depends on PyMuPDF (AGPL-3.0): run as a separate process. Slower release cadence (last push May 2026). |
| [diff-pdf](https://github.com/vslavik/diff-pdf) | GPL-2.0 | 4377 stars, pushed 2026-12-02, v0.6.0 | chosen (1) | Established visual PDF diff CLI producing a highlighted diff PDF. Risk: GPL: separate process only. Visual diff only, no text/semantic diff. |
| [ExifTool](https://github.com/exiftool/exiftool) | Artistic-1.0-Perl OR GPL-1.0-or-later | 5442 stars, pushed 2026-12-15, 13.69 (exiftool.org/ver.txt) | chosen (6) | Metadata anchor: reads/writes metadata in hundreds of formats incl. PDF, video, audio and ICC; also probes and identifies file types. Risk: Same terms as Perl (GPL option): call as a separate process. Primary home is exiftool.org; GitHub repo is the official mirror. |
| [RHash](https://github.com/rhash/RHash) | 0BSD | 742 stars, pushed 2026-12-14, v1.4.7 | chosen (1) | One CLI for every common checksum incl. SHA-2/3, BLAKE2 and BLAKE3, plus verification of hash files. |
| [c2patool](https://github.com/contentauth/c2patool) | Apache-2.0 | 185 stars, pushed 2026-12-17, v0.29.1 | chosen (2) | Official Content Authenticity Initiative CLI over c2pa-rs: sign, read and validate Content Credentials. Risk: Signing needs a real certificate for trusted output; test certs show as untrusted. |
| [libvips](https://github.com/libvips/libvips) | LGPL-2.1 | 11900 stars, pushed 2026-12-18, v8.19.0 | chosen (1) | Already the image anchor elsewhere; icc_transform (Little CMS inside) is fast and correct for profile conversion. Risk: LGPL-2.1: dynamic linking is fine. |
| [ColorAide](https://github.com/facelessuser/coloraide) | MIT | 369 stars, pushed 2026-12-14, 8.17.2 | chosen (5) | Covers colour maths in one pure-Python library: many spaces incl. OKLCH, gamut mapping, interpolation, harmonies, WCAG contrast, CVD filters. Risk: No APCA in core; CMYK is naive (not ICC-based). |
| [Colour (colour-science)](https://github.com/colour-science/colour) | BSD-3-Clause | 2720 stars, pushed 2026-12-17, v0.4.7 (2025-12-06) | chosen (3) | Scientific colour library with LUT read/write/apply and CVD matrices for images. Risk: Last tagged release Dec 2025, but commits are active. |
| [color-names (color-name-list)](https://github.com/meodai/color-names) | MIT | 3128 stars, pushed 2026-12-17, v14.86.0 | chosen (1) | Largest curated open colour-name dataset; nearest match done with ColorAide. Risk: Dataset only: lookup logic is ours. |
| [Pylette](https://github.com/qTipTip/Pylette) | MIT | 171 stars, pushed 2026-12-10, 6.0.0 | chosen (1) | Maintained palette extractor with CLI, JSON export and colour-space options. Risk: Small project. |

## Gaps

- `color.accessibility.contrast-apca`: APCA (WCAG 3 draft) perceptual contrast scores. The reference implementation (apca-w3) is All Rights Reserved; no maintained open-source implementation with a clear licence was verified. ColorAide covers WCAG 2.x only.
- `color.palette.convert-format`: Convert palette files between ASE, ACO, GPL, CSS variables and JSON. No maintained, widely used open-source tool found for Adobe Swatch Exchange/ACO round-trips; small formats, simple to implement in-house.
- `document.compare.text`: Semantic diff of two documents (text, tracked-changes style DOCX output). diff-pdf is visual only; LibreOffice's compare is GUI/UNO-only with no supported CLI; no headless open-source DOCX redline tool found.

## Considered, not chosen

- **iscc-sdk** (Apache-2.0, 24 stars, pushed 2026-10-26): ISCC (ISO 24138) content codes across media types; perceptual fingerprints are type-specific and belong to image/audio/video, so not adopted now. Could add: `media.hash.fingerprint`.
- **Little CMS** (MIT, 769 stars, pushed 2026-12-17): Reference ICC engine, already inside libvips; transicc could add ICC-accurate value conversion (e.g. hex to FOGRA39 CMYK) later. Could add: `color.profile.transform-values`.
- **pikepdf** (MPL-2.0, 2843 stars, pushed 2026-12-18): Python API over qpdf; useful if we need in-process PDF edits instead of CLIs. Could add: `document.pdf.merge`, `document.pdf.repair`, `document.pdf.linearize`.
- **pypdf** (BSD-3-Clause, 10337 stars, pushed 2026-12-18): Pure-Python, no binaries; narrower than pdfcpu (no text stamping, page numbers or imposition). Could add: `document.pdf.fill-form`, `document.pdf.merge`.
- **Stirling-PDF** (MIT (core) + proprietary directories, 99118 stars, pushed 2026-12-18): A web app that wraps the same tools (qpdf, OCRmyPDF, LibreOffice); we wrap the tools directly. Could add: `document.pdf.redact`, `document.pdf.compare`.
- **Gotenberg** (MIT, 13812 stars, pushed 2026-12-18): Docker API around Chromium + LibreOffice; could add JS-capable HTML→PDF later. Could add: `document.convert.html-to-pdf`, `document.convert.office-to-pdf`.
- **MarkItDown** (MIT, 202562 stars, pushed 2026-12-14): Lightweight any-format→Markdown for LLMs; less layout/table fidelity than Docling. Could add: `document.extract.markdown`.
- **Marker** (Apache-2.0, 41290 stars, pushed 2026-12-17): Strong accuracy, but model weights are under a modified OpenRAIL-M with commercial limits. Could add: `document.extract.markdown`, `document.extract.tables`.
- **MinerU** (Apache-2.0 + additional commercial terms, 85388 stars, pushed 2026-12-18): High-quality PDF→Markdown, but licence adds commercial thresholds. Could add: `document.extract.markdown`, `document.extract.tables`.
- **PaddleOCR** (Apache-2.0, 94646 stars, pushed 2026-12-03): Better than Tesseract on photos/CJK; heavier stack. Candidate if scene-text OCR is needed. Could add: `image.analyze.text`.
- **docTR** (Apache-2.0, 6470 stars, pushed 2026-12-18): Deep-learning OCR; overlaps PaddleOCR. Could add: `image.analyze.text`.
- **pdfplumber** (MIT, 10986 stars, pushed 2026-11-21): Precise rule-based table/char extraction for digital PDFs; Docling covers more formats. Could add: `document.extract.tables`.
- **Apache PDFBox** (Apache-2.0, 3150 stars, pushed 2026-12-18): Mature but needs a JVM; nothing pdfcpu+qpdf lack. Could add: `document.pdf.merge`, `document.extract.text`.
- **veraPDF** (GPL-3.0 OR MPL-2.0, 358 stars, pushed 2026-12-17): Reference PDF/A validator; add if a validate utility is wanted. Could add: `document.pdf.validate-pdfa`.
- **Ghostscript** (AGPL-3.0, 326 stars, pushed 2026-12-17): Used indirectly through OCRmyPDF; not wrapped directly. Could add: `document.pdf.compress`, `document.pdf.to-pdfa`.
- **calibre (ebook-convert)** (GPL-3.0, 26777 stars, pushed 2026-12-18): Best for EPUB/MOBI/AZW3 e-book conversion; add if e-book formats beyond EPUB are needed. Could add: `document.convert.markup`.
- **Magika** (Apache-2.0, 18931 stars, pushed 2026-12-15): AI file-type detection, better than ExifTool for code/text/non-media files. Could add: `media.probe.file-type`.
- **MediaInfo** (BSD-2-Clause, 2102 stars, pushed 2026-12-17): More detailed audio/video stream info than ExifTool; FFprobe likely covers this in the video domain. Could add: `media.probe.info`.
- **file / libmagic** (BSD-2-Clause-like, 1715 stars, pushed 2026-12-14): Classic magic-number detection; ExifTool already identifies media types. Could add: `media.probe.file-type`.
- **BLAKE3 (b3sum)** (Apache-2.0 OR CC0-1.0, 6582 stars, pushed 2026-12-01): Fastest hash, but one algorithm only; RHash covers BLAKE3 plus the rest. Could add: `media.hash.checksum`.
- **c2pa-rs** (MIT OR Apache-2.0, 468 stars, pushed 2026-12-17): The SDK under c2patool; use directly if we need in-process signing. Could add: `media.provenance.sign`, `media.provenance.verify`.
- **OpenColorIO** (BSD-3-Clause, 2164 stars, pushed 2026-12-11): Studio standard (ACES configs, ociobakelut); add when config-driven colour management is needed. Could add: `color.lut.create`, `color.lut.convert`, `image.adjust.apply-lut`.
- **Okolors** (Apache-2.0, 86 stars, pushed 2026-11-18): Fast Oklab k-means palettes; Pylette is pip-installable and more active. Could add: `image.analyze.palette`.
- **apca-w3 (APCA)** (proprietary (All Rights Reserved), 222 stars, pushed 2026-05-06): Reference APCA contrast; licence is not open source. Could add: `color.accessibility.contrast`.
- **DaltonLens-Python** (MIT, 44 stars, pushed 2021-12-17): Good CVD simulation reference but no activity since 2021. Could add: `image.filter.simulate-cvd`.

## Taxonomy notes

Proposed IDs follow the existing groups (pdf, ocr, extract, convert, generate, render, sign; probe, metadata, hash, provenance; profile, convert, palette, lut, accessibility). Add a 'compare' group to document if text/semantic compare arrives (for now document.pdf.compare). Image-input colour work is filed under image: image.color.convert-profile, image.analyze.palette, image.adjust.apply-lut (later image.color.assign-profile, image.filter.simulate-cvd); image.analyze.text (OCR of one image) is also filed under image but owned by this domain with document.ocr.*. The image domain needs a 'color' group (it is listed for video but not image). media.probe.* overlaps FFprobe in video; media.* should stay type-agnostic and delegate deep stream detail to video.analyze. No type-agnostic perceptual fingerprint is offered: perceptual hashes are type-specific (image pHash, audio Chromaprint) and belong to those domains; ISCC is noted as a later option. Colour values and palettes have no file type of their own, so inputs are typed Data (a single colour) or Palette.
