# The commands of the render step

A command is a Jinja function call `{{ name(…) }}` in a document's manifest `content/<document>/_main_.md` or in one
of its chapter files (`content/` and `rendered/` are those of the folder the program runs in, `core/paths.py`; a script
points them elsewhere with `set_folders`). The render step (`python -m viva_publisher_converter.md_render --document
<document>`, in Python `md_render(MdRenderArgs(…))`) checks every call (`md_render/commands/<name>.py`) and turns it
into a marker `⟦name {JSON}⟧` in `rendered/<document>/`; the conversion (`python -m viva_publisher_converter.md_to_docx
--source rendered/<document>/_main_.md`, in Python `md_to_docx.build.build`; each command
`viva_publisher_converter/md_to_docx/commands/<name>.py`) writes it into the Word document. The validation scripts
(`validations/<name>/<name>_v.py`) run the steps one after another: import, render, convert, PDF. A call that fails
its check is a problem with its file and line; then nothing is converted.

## Writing a call

- **Manifest:** one call per line, in document order; nothing else but `{# … #}` comments.
- **Comments:** `{# … #}` (Jinja's) and the Markdown comment `[//]: # (…)` on a line of its own (also with `"…"`,
  `'…'` or nothing after the `#`); the render step removes both, a Markdown comment before Jinja reads the file (a call
  in it is not run) and as an empty line (between the lines of a paragraph it ends the paragraph). In a code block
  (```) and in `{% raw %}` … `{% endraw %}` it stays text.
- **Chapter file:** a call stands on a line of its own; `index()`, `link()` and `formula()` also inside the text,
  `image()` in the cells of a pipe table or an [HTML table](#table).
- **Escapes:** in text a backslash before ASCII punctuation is that character, never markup (as in CommonMark):
  `3\. Schritt` is no list, `\# kein Titel` no heading, `2\*3\*4` no emphasis — the Word import (`docx_to_md`)
  writes such text so. Not in code (a code span, a code block) and not in the LaTeX of `formula()`.
- **Arguments:** by name, e.g. `image('bild.png', width='8cm')`; the ones listed as *positional* also by position,
  in that order. An unknown or a missing argument is a problem. Strings in `'…'` or `"…"`. A backslash in a string
  is written doubled, as the imports write it: `note='\\* Mögliche Gewichtung'` (an escaped `*` of the Markdown text),
  `title='C:\\Daten'`. Jinja reads a single one as an escape (`'\n'` a newline) or as an invalid escape sequence
  (`'\*'`: deprecated, an error in a future Python). Not in `formula()`: its LaTeX is written as is.
- **Files:** relative to the calling file (in the manifest: the manifest folder); a leading `/` is relative to the
  manifest folder. The file arguments named below must exist.
- **Once:** `document()` and `logo()` at most once per document.
- **Enclosing:** `note()`, `frame()`, `table()` and `learning_objectives()` also as `{% call note() %}` …
  `{% endcall %}`, `list()` only so, each on a line of its own: the blocks between them are its content.
  `link_fm()` only so, its body JSON (its arguments), right after a heading.
  `content()` only so, inside a table cell. Inside, only what the command names below (e.g. `formula()` lines in a
  note, `image()` and `content()` in a table's cells); another block command in `{% call %}` is a problem.
- **uuid:** every command also takes `uuid=None`, by name only, e.g.
  `{{ page_break(uuid='0f8fad5b-d9cb-469f-a165-70867728950e') }}`: an identifier of the call, a UUID of version 4
  (another version or no UUID is a problem). Each uuid at most once per document, over all its files (upper and
  lower case are the same uuid): a second use is a problem at its place, naming the first (e.g. code copied from
  another chapter: give the copy new uuids). It goes into the marker, written in lower case; the tables below leave
  it out. A heading or a paragraph gets its identifier from [`uuid()`](#uuid). In the Word document what the call
  writes is in a content control (`w:sdt`) whose tag (`w:tag`) is the identifier: a block's paragraphs or table, an
  inline call's runs (a picture or formula alone in its paragraph: the paragraph). A display formula's control is an
  equation control (Word shows an equation in another one inline, and removes an equation control when the formula is
  edited); a block holding a display formula, e.g. a table with a formula alone in a cell, gets none.

## Symbols

A symbol is a character like any other: type or paste it into the text, a table cell or the text of a call
(`{{ color('✓') }}`) — the files are UTF-8; bold, italic and `color()` work on it. On Windows: **Win + .** (the emoji
panel, its tab **Ω**: symbols), the Character Map (`charmap`) or Word's Insert › Symbol and copy it; in an HTML table
also as a character reference (`&#x25A1;` is □). A formula is a `formula()`; these symbols are for the text.

The font Meta OT (of Word documents made with the former template `textbook_2026_V02_MetaOT.dotx`; all its weights
alike) has these — in Word and in the PDF they look like the text around them:

| Group | Symbols to copy |
|---|---|
| Boxes, shapes | □ ■ ○ ● ◊ ▸ ◂ ▴ ▾ |
| Arrows | ← → ↑ ↓ ↖ ↗ ↘ ↙ |
| Marks | • · † ‡ § ¶ № © ® ™ |
| Mathematics, units | ± × ÷ − ⋅ ≈ ≠ ≤ ≥ ∞ √ ∑ ∏ ∫ ∂ ∆ Δ Ω µ π ° ‰ |
| Fractions, small figures | ½ ¼ ¾ ⅓ ⅔ ⅛ ⅜ ⅝ ⅞ ¹ ² ³ ⁴ ₀ ₁ ₂ ₃ |
| Typography | – — … « » ‹ › „ “ ” ‚ ‘ ’ € |

Other symbols, e.g. ✓ ✗ ☐ ☑ ☒ ★ ☎, are not in Meta OT: the PDF takes them from another font (DejaVu Sans), Word from
a font of the computer that has them — they look a little different from the text. The template import writes the box
of Wingdings (Insert › Symbol, e.g. the boxes of a check list) as □ and a character of the font Symbol as its
character; another symbol it leaves out and lists in `CONVERT.md`.

## Superscript and subscript

`H<sub>2</sub>O`, `Fläche in m<sup>2</sup>`, `Raytracing <sup>1)</sup>` — text in superscript or subscript: in Word the
text's font with Word's superscript or subscript, not an equation (unlike `formula()`). Markdown and inline calls work
inside (`**m**<sup>**2**</sup>`, `<sup>{{ color('1)') }}</sup>`), also in the cells of a pipe table and of an HTML
table. The template import writes a superscript or subscript of Word so, its bold and italic inside the tag; `<sup>` as
text is escaped, `\<sup>`. An exponent or index inside a formula stays LaTeX: `{{ formula('x^{2}') }}`.

## Code blocks

A program listing, or any text that must stay exactly as written, goes between two lines of three backticks
(```` ```python ```` … ```` ``` ````). In Word it is one paragraph in the style Code: Courier New 9 pt, indented 1 cm,
its lines as written, no spell check. Inside, Markdown, escapes and glossary links do not apply; leading spaces and tabs
stay. Jinja runs in a code block too, so a block that shows calls goes in `{% raw %}` … `{% endraw %}`. The template
import reads Code paragraphs back as a code block (consecutive ones as one block, `{% raw %}` around one holding `{{`,
`{%` or `{#`). The language after the backticks is not kept (Word has no place for it), and a code block takes no uuid.

## The Word imports

Two importers write a document's files from a Word document into `content/<document>/`, every call with a `uuid=`,
and list what they could not write as it is in `CONVERT.md` and `CONVERT.json`:

- **The template import** (`viva_publisher_converter/docx_to_md`, `validations/docx_to_md/docx_to_md_v.py`): a Word
  document of the template `textbook_2026_V02.dotx`, e.g. the author guide or a document the conversion wrote. It
  reads back every command the conversion writes into the Word document, with the uuids of its content controls;
  where it reads each: `docx_to_md/convert/structure/commands.py` (`tests/docx_to_md/test_commands.py` converts each
  command and imports it again). Not read back, as the Word document holds nothing of it: the uuid of a manifest call
  and of `ref()`, `anchor()`, `link_leo()` and the management summary's title (the import draws new ones); `alt_text`
  and `border` of `image()` (`height` and `scale` come back as its `width`, `crop` as the crop Word shows — with a
  thin edge line the conversion cut off too; a turned picture comes back turned, without `rotate`); `numbered=False`
  of `table()`; the
  widths of `learning_objectives()`; `unnumbered` of `list_of_illustrations()` and `list_of_tables()`; another
  `title` of `bibliography()`; `size`, `color` and `alignment` of `qr_code()` (its `style` comes back, the code's SVG
  carries it; `'round_logo'`, the default, as no `style`). A row's `height` (HTML table) comes back
  from 1 cm; a lower row height of Word it leaves out (about one line of text, which the row has anyway).
- **The InDesign import** (`viva_publisher_converter/_migration/docx_to_md_from_indesign`,
  `validations/docx_to_md_from_indesign/docx_to_md_from_indesign_v.py`): a Word document of an InDesign book
  (InDesign → PDF → Word), e.g. Antriebstechnik. It writes what it recognises — the labels and notes of a Hinweis, a
  Selbstkontrolle, the learning objectives, tables and groups of pictures, as the commands below name it; what it
  cannot place is an open item in `CONVERT.md`.

## Overview

| Command | Where | Arguments (positional first) | What it writes |
| --- | --- | --- | --- |
| [`document`](#document) | manifest | `title`, `state='production'`, `type='subject_knowledge'`, `language`, `year=None` | the document title, its state (before `'proof'` a reference without target does not stop the build), its type, its language and its futuremem years |
| [`logo`](#logo) | manifest | `name` | the logos of the colour bands and the page headers |
| [`watermark`](#watermark) | manifest | `text`, `color='#C0C0C0'` | a text watermark on every page, e.g. «ENTWURF» |
| [`cover`](#cover) | manifest | `src='cover.md'`, `image=None` | the title page |
| [`imprint`](#imprint) | manifest | `src='impressum.md'`, `top=None` | the imprint on a page of its own |
| [`management_summary`](#management_summary) | manifest | `src='management_summary.md'` | the Management Summary, not numbered |
| [`table_of_contents`](#table_of_contents) | manifest | – | the table of contents |
| [`chapter`](#chapter) | manifest | `src`, `image=None` | a chapter |
| [`subchapter`](#subchapter) | manifest, after its `chapter()` | `src` | a part of the chapter before it, from a file of its own |
| [`list_of_illustrations`](#list_of_illustrations) | manifest | `unnumbered=True` | the Abbildungsverzeichnis |
| [`list_of_tables`](#list_of_tables) | manifest | `unnumbered=True` | the Tabellenverzeichnis |
| [`glossar`](#glossar) | manifest | `src='glossar.md'` | the Glossar |
| [`bibliography`](#bibliography) | manifest | `src='quellen.md'`, `title='Quellenverzeichnis'` | the list of the sources cited with `cite()` |
| [`keyword_index`](#keyword_index) | manifest | – | the Stichwortverzeichnis |
| [`image`](#image) | manifest, chapter | `src`, `width`, `height`, `scale`, `align`, `border`, `crop`, `wrap`, `title`, `numbered`, `anchor`, `heading`, `note`, `alt_text`, `rotate`, `overlay`, `overlay_width`, `overlay_height`, `overlay_x`, `overlay_y` | a picture; a big one's place on the file server from `big_media.json` |
| [`page_break`](#page_break) | manifest, chapter | – | a page break |
| [`index`](#index) | chapter, inline | `entry`, `sub=None` | an entry of the Stichwortverzeichnis |
| [`link`](#link) | chapter, inline | `url`, `text=None` | a hyperlink to a URL |
| [`color`](#color) | chapter, inline | `text`, `color='#E30613'` | its text in a colour, e.g. red |
| [`footnote`](#footnote) | chapter, inline | `text` | a numbered footnote: its number here, its text at the bottom of the page |
| [`anchor`](#anchor) | chapter, in a heading | `name` | the name of the heading, a target of `ref()` (figures, tables: `anchor=` of `image()`, `table()`) |
| [`ref`](#ref) | chapter, inline | `name`, `show='number'` | a reference to a heading, figure or table: its number, title or page, a link |
| [`cite`](#cite) | chapter, inline | `key`, `page=None` | a citation of a source: «[1]», «[1, S. 23]», a link to its entry of `bibliography()` |
| [`formula`](#formula) | chapter, inline or own line | `tex`, `align='left'` | a Word equation |
| [`table`](#table) | chapter | `*widths`, `type='default'`, `anchor=None`, `numbered=True`, `heading=None`, `note=None` | the column widths of the next table (`type='pictures'`: pictures side by side; `type='layout'`: text and pictures in columns) |
| [`learning_objectives`](#learning_objectives) | chapter | `*widths='2.3cm', '13.7cm'` | the next table as the learning objectives |
| [`link_leo`](#link_leo) | chapter, after the number of a learning objective, or at the end of a heading or a text paragraph | `*keys`, `year=None` | its keys in the database futuremem (link learning objective), valid for the years of `year`: a Word comment `link_leo: …` on the number, the heading or the paragraph |
| [`link_fm`](#link_fm) | chapter, `{% call %}` only, on the line right after a heading | – (its body: the JSON of an FmLink, `uuid`, `pk_lze2bpl`) | the heading's link to futuremem (FmLink): by years (`"27"`, `"[26, 27]"`, `">=26"`, `"26-28"`, `"all"`) its rows of lze2bpl; nothing in Word or the PDF |
| [`qr_code`](#qr_code) | chapter | `text=None`, `size='2.5cm'`, `color='#007DB3'`, `alignment='left'`, `style='round_logo'`, `id=None` | a QR code (without text a warning sign); by `id` its text from `qr_codes.json`, per language |
| [`grid`](#grid) | chapter | `spacing='5mm'`, `n_width=32`, `n_height=47`, `thickness='0.15mm'`, `color='#A8C9CF'`, `alignment='left'` | squared paper: a grid of squares |
| [`label`](#label) | chapter | `text`, `icon=None`, `link=None`, `offset_x=None`, `offset_y=None` | a label with an icon, e.g. «Lernziel», «Selbstkontrolle», «Hinweis» |
| [`list`](#list) | chapter, `{% call %}` only | – | the list inside, as it is (its identifier: `uuid`) |
| [`note`](#note) | chapter | – | the next paragraph or list (or with `{% call %}` the blocks inside) in the style Note, e.g. the text of a «Hinweis» |
| [`frame`](#frame) | chapter, `{% call %}` too | `color='#03A4C0'`, `background=None`, `thickness='1.5pt'` | the next paragraph or list (or with `{% call %}` the blocks inside) in a box with a coloured frame |
| [`content`](#content) | chapter, in a table cell, `{% call %}` only | `uuid` | what it encloses in a table cell, identified by its uuid (several per cell) |
| [`uuid`](#uuid) | chapter, inline | `uuid` | the identifier of a heading or paragraph (the tag of its content control) |

## Manifest

### document

`{{ document('Antriebstechnik', language='de') }}`,
`{{ document('Antriebstechnik', state='development', type='exercise', language='fr') }}` — the document title (header
field TITLE), also the title of the cover if the cover does not set one, the document's state, its type and its
language. `title` must not be empty. `type`, what kind of content the document holds, a content type of the
Literaturdatenbank: `'subject_knowledge'` (default, Fachwissen: a textbook), `'self_check'` (Selbstkontrolle),
`'activation_task'` (Aktivierungsaufgabe), `'task'` (Aufgabe), `'exercise'` (Übung), `'exam'` (Prüfung),
`'assignment_template'` (Auftragsvorlage) or `'author_assignment'` (Autorenauftrag); the converter does not use it
yet. `state`, how far the document is, in workflow order: `'outline'` (structure only: headings and notes),
`'development'` (being written), `'review'` (text complete, with readers), `'editing'` (content settled: only language,
style and citations change), `'proof'` (text frozen, the layout checked) or `'production'` (default: finished):

- `'proof'` and `'production'`: a reference without its target (table below) is a problem: the build stops, no Word
  document is made.
- `'outline'`, `'development'`, `'review'` and `'editing'`: to save time, chapters, the lists, the Glossar, the
  bibliography and the Stichwortverzeichnis can be commented out in the manifest, e.g.
  `{# {{ chapter('_5_didaktik.md') }} #}` (its [`subchapter()`](#subchapter) calls are left out with it), so that only
  the chapter being edited is built. A reference without its target is still reported, with what the Word document
  shows instead after the state, e.g. «… ref(): no anchor 'didaktik' in the document (development: built with ??)», but
  the build goes on. Every other problem still stops the build, a broken line of the sources file too.

| Reference | Its target missing | Before `'proof'` |
| --- | --- | --- |
| [`ref()`](#ref) | its `anchor()` or `anchor=` (e.g. in a chapter commented out) | `??` in its place (`built with ??`) |
| [`cite()`](#cite) | [`bibliography()`](#bibliography) in the manifest, or the key's entry in its sources file | `[?]` in its place (`built with [?]`) |
| [`index()`](#index) | [`keyword_index()`](#keyword_index) in the manifest | no Stichwortverzeichnis (`built without Stichwortverzeichnis`) |
| the terms of the Glossar | [`glossar()`](#glossar), commented out in the manifest | no Glossar, the terms not linked (`built without Glossar`) |
| [`qr_code(id=…)`](#qr_code) | its text in `qr_codes.json` next to the manifest (the file, the id, or a text for the document's language) | the warning sign «QR-CODE FAILURE» (`built with the QR-CODE FAILURE sign`) |
| [`image()`](#image) of a big picture | its place in `big_media.json` next to the manifest | the picture as always (`built as usual`) |

`language` (required, by name only): the language the document is written in, viva_common's `Language`: `'de'`,
`'fr'`, `'it'` or `'en'`. A `document()` without it, or with another value, is a problem. The conversion writes it
into the Word document's core property language (`dc:language`).

`year` (default `None`: every year): the futuremem years the document is valid for, as [`link_leo(year=)`](#link_leo)
writes them — `27`, `[26, 27]`, `'>=26'`, `'26-28'`; the converter does not use it yet.

At most once. The Word imports write `state='production'` and a language: the template import the Word document's
core property language (its language part, `'de-CH'` → `'de'`; `'de'` if it has none or another one), the InDesign
import `'de'`. It replaces the former `title(text)`: a call of `title()` is a problem.

### logo

`{{ logo('nextecmedia') }}` — the logo of the document, from `reference/template/logos/misc/`:

- `<name>_logo_chapter.svg` (required): the logo of the colour bands (cover, chapter openers);
- `<name>_logo_header.svg` (optional): replaces the logo of the page headers.

`name` is a file prefix: letters, digits, `-` or `_`. Without `logo()` the template's logos stay
(`reference/template/logos/chapter.svg` and `header.svg`). It applies to the
whole document wherever it stands (it runs before the other entries). At most once. A build can set both logos as
settings, any SVG file (`md_to_docx.build.build(chapter_logo=…, header_logo=…)`; the validation scripts' `CHAPTER_LOGO`
and `HEADER_LOGO`); they override `logo()`.

### watermark

`{{ watermark('ENTWURF') }}`, `{{ watermark('VERTRAULICH', color='#E30613') }}` — Word's text watermark on every page of
the document, the cover too: `text` diagonally across the text area (rotated by 315°, as wide as the text column, in
Arial: the PDF step's Roboto would leave holes in the letters), behind the text, filled in `color` (`#RRGGBB`, default
light grey `#C0C0C0`) at 50 % opacity. A picture on the page (the cover's or a chapter opener's picture) covers it. The
converter writes it into every page header (the cover, which shows no header, gets one that holds only the watermark);
Word shows it as its watermark (Design › Watermark changes or removes it), the PDF too. `text` is one line and must not
be empty. It applies to the whole document wherever it stands. At most once. The template import writes Word's text
watermark back as `watermark()` (a picture watermark or a second text is a note in `CONVERT.md`).

### cover

`{{ cover() }}`, `{{ cover('titelseite.md', image='titelbild.png') }}` — the title page, like page 1 of the
Autorenhandbuch. `src` (rendered too) holds:

```
# techLEARN 2.0                     colour band, 30 pt bold (also the document title, if not set)
## Vorstellung Vision xemax ag      colour band, 13 pt bold
### Version 2026                    colour band, 10 pt bold

#### Impressum                      subheading in the lower part of the page
Titel: techLEARN 2.0                rows directly below it: "Titel<Tab>techLEARN 2.0"
Version: 2026, Stand 29. September 2026

Dieses Dokument wurde …             Base Text
```

The band's lines are bold, in the font of the template's Heading 1 (`textbook_2026_V02.dotx`: Arial).

The colour band starts at the top edge with the logo at the top right; page 1 has no header or footer, the next entry
starts on page 2. `image`: a picture filling page 1 below the band, full width down to the bottom edge; then `src`
holds only the band lines (checked) and the imprint goes onto a page of its own with `imprint()`. Both files must
exist.

### imprint

`{{ imprint() }}`, `{{ imprint(top='120mm') }}` — the imprint on a page of its own, e.g. page 2 after
`cover(image=…)`. `src` (default `impressum.md`, rendered too) is written like the imprint part of `cover.md`
(`#### Impressum`, `Titel: …` rows, base text), in the lower part of the page, without page title and chapter marks;
the header shows the book title and «Impressum». `top` (mm, cm or pt, e.g. `'120mm'`, `'12cm'`): the distance from the
top edge of the page to the block's first line, from `'35.2mm'` (the top margin) to `'273.3mm'` (the bottom margin); a
block too long for the rest of the page continues on the next one. The next entry starts on a new page.

### management_summary

`{{ management_summary() }}` — the Management Summary on a new page, usually after the cover, before the table of
contents. `src` (default `management_summary.md`, rendered too) is Markdown like a chapter, but nothing is numbered:
the first `#` heading is the page title (default «Management Summary»), all other headings are subheadings. The
chapter counter does not advance.

### table_of_contents

`{{ table_of_contents() }}` — «Inhaltsverzeichnis» on a new page with a table of contents field (levels 1–3). The page
numbers start at 1 on the first page after it; the pages before have none.

### chapter

`{{ chapter('kapitel_1.md') }}`, `{{ chapter('kapitel_1.md', image='opener.png') }}` — a chapter from a Markdown file
(rendered too, so its calls are checked as well). `image`: a picture filling the chapter opener's page below the colour
band, full width down to the bottom edge; the chapter text then starts on the next page. Both files must exist.

### subchapter

```
{{ chapter('_3_0_tabellen.md', image='images/3_tabellen/chapter_image.png') }}
{{ subchapter('_3_1_pipe_tabellen.md') }}
{{ subchapter('_3_2_html_tabellen.md') }}
```

A large chapter split into several Markdown files: each `subchapter()` stands in the manifest right after its
`chapter()` or another `subchapter()` of it (comments between them are fine). Its file `src` is rendered and checked
like a chapter, then the render step appends its text to its chapter, in the order of the manifest: the converter
writes one chapter, its `##` and `###` headings numbered on (1.3, 1.4 …), the overview of its colour band with them.

- `src` is in the folder of its chapter's file (its pictures and files are relative to it), and is part of the
  document once (not also a `chapter()` or another `subchapter()`).
- No `#` heading: it would start a new chapter. The headings of a subchapter start at `##`.
- A subchapter can be commented out on its own, `{# {{ subchapter('_3_2_html_tabellen.md') }} #}`. A chapter
  commented out takes its subchapters along: they are left out, not appended to the chapter before it.
- A `subchapter()` that follows no `chapter()` (the first call, or after e.g. `table_of_contents()`) is a problem.
- The Word import writes a chapter as one file: the subchapters come back as part of their chapter's file.

### list_of_illustrations

`{{ list_of_illustrations() }}` — the Abbildungsverzeichnis on a new page: the caption of each picture with a
`title`, in the order of the document — numbered «Abbildung 1.2: Titel», with `numbered=False` its title alone — and
its page at the right margin, the whole entry a link to the caption (clickable in Word and in the PDF), in the look of
the table of contents. `unnumbered=False`: only the numbered captions. A picture without `title` has no caption and is
not listed. The list is there if the manifest calls it: without the call (or with the line deleted or commented out,
`{# … #}`) there is none. The converter writes the entries when the whole document is written (so the list may stand
before the chapters); the page numbers are page references that Word and the PDF set. An entry keeps the look of its
title (bold, italic, a formula) but neither its links nor its footnotes or `index()` entries.

### list_of_tables

`{{ list_of_tables() }}` — the Tabellenverzeichnis on a new page, as [`list_of_illustrations()`](#list_of_illustrations)
from the table captions (the `Tabelle: Titel` line before a table): numbered «Tabelle 1.2: Titel», with
`table(numbered=False)` its title alone; `unnumbered=False`: only the numbered ones.

### glossar

`{{ glossar() }}` — the Glossar on a new page, from `src` (default `glossar.md`, rendered too) with one
`Begriff: Definition` per line; headings and `<!-- comments -->` in the file are ignored. The entries are sorted
alphabetically (umlauts like their base letter), the term in bold. In the chapters' body text, the first occurrence of
a term per chapter becomes a link to its entry (as a whole word, also with a German ending: Lernziel → Lernziele).
A `glossar()` commented out in the manifest is a problem, as its terms are not linked (in a document before `'proof'`
only reported, see [`document()`](#document)).

### bibliography

`{{ bibliography('quellen.md') }}` — the list of the sources cited with [`cite()`](#cite) on a new page, titled
`title` (default «Quellenverzeichnis»), from `src` (default `quellen.md`, rendered too) with one `key: entry` per line:

```
erdmann2023: Erdmann D.; Brönnimann S.: *Humboldts Wetterwerkstatt.* Bern: Haupt, 2023.
meier1999: Meier P.: *Die Einsamkeit des Staatsgefangenen Micheli du Crest.* Zürich: Pendo, 1999.
```

The key: a letter, then letters, digits, `-` or `_` (at most 40); the entry is Markdown (italic, links). Headings and
`<!-- comments -->` in the file are ignored. Only the cited entries are listed, numbered in the order of their first
citation in the document: «[1]» and the entry, with a hanging indent. The converter writes the list when the whole
document is written, so `bibliography()` may also stand before the chapters. Once per document; a line without
`key: entry` or a key twice is a problem.

### keyword_index

`{{ keyword_index() }}` — the Stichwortverzeichnis (two columns) on a new page, from the `index()` entries of the
chapters. A document with `index()` entries needs it: without it each `index()` is a problem (in a document
before `'proof'` only reported, see [`document()`](#document)).

## Manifest and chapter

### image

`{{ image('bild.png', width='8cm', border=True, title='Aufbau') }}` — a picture: PNG, JPG, … or SVG (embedded as
vector graphics with a PNG fallback). In a chapter it stands on a line of its own and its file is relative to the
chapter, like `![…](…)`; in the manifest relative to the manifest folder. The file must exist (a planned picture is
the placeholder `((bild.png))`).

| Option | Example | Meaning |
| --- | --- | --- |
| `width` | `'8cm'` | cm, mm, pt or % of the text column; alone, the height follows from the aspect ratio |
| `height` | `'5cm'` | cm, mm or pt; with `width` too, the picture fits into the box (never distorted) |
| `scale` | `'90%'` | of the native size (pixels / dpi); not with `width` or `height` |
| `align` | `'right'` | `'left'`, `'center'` (default; `'left'` with `wrap`) or `'right'` (the Word import keeps the alignment of the picture's paragraph) |
| `border` | `True` | a grey ½ pt line |
| `crop` | `'0 5%'` | top right bottom left in % of the picture, 1 to 4 values like CSS; Word crops, the file stays |
| `wrap` | `True` | floating: picture and caption in a frame on the `align` side, the text flows around; not with `'center'` |
| `title` | `'Aufbau'` | the numbered caption below the picture (listed by `list_of_illustrations()`) |
| `numbered` | `False` | the caption only its `title`, without «Abbildung n:», in the same style and place (on the page of its picture, with `wrap` in its frame); listed by `list_of_illustrations()` with its title alone (not with `unnumbered=False`); only with `title` |
| `anchor` | `'aufbau'` | its name, a target of [`ref()`](#ref): «Abbildung 1.2», its title, its page; only with `title` |
| `heading` | `'Motor M1'` | a title above the picture in the style Element Title, on the page of its picture (Markdown); unnumbered, not listed, no target of `ref()`; with `wrap` in its frame; not in a table cell |
| `note` | `'Quelle: Hersteller'` | a note below the picture and its caption in the style Element Note, on the page of its picture (Markdown); unnumbered, not listed; with `wrap` in its frame; not in a table cell |
| `rotate` | `-90` | the picture turned by 90, 180 or 270 degrees clockwise (negative: counter-clockwise; anything else is a problem) before the other options: `width`, `height`, `scale`, `crop` and `align` apply to the turned picture (`width='9.9cm', rotate=-90`: a landscape chart 9.9 cm wide and as tall as it is long); the converter turns the picture itself, not the Word shape, the file stays |
| `alt_text` | `'Schaltplan des Motors'` | the picture's alternative text in Word (Alt Text: screen readers, the PDF); `None` (the default; both imports write it so, to be filled in): none; a Markdown picture `![…](…)` takes its `[…]` |
| `overlay` | `'images/1_k/03.svg'` | a picture over the picture, e.g. a transparent SVG of arrows, circles or text (see below); relative to the chapter like the picture's file (a leading `/`: the manifest folder), it must exist; not with `wrap`; in a table cell only for a picture alone on its line of the cell |
| `overlay_width`, `overlay_height` | `'14.10cm'` | the overlay's size, cm, mm or pt (default: the picture's drawn size); needs `overlay` |
| `overlay_x`, `overlay_y` | `'-0.50cm'` | the overlay's top-left corner from the picture's, cm, mm or pt, negative: further left or higher (default 0); needs `overlay` |

`overlay`: a picture over the picture, e.g. a transparent SVG of arrows pointing at a detail of a screenshot,
circles, lines or text — for a picture what a table's overlay is for a table (see [`table`](#table)):

```markdown
{{ image('images/1_k/02.png', width='14.1cm', overlay='images/1_k/03.svg', overlay_width='14.10cm', overlay_height='6.20cm', overlay_y='-1.00cm') }}
```

- **Place and size.** «The picture» is the picture as drawn: after `rotate`, `crop` and `width`, `height` or `scale`.
  The overlay's top-left corner is the picture's, moved by `overlay_x` and `overlay_y` (negative: left of it, above
  it); it is stretched to `overlay_width` × `overlay_height` (default: the picture's size). An SVG of your own is
  stretched without keeping its proportions — draw it that size; the template import's SVG is fitted instead: its
  lines and boxes move with the size, its circles stay round, its arrowheads and text keep their size.
- **Room.** Where the overlay sticks out above or below the picture, the picture gets that room, so it covers no text:
  above an empty paragraph exactly that high before the picture, below space between the picture and its caption.
  Left and right it may reach into the margin.
- **Its sizes in the call.** After the export the build writes `overlay_width` and `overlay_height` into the call, each
  it lacks (the picture's size; prints `overlay size written: …`): every call with an overlay shows both. Change them
  by hand to stretch it; `overlay_x` and `overlay_y` are never written.
- **In Word** the overlay is a normal picture in front of the text, anchored in the picture's paragraph; its name in
  the Selection Pane holds the place of its call, e.g. `viva image overlay @ _1_k.md:24`.
- **In a table cell** the picture must stand alone on its line of the cell (alone between the pipes, alone in its
  `<td>`, or after a `<br>`; an author comment `<!-- … -->` right before or after it is a paragraph of its own, as
  the Word import writes it; beside text it is a problem). The overlay is placed from the picture in the cell the same
  way, without room: it may reach over the cell's edge, e.g. arrows from the text in the next cell (whose `indent`
  keeps it clear of them):

  ```markdown
  {% call table('10cm', '6cm', type='layout') %}
  <table>
    <tr>
      <td>{{ image('images/2_k/07.png', width='9.5cm', overlay='images/2_k/08.svg', overlay_width='10.70cm', overlay_height='7.55cm') }}</td>
      <td indent="1.25cm">Wird die Funktion «Abstand» anstelle von «Zusammenfallend» verwendet, …</td>
    </tr>
  </table>
  {% endcall %}
  ```

- **The template import** writes the overlay for the shapes Word draws over a picture: straight lines and connectors
  with their arrowheads, circles and ellipses, rectangles, text boxes with their frame and text. It takes the shapes
  placed from the column and the paragraph in the picture's paragraph, in an empty paragraph right before or after it,
  and (only those over the picture) in a text paragraph next to it: one transparent SVG in the chapter's picture
  folder, as large as the picture and its shapes together, scaled to the width the call gives the picture; the call
  gets both sizes and, where the overlay sticks out, `overlay_x`/`overlay_y`. So also for a picture alone in its
  paragraph of a table cell and the shapes of that paragraph over it — a picture Word places by offsets in the cell is
  written inline, its overlay keeps the shapes on it —; the cells' other shapes are the table's overlay. Grouped
  shapes count like single ones: markings grouped on their own, and a picture grouped with its markings (the group
  placed by offsets or in the line: the picture is written inline, the markings are its overlay). A text box joins
  the overlay if it lies over the picture or within 0.5 cm of one of its other markings — a label at the end of an
  arrow beside the picture —; a text box beside the picture touching nothing (a side note) stays text after its
  paragraph. A shape it cannot draw (placed from the page, another kind such as a block arrow or a freeform, a text
  box with a picture) is reported, not drawn. Arrows and text that are part of the picture's file stay as they are.
  The converter's own overlay comes back with its sizes and offsets.

The picture is never wider than the text column. In a cell of a pipe table or an HTML table the call puts the picture
into its cell (with text around it if wanted): `width`, `height`, `scale`, `crop`, `border` and `align` work there,
`wrap` and `title` are problems (so `numbered=False` too) — but in a `table(type='layout')`, where `title` and
`numbered` give the caption below the picture —, `heading` and `note` in any table (they belong to the table:
`table(heading=…, note=…)`), and `overlay` only for a picture alone on its line of the cell; the picture is at most as
wide as its column.

**Big pictures.** A picture larger than `medium_in_db_max_size` of viva_common's `config_common` (5 MiB by default) does
not fit into the database (`publisher.cnt_files.content`): the API keeps it on a file server. Where it lies there
stands in `big_media.json` next to the manifest (`_main_.md`), not in the call; the picture itself stays with the
others, and the Word document and the PDF are built from it as always. The file is a JSON object, each key the
picture's path from the manifest folder (whatever path the call writes: `images/…`, `../images/…` from a chapter in a
subfolder, `/images/…`), each value its `file_server_type` (viva_common's `FileServerType`:
`'viva_pub_file_server'`) and its `file_server_path` (relative to the file server's root: not blank, no leading
`/` or `\`, no drive letter, no `..` segment):

```json
{"images/2_bilder/grosses_bild.png": {"file_server_type": "viva_pub_file_server",
                                      "file_server_path": "media/demo_starter/grosses_bild.png"}}
```

The API writes the file from the database when it builds a document; written by hand, it serves the same. A big
picture without its entry is a reference without target: a problem, in a document before `'proof'` built as usual (see
[`document()`](#document)); a smaller picture may have an entry too. A file that is no such object, or a wrong entry in
it, is a problem; an entry no `image()` names is reported (`… no image() names this picture (ignored)`) in every
state and never stops the build. Only `image()` is checked: not the pictures of `cover()`, `chapter()` or `logo()`,
not an `overlay`. The Word import keeps a `big_media.json` in the folder it overwrites (but it renames the pictures,
`01.png` …: entries under the old names no longer match). In the JSON (db_json) the place is the image's fields
`file_server_type` and `file_server_path`, no arguments of the call; json_to_md writes them back into
`big_media.json`.

**Text spacing offsets.** The final editing in the browser adjusts the spacing of a text per language: points added to
its line spacing and after each of its characters (`line_spacing_offset_<language>`,
`character_spacing_offset_<language>` of each text in the JSON). They have no place in the Markdown: they stand in
`text_rendering.json` next to the manifest (`_main_.md`), a JSON object, each key the uuid of a text, each value its
offsets in points for the language of the Markdown; a field left out is 0:

```json
{"7999c8af-1316-4bfb-aa6f-85ad1d91777c": {"line": 0.5, "character": -0.2}}
```

json_to_md writes the file for the language it writes (`--language`; each text's master without one), only with the
texts whose offsets are not 0, and never the master's offsets for a text that only falls back to it. md_2_json reads it
and gives each text it names those offsets in the Markdown's language, both at once: **0 resets one**, and a text
without an entry keeps the offsets it already has on upload (the merge into the stored document, not md_2_json). A
uuid no text has is no error: it is listed (`text_rendering_unknown`). A glossary entry has no uuid in the Markdown: the
key of its texts comes from its term as written in this language, so a translated glossary has keys of its own (two
entries with the same term keep the keys of the master language, which the Word export does not find). A file that is no such object, or a wrong entry
in it (no uuid, a string or `NaN`, an unknown key), is a problem. The Word import keeps a `text_rendering.json` in the
folder it overwrites; it does not read offsets back from the Word document.

The Word export prints the offsets on the paragraphs it writes for each text (the render step copies the file into the
rendered folder; a wrong entry is noted when the document is built and left out, the others apply):

- **Character spacing:** on every run of the text's paragraphs (those of its links, references, citations and fields
  too), as Word's *Expanded by* (an offset above 0) or *Condensed by* (below 0) under Font → Advanced → Spacing.
- **Line spacing:** added to the paragraph's line spacing (its style's, unless it has its own): «at least 15 pt» + 0.5
  gives «at least 15.5 pt», «exactly» likewise. «Single» and «multiple» have no length to add to: they become
  «exactly» the natural line height (for Arial 1.15 × the font size, × the factor of «multiple») plus the offset, e.g.
  Heading 1 (17 pt, single) + 1 gives «exactly 20.55 pt». A picture's paragraph (one without text, in the style Image
  or holding a picture) stays «single»: an exact line would cut its picture. The line spacing never goes below 0.7 pt,
  Word's least. The lines of a cover's colour band count with their own sizes (30, 13 and 10 pt, single), and the
  picture of `cover(image=…)` follows the band's new height.
- Both are rounded to 1/20 pt, Word's unit.

The paragraphs of a text: a heading's; a paragraph's; the items of a list (the body of `list()`); the paragraphs of
`note()` and `frame()`, as a line before its paragraph or list or around its blocks (their body); a callout's title and,
after its label and title, the rest of it (its body); the heading, caption (`title`) and note of `image()`; the
heading and note of `table()`; every paragraph in a table's cells (the body of `table()` and of
`learning_objectives()`); in a layout table's cell the caption (`title`) of an `image()`, a text of its own; the text of
`label()`; a footnote's text; the title of `management_summary()` (its first `#` heading); the headings and paragraphs of
`cover()` and `imprint()`; a row `Key: value` there (its value's offsets, for the key too); an entry of `glossar()` (its
definition's offsets, for the term too); an entry of `bibliography()` with its number. A Markdown list inside a callout, `note()` or `frame()` is part of that text; `{% call list() %}` inside a
Hinweis, Lösung or Kommentar callout is a text of its own. A paragraph takes the offsets of the innermost text that holds
it (a list's items those of the list, not the callout's), whether or not that text has an entry. **Not printed yet** (their
offsets are kept in the Markdown and the JSON all the same):

- the term of a `glossar()` entry and the key of a row of `cover()` or `imprint()`, whose paragraph follows the
  definition or the value;
- a table's caption «Tabelle: …»;
- `image()` in the manifest;
- the text of `watermark()` and the entries of `index()`;
- the document's title (`document()`: the header shows it as a field) and a picture's `alt_text`, which nothing prints;
- the title of a `> [!LERNZIEL]` callout, the body of a `> [!SELBSTKONTROLLE]` callout and the title of a callout of
  an unknown kind (written as a Hinweis).

The browser's comparison of its lines with the PDF leaves out the texts of `cover()`, `imprint()`, `glossar()` and
`bibliography()` and the caption of an `image()` in a table cell, though the PDF prints their offsets.

**Picture height offsets.** A picture or QR code some points lower takes a line back to its page (higher: moves one to
the next), without a change to the text. Like the text spacing offsets they are set per language and have no place in
the call: they stand in `image_rendering.json` next to the manifest (`_main_.md`), a JSON object, each key the `uuid=`
of an `image()` or [`qr_code()`](#qr_code) as written in the call (nothing is calculated), each value its offset for
the language of the Markdown:

```json
{
  "d72fb91a-5bef-4bc1-86af-d912a91acddc": {"height": -12},
  "a5c54a78-e61b-4673-aab9-8c27c0a53449": {"height": "-4mm"}
}
```

A number is points; a length in quotes has its unit, `mm`, `cm` or `pt` (`"-4mm"`, `"-0,4 cm"`, `"-12pt"`; no `%`), as the
`overlay_x` of `image()`. The JSON stores points, to 1/100: json_to_md writes `"-4mm"` back as `-11.34`.

- **`height`** is added to the drawn height (after `width`, `height`, `scale`, `crop` and `rotate`, or the `size` of the
  QR code); the width follows in proportion, so the picture is never distorted. It never gets wider than the text column
  (in a table cell: its column): a larger offset is reduced, and one that leaves no height is left out, each with a
  message when the document is built.
- An `overlay` follows its picture: its size and its place times the same factor. Without `overlay_width` and
  `overlay_height` in the call the build does not write them into it while the picture has an offset.
- It applies to `image()` in a chapter, a table cell and the manifest, also with `wrap`, and to `qr_code()`; not to
  `grid()`, a Markdown picture `![…](…)` (no uuid), or the pictures of `cover()` and `chapter()`, which fill their page.
- In the JSON it is `height_offset_<language>` of the command, only where it is not 0. json_to_md writes the file for the
  language it writes; on upload **0 resets an offset**, a picture without an entry keeps the one it has, and the other
  languages keep theirs. A uuid that no `image()` or `qr_code()` has is no error: it is listed
  (`image_rendering_unknown`). A file that is no such object, or a wrong entry in it, is a problem.
- The Word import keeps an `image_rendering.json` in the folder it overwrites, and writes the `width` of a picture
  **without** its offset (the Word document notes it in the picture's name, «viva height offset -12.0000 pt»), so the
  next build does not apply it twice.

### page_break

`{{ page_break() }}` — the next entry starts on a new page; in a chapter on a line of its own, e.g. to keep a section
with its figure on one page. Use it sparingly: the styles do the layout.

## Chapter

### index

`Der {{ index('Motor') }}Motor dreht.`, `{{ index('Motor', 'Stellmotor') }}` — an entry (`entry`) or a subentry
(`sub`) of the Stichwortverzeichnis at this place in the text. Inline only, not on a line of its own; neither may be
empty or contain `"` or `:`. Its manifest needs [`keyword_index()`](#keyword_index).

### link

`Siehe {{ link('https://www.swissmem.ch', 'Swissmem') }}.`, `{{ link('mailto:info@example.org') }}` — a hyperlink to
`url` at this place in the text: `text` (without it the URL) in the style Hyperlink, clickable in Word and in the PDF.
Inside a paragraph, a list item, a table cell or a note; a line of only a link is a paragraph. `url` is
`https://…`, `http://…` or `mailto:…` without spaces (as `label(link=…)`); `text` must not be empty. The Markdown
link `[Swissmem](https://www.swissmem.ch)` writes the same.

### color

`Spannung: {{ color('Lebensgefahr!') }}`, `{{ color('**Achtung**', '#00B050') }}` — `text` in a colour at this place
in the text: in a paragraph, a list item, a table cell (pipe or HTML, also in its list items), a `note()` or a
`frame()`; a line of only `color()` is a paragraph. `color` is `#RRGGBB` (default `#E30613`, signal red); `text` must
not be empty. It combines with bold and italic both ways: `text` is Markdown like the text around it
(`{{ color('**fett** und *kursiv*') }}`: all red, «fett» bold, «kursiv» italic), and a `color()` inside `**…**` or
`*…*` is bold or italic too (`**Warnung: {{ color('Starkstrom') }}**`). A text with `'` goes into `"…"`.

### footnote

`Die Norm IEC 60034-7{{ footnote('IEC 60034-7:2023, Drehende elektrische Maschinen – Bauformen.') }} beschreibt …` — a
numbered footnote at this place in the text: its number (superscript, the style «footnote reference») right after the
word before it, its text at the bottom of the page after its number, in the style «footnote text» (8 pt). The numbers
count anew in each chapter (1, 2, 3 …); the converter sets them in the order of the calls (LibreOffice restarts no
footnote numbers per chapter of a Word document), so a new build numbers them anew, but a footnote added later in
Word itself does not renumber them. In a
paragraph, a list item, a table cell, a `note()` or a `frame()`. `text` is Markdown (bold, italic, links like
`[Swissmem](https://www.swissmem.ch)`) and must not be empty; a text with `'` goes into `"…"`.

### anchor

`## Temperaturskalen {{ anchor('temperaturskalen') }}` — the name of the heading it stands in (any level), a target
of [`ref()`](#ref); at the end of the heading like `uuid()`, which may follow it. A figure is named with `anchor=` of
`image()` (with a `title`), a table with `anchor=` of `table()` (with its `Tabelle: …` line). `name`: a letter, then
letters, digits, `-` or `_` (at most 40), once in the document (over all its files). Elsewhere than in a heading, the
same name twice, a figure without `title` or a table without its `Tabelle: …` line is a problem.

### ref

`Siehe Abschnitt {{ ref('temperaturskalen') }}`, `{{ ref('aufbau') }} auf Seite {{ ref('aufbau', 'page') }}` — a
reference to the target `name` at this place in the text, a link to it (clickable in Word and in the PDF). `show`:
`'number'` (default) its number — a heading «1», «1.2», «1.2.3», a figure «Abbildung 1.2», a table «Tabelle 1.2»; a
heading of `####` or a picture with `numbered=False` has none: its title —, `'title'` its title, `'page'` its page (a
page reference, set when the pages are). The converter fills the number and the title when the whole document is
written, so the target may also come later. A name no target has is a problem (the render step checks it after all
files); in a document before `'proof'` ([`document(state=…)`](#document)) it is only reported and the
converter writes `??`.

### cite

`Humboldt mass die Temperatur täglich {{ cite('erdmann2023', '23') }}.` — a citation of the entry `key` of the
sources file of [`bibliography()`](#bibliography) at this place in the text: «[1]», with `page` «[1, S. 23]» (`page`:
the page or pages as text, e.g. `'23'` or `'23–25'`), a link to its entry (clickable in Word and in the PDF). The
numbers count in the order of the first citation of each entry; the converter sets them when the whole document is
written. Two sources: two calls, `{{ cite('erdmann2023', '23') }} {{ cite('meier1999') }}`. A key without entry in the
sources file, or a `cite()` without `bibliography()` in the manifest, is a problem (the render step checks it after
all files); in a document before `'proof'` ([`document(state=…)`](#document)) it is only reported and the
converter writes `[?]`.

### formula

`Die Spannung {{ formula('U') }} steigt.` — a LaTeX formula as a Word equation: inside the text an inline equation, on
a line of its own a display equation (style Formula; inside `> [!AUFGABE]`, a Hinweis or a Lösung box, `note()` and
`frame()` in their style), aligned by `align`: `'left'` at the indent of its style, `'center'` or `'right'`,
`{{ formula('P = F \cdot v', align='center') }}` (the Word import keeps the alignment of a Word math paragraph;
an inline equation has none).
The LaTeX is written as is, `{{ formula('\frac{U}{R}') }}`; a formula with `'` goes into `"…"`. The render step
converts it once to check it: a LaTeX error is a problem.

### table

`{{ table('2.3cm', '3.2cm', '*') }}` — the column widths of the next table, on a line of its own directly
before a pipe table, an HTML table or the table's `Tabelle: …` line. Which kind of table follows is seen by its first
line: `|` a pipe table, `<table` an HTML table. The separator row `| --- |` of the pipe table may be left out: then it
has no header row (every row a normal one, as in an HTML table without `<thead>`), with it its first row is the header
row. One width per column: cm, mm or pt (decimal comma allowed), % of the 16 cm text column, or `*` (the `*` columns
share the rest equally); without widths, `table()`, the columns share the text column equally (as without `table()`;
the InDesign import writes `{% call table() %}` so around every table without column widths of its own, the template
import gives each table the widths of its grid). Problems: an
invalid width, fixed widths over 16 cm, no table after it, a wrong number of widths. All widths fixed and narrower
than 16 cm: a narrower table. `overlay='…svg'`: a picture over the whole table (see below). `anchor='werte'`: the
table's name, a target of [`ref()`](#ref)
(«Tabelle 1.2», its title, its page); it needs the `Tabelle: …` line. `numbered=False`: the caption without
«Tabelle n:», only its title (in the same style and place; listed by [`list_of_tables()`](#list_of_tables) without
number, `ref()` gives its title); it needs the `Tabelle: …` line. In the Word document the caption stands below
the table, in the style Figure Caption like the caption of a picture, the table's last row kept with it.
`heading='Zum Thema Funktionsumfang:'`: a title above the table in the style Element Title, `note='* Mögliche
Gewichtung'`: a note below the table and its caption in the style Element Note — both Markdown, unnumbered, not listed
(no target of `ref()`), on the page of the table (the title kept with its first row, the last row with the caption
and the note); every table type. The template import reads a Figure Caption right below a table as its `Tabelle: …`
line (an Element Title right above it too if it is numbered «Tabelle n: …», as older documents have it — their style
Figure Title is today's Element Title), an unnumbered Element Title right above it as `heading=` and an Element Note
right below it (and its caption) as `note=`; pictures likewise (`image(heading=…, note=…)`).

The same around its table (both imports write it so): `{% call table(…) %}` and `{% endcall %}` on lines of
their own, between them the `Tabelle: …` line (if any) and the table, nothing else:

```markdown
{% call table('5.4cm', '7.1cm', '3.5cm') %}
Tabelle: Motorarten
| Motor | Bild | Einsatz |
| --- | --- | --- |
| Asynchronmotor | {{ image('images/0010.png', width='3cm') }} | Förderband |
{% endcall %}
```

An HTML table runs from a line starting with `<table` to the line with `</table>` (empty lines inside are allowed) and
is a table like a pipe table, with or without `table()`, `learning_objectives()` or a
`Tabelle: …` line before it. Its tags: `<thead>`, `<tbody>`, `<tfoot>`, `<tr>`, `<th>`, `<td>`, in the cells
`<strong>` or `<b>`, `<em>` or `<i>`, `<sup>` and `<sub>` ([superscript and subscript](#superscript-and-subscript)),
`<a href="…">`, `<br>` and `<p>` (a line break); white space as in HTML, entities
like `&amp;`, calls like `image()` and Markdown in the cells as in a pipe table:

```markdown
{{ table('13.4cm', '2.6cm') }}
<table>
  <tbody>
    <tr>
      <td><strong>Arbeitsplatz aufräumen</strong><br>→ Abfall korrekt entsorgen.</td>
      <td>{{ image('images/0030.jpg', width='2.4cm') }}</td>
    </tr>
  </tbody>
</table>
```

Its header rows — bold and repeated on every page — are the rows of `<thead>`; without `<thead>` the table has no
header row, its first row looks like the others, also with `<th>` cells (a pipe table's first row is one, with its
separator row `| --- |`). The template import writes the header rows of a Word table in `<thead>`, as `<th>` cells:
its first row if the header look of its style is on (Table Design: Header Row — Word's default for a new table), the
rows Word repeats on every page, and the rows below them a merged cell of them takes (none if it goes down to the last
row; a picture or layout table has none). Bold, italic and the other inline formatting work in any cell, header or
not: `<strong>`/`**…**`, `<em>`/`*…*`, `color()`, `link()`, `footnote()`, `formula()` … Its widest row gives the number of columns; a row also counts the columns its `colspan`
cells and the `rowspan` cells above it take, so the widths of `table()` are those of the grid.

`colspan="m"` on a `<td>` or `<th>`: the cell and the m − 1 cells beside it are one cell (in Word merged
horizontally); the row's next cell follows after them. `rowspan="n"`: the cell and the n − 1 cells below it are one
cell (in Word merged vertically, its text at the top; its rows stay together on one page, in Word and in the PDF,
unless they are longer than a page); the rows below leave its columns out, their cells go to the next free column. Both together: a block of n rows and m columns. As in HTML a rowspan stays within the header rows
(`<thead>`) or within the rows below them, e.g. a text beside a table of values (four widths: the two columns of the
values, an empty gap column, the text):

```markdown
{{ table('3.6cm', '4.4cm', '0.6cm', '*') }}
<table>
  <tr>
    <td><strong>Reglertyp</strong></td>
    <td><strong>Werte</strong></td>
    <td rowspan="3"></td>
    <td rowspan="3">Der Vorteil dieser praktischen Einstellkriterien besteht darin, …</td>
  </tr>
  <tr><td>P-Regler</td><td>{{ formula('K_p = 0{,}5 \cdot K_{pKR}') }}</td></tr>
  <tr><td>PD-Regler</td><td>{{ formula('K_p = 0{,}8 \cdot K_{pKR}') }}<br>{{ formula('T_D = 0{,}12 \cdot T_{KR}') }}</td></tr>
</table>
```

A head of two rows with groups of columns («Reglertyp» two columns wide and two rows high):

```markdown
{{ table('1cm', '1cm', '3.5cm', '3.5cm', '3.5cm', '3.5cm') }}
<table>
  <tr>
    <td rowspan="2" colspan="2"><strong>Reglertyp</strong></td>
    <td colspan="2"><strong>Aperiodischer Regelvorgang</strong></td>
    <td colspan="2"><strong>Überschwingen von ca. 20%</strong></td>
  </tr>
  <tr><td>Führung</td><td>Störung</td><td>Führung</td><td>Störung</td></tr>
  <tr>
    <td rowspan="2">PI</td><td>{{ formula('K_P') }}</td>
    <td>{{ formula('K_p = 0{,}35 \cdot \frac{T_g}{T_u \cdot K_s}') }}</td> …
  </tr>
  …
</table>
```

`vertical` on a `<td>` or `<th>`: the cell's text turned, read from bottom to top (`vertical` or `vertical="up"`) or
from top to bottom (`vertical="down"`) — in Word the cell's text direction, its text centred along the cell. E.g. a
label beside a group of rows (the template import writes `vertical="up"` or `vertical="down"` for a cell Word turns):

```markdown
{% call table('1.9cm', '12.1cm', '1.6cm') %}
<table>
  <tr>
    <td rowspan="3" vertical="up">Bewertungskriterien</td>
    <td>Funktionsumfang vollständig geprüft</td>
    <td></td>
  </tr>
  <tr><td>Benutzerfreundlichkeit getestet</td><td></td></tr>
  <tr><td>Lizenzmodell und Kosten verstanden</td><td></td></tr>
</table>
{% endcall %}
```

`align` and `valign` on a `<td>` or `<th>`: where the cell's text stands in it — `align="left"` (the default),
`"center"` or `"right"`, the alignment of each of its paragraphs; `valign="top"` (the default), `"middle"` (also
`"center"`) or `"bottom"`, the cell's vertical alignment. A cell over several rows or columns (`rowspan`, `colspan`)
places its text in the whole merged cell. Both mean what is seen on the page, also in a turned cell: there
`valign="bottom"` is the bottom of the cell, where a text read from bottom to top starts (the converter sets Word's
alignments, which turn with the text, accordingly); a turned cell without them has its text centred along the cell
(`valign="middle"`) at its left side (`align="left"`). The template import writes them for a cell Word aligns so (not
the defaults; the alignment of a cell's paragraphs only if all of them with text have it):

```markdown
<table>
  <tr>
    <td rowspan="2" align="center" valign="middle">Gruppe</td>
    <td>Gewichtung</td>
    <td align="right">5</td>
  </tr>
  <tr>
    <td>Bewertung</td>
    <td align="right" valign="bottom">3</td>
  </tr>
</table>
```

`height` on a `<tr>`: the row at least that high, a length in cm, mm or pt (`<tr height="4cm">`; decimal comma
allowed) — higher if its text needs more; in Word the row height «At least» (Table Properties › Row). A row of only
turned cells needs it: LibreOffice gives such a row no height of its own, its cells are missing in the PDF. Make it as
high as its longest turned text, else LibreOffice wraps that text and cuts it off. The template import writes it for a
row Word gives a height of at least 1 cm («At least» or «Exactly»). E.g. a head with the criteria turned:

```markdown
{{ table('4cm', '1cm', '1cm', '1cm', '*') }}
<table>
  <thead>
    <tr>
      <td rowspan="2" valign="middle">Variante</td>
      <td colspan="3">Kriterien</td>
      <td rowspan="2" valign="bottom">Bemerkungen</td>
    </tr>
    <tr height="4cm">
      <td vertical valign="bottom">Sicheres Spannen</td>
      <td vertical valign="bottom">Einfaches Einrichten</td>
      <td vertical valign="bottom">Herstellkosten</td>
    </tr>
  </thead>
  <tr>
    <td>Variante 1</td>
    <td align="center">+</td>
    <td align="center">?</td>
    <td align="center">+</td>
    <td>Spannt schnell</td>
  </tr>
</table>
```

`solution` (without a value) on a `<td>` or `<th>`: the cell is a solution — its paragraphs in the style Solutions,
red by the template, like the text of a `> [!LOESUNG]` box (a list item in the cell keeps its list's style). Bold,
italic and `color()` work inside it (`color()` instead of the red). It goes with `align`, `valign`, `vertical`,
`rowspan` and `colspan`; a pipe table has no attributes. The template import writes it for a cell whose paragraphs
with text are all in the style Solutions (a cell with other text too: plain text), e.g. the crosses of a self-check:

```markdown
<table>
  <tr>
    <td solution>X</td>
    <td>Flächen mit einer stetigen Krümmung</td>
  </tr>
</table>
```

`bgcolor` on a `<td>` or `<th>`: the cell's background, a colour `#RRGGBB` as in `color()` (`bgcolor="#A6D4DC"`) —
in Word the cell's shading (Table Design › Shading), also over the shading of a header row; a cell over several rows or
columns (`rowspan`, `colspan`) is shaded as a whole. It goes with `align`, `valign`, `vertical` and `solution`; the
text keeps its colour (`color()` for another one). The template import writes it for a cell Word shades itself (its
colour as Word shows it, a theme colour too; not the shading the table style gives, e.g. its header row), also for an
empty cell:

```markdown
<table>
  <tr>
    <td>Kriterium</td>
    <td bgcolor="#A6D4DC">erfüllt</td>
    <td bgcolor="#FF7F7F" align="center">nicht erfüllt</td>
  </tr>
</table>
```

`indent` on a `<td>` or `<th>`: its text indented that far on the left, a length in cm, mm or pt (`indent="1.25cm"`;
decimal comma allowed) — in Word the left indent of the cell's paragraphs (its list items keep their list's indent),
e.g. a text column kept clear of arrows from the picture beside it (see [`image`](#image): `overlay` in a table cell).
It goes with the other attributes of a cell. The template import writes it for a cell whose paragraphs with text share
an indent of their own (Word's Paragraph › Indentation › Left):

```markdown
<table>
  <tr>
    <td>Schritt 1</td>
    <td indent="1cm">Die Skizze definieren und anschliessend extrudieren.</td>
  </tr>
</table>
```

Other tags, a `rowspan` or `colspan` that is no whole number from 1, a `rowspan` that goes beyond the header rows or
the last row, a `colspan` that runs into a column of a `rowspan` cell above (the converter shortens them), a
`vertical` other than `up` or `down`, an `align` other than `left`, `center` or `right`, a `valign` other than `top`,
`middle` (`center`) or `bottom`, a `solution` with a value, a `bgcolor` that is no `#RRGGBB` (no colour name, not
without `#`), a `height` or an `indent` that is no length in cm, mm or pt, a table inside a cell, text outside of a
cell and a missing `</table>` are problems.

`type`: the kind of table, `'default'` (the default: a table as above) or `'pictures'`: the table as pictures side by
side, e.g. `{% call table('8.2cm', '7.8cm', type='pictures') %}` (the
InDesign import writes it so for a group of pictures, an HTML table of `<td>` cells; the template import for a table in
the style Layout Table whose cells hold only pictures and captions), without a `Tabelle: …` line (a picture
table has no caption number). The table gets the style Layout Table (no borders, no cell margins, no header row). In
its cells a line (separated by `<br>`) of only `image()` calls is a paragraph in the style Image, consecutive text
lines one paragraph in the style Figure Caption; a picture is at most its column's width; the table stays on one page.

`type='layout'`: text and pictures side by side in columns, e.g. a text beside a picture with its caption, without a
`Tabelle: …` line. The table has no lines and no header row (the style Layout Table), 0.5 cm between its columns and
no margin at its outer edges, so its text lines up with the text column. In its cells the text is the body text
(Base Text): `<br>` is a line break inside a paragraph (no space, as in a normal table), an empty line (`<br><br>`)
or a new `<p>` starts a new paragraph (in a normal table both are line breaks too); a line of only `image()` calls is
a paragraph in the style Image, and each of its pictures with a `title` gets its caption below it: numbered, or with `numbered=False` only the
title (`wrap` stays a problem); a picture is at most its column's width. Its rows may break across pages. The template
import writes it for a table in the style Layout Table with other text in its cells.

```markdown
{% call table('8.2cm', '7.8cm', type='layout') %}
<table>
  <tr>
    <td><p>Die Gleichstrommaschine konnte sich …</p><p>Durch die Frequenzumrichter …</p></td>
    <td>{{ image('images/1020.jpg', width='7.8cm', title='BLDC-Motor mit integrierter Ansteuerschaltung', numbered=False) }}</td>
  </tr>
</table>
{% endcall %}
```

Lists in a cell of a normal table or a `table(type='layout')`: a cell line (after a `<br>`, or a `<p>`) that starts
with `- ` or `1. ` (as a Markdown list item) is a list item without its mark, in the style Bullet List or Numbered
List; the numbers are counted anew in each cell, and after other lines a numbered list starts anew (an empty
line between items does not end it). A numbered list starts at the number of its first item, as in Markdown: a cell
`2. Grössenordnung abschätzen` shows «2.», so the cells of a column can be numbered 1., 2., 3. (as a list in the text
or in `note()` and `frame()`: `3. …` counts 3, 4, …). In a normal table the other lines before, between and after the items each stay
one paragraph with line breaks; a cell without list lines is one paragraph as before. Not in a picture table (its text
lines are captions) or the learning objectives:

```markdown
<td>Die vier klassischen Gleichstrommotoren:<br>1. Reihenschlussmotor<br>1. Fremderregter Motor<br>1. Nebenschlussmotor</td>
```

`overlay`: a picture over the whole table, e.g. a transparent SVG of lines drawn across its cells (a path from cell
to cell, the solution of an exercise). Its file is relative to the chapter like `image()`'s (a missing file is a
problem). Its top-left corner is the table's corner, and it moves with the table; it is stretched to its size (an SVG
without keeping its proportions: draw it as wide and as high as the table) — but the SVG the template import makes is
fitted: its lines and rectangles move and stretch with the size, its circles and ellipses keep their proportions.
`overlay_width`: its width, cm, mm or pt (default: the table's width); `overlay_height`: its height (default: the
table's height). Without `overlay_height` the PDF step measures the table: it exports the document once, takes the
table's height from that PDF, writes it into the Word document and exports again (prints `overlay 1: as high as its
table, 4.13 cm (measured)`). After the export the build writes the overlay's size into the call in the Markdown, each
of `overlay_width` and `overlay_height` the call does not have (prints `overlay size written: _1_k.md:24:
overlay_width='15.90cm', overlay_height='4.13cm'`): every call with an overlay then shows both, and the next build
takes them as given — change them by hand, or delete `overlay_height` to have the table measured again. A size given in
the call stays as it is. In Word the overlay is a normal picture, anchored in the first cell (Layout in table cell, in
front of the text; its name in the Selection Pane holds the place of its call, e.g. `viva overlay @ _1_k.md:24`);
resized there by hand, it keeps its size when the document is exported again. The table stays on one page. The
template import writes it for the shapes Word draws over a table's cells, placed from their cell — straight lines
(Line, Straight Connector) with their arrowheads, circles and ellipses, rectangles, text boxes with their text, with
their outline and fill (also those of Word's default shape style, in the theme's colours) —: one SVG of the table's
size in the chapter's picture folder, the shapes where and in the order Word draws them (Word keeps no row heights in
the file: the import estimates them from the paragraphs' spacing and font size and the cells' pictures), without sizes
in the call (the first build writes them); grouped shapes count like single ones; other shapes (a triangle, a block
arrow, a freeform) are reported, not drawn. The shapes over a picture alone in its cell paragraph are that picture's own overlay instead (see
[`image`](#image): `overlay` in a table cell). It writes the converter's own overlay again, too, with both sizes if
they were measured or given:

```markdown
{% call table('5.3cm', '5.3cm', '5.3cm', overlay='images/1_cad_systeme/01.svg', overlay_width='15.90cm', overlay_height='5.04cm') %}
<table>
  <tr><td>1</td><td>2</td><td>3</td></tr>
  <tr><td>4</td><td>5</td><td>6</td></tr>
</table>
{% endcall %}
```

#### Pipe tables of each kind

Each kind of table can also be written without HTML, as a pipe table: one line per row, the cells between `|`; in a
cell `<br>` is a line break (and an empty line, `<br><br>`, a new paragraph in a layout table), a line starting with
`- ` or `1. ` a list item, and `image()`, `formula()`, `content()` and Markdown work as in an HTML cell. Not possible in
a pipe table: cells over several rows or columns (`rowspan`, `colspan`), turned, aligned, coloured or indented cells
(`vertical`, `align`, `valign`, `bgcolor`, `indent`), a cell over several lines and a `|` in a cell's text — these need an HTML table.

A normal table with a header row (the separator row `| --- |`), its caption and a name for `ref()`; the header row is
repeated on every page, a list in a cell:

```markdown
{% call table('4cm', '3cm', '*', anchor='motorarten') %}
Tabelle: Motorarten
| Motor | Leistung | Einsatz |
| --- | --- | --- |
| Asynchronmotor | 0,5 – 500 kW | Förderband, Pumpe |
| Servomotor | 0,1 – 15 kW | - Robotik<br>- CNC-Maschinen |
{% endcall %}
```

A normal table without header row (no separator row: every row a normal one), in the line form `{{ table(…) }}`
directly before it:

```markdown
{{ table('4cm', '*') }}
| Spannung | 3 × 400 V AC |
| Frequenz | 50 Hz |
| Schutzart | IP55 |
```

A layout table (`type='layout'`): a text beside a picture with its caption, no lines; in the cell an empty line
`<br><br>` starts a new paragraph; the gap between the columns takes 0.25 cm of each, so the picture is a little
narrower than its column:

```markdown
{% call table('8.2cm', '7.8cm', type='layout') %}
| Die Gleichstrommaschine konnte sich lange behaupten.<br><br>Durch die Frequenzumrichter sind ihre Vorteile aufgehoben worden. | {{ image('images/1020.jpg', width='7.5cm', title='BLDC-Motor', numbered=False) }} |
{% endcall %}
```

A picture table (`type='pictures'`): pictures side by side, below each its caption; the table stays on one page:

```markdown
{% call table('8.2cm', '7.8cm', type='pictures') %}
| {{ image('images/0060.jpg', width='7.8cm') }} | {{ image('images/0070.png', width='7.8cm') }} |
| Keilbahnkupplung | Elastische Kupplung<br>Kann Vibrationen ausgleichen. |
{% endcall %}
```

### frame

`{{ frame(color='#FFC000') }}`, `{{ frame(color='#00B0F0', background='#E6F7FD', thickness='2pt') }}` — on a line of its
own directly before a paragraph or a list (no empty line between): that block in a box with a coloured frame, e.g. a
definition that stands out. Its lines are `color` (`#RRGGBB`, default the accent colour `#03A4C0`) and `thickness` wide
(pt, mm or cm, from 0.25 pt to 6 pt; default `1.5pt`), its background `background` (`#RRGGBB`; without one white). In
Word the box is a paragraph in the style Frame, the box of the defaults; another colour or width are lines of the
paragraph's own and a background its own shading (Start › Rahmenlinien › Rahmen und Schattierung) — the Word import
reads them back. The box has the indents of a `note()` box; its Markdown as usual (bold, italic, links, `formula()`,
`index()`), a list item with «– » (numbered: «1.», «2.», …) before its text. Each `frame()` is a box of its own (two
one after another are two boxes). A `frame()` without a paragraph or a list directly below it is a problem:

```markdown
{{ frame(color='#FFC000') }}
**Produkt = Inhaltliche Beschreibung des Bauteils (CAD Daten, Handskizze etc.)**

{{ frame(color='#00B0F0') }}
**Artikel = Organisatorische Einheit (Zusammenfassung der Daten), welche im System geführt wird.**
```

Several blocks in one box: `{% call frame(…) %}` and `{% endcall %}` on lines of their own around paragraphs, lists
and `formula()` lines, as with `note()`; nothing inside, another block (a heading, a table, a picture, a label, …) or
a note or frame inside is a problem.

### qr_code

`{{ qr_code('https://example.org/test') }}`, `{{ qr_code('https://example.org/test', '25mm', '#03A4C0', 'center') }}`
— the QR code of `text` on a line of its own, `size` wide and high with its white quiet zone (cm, mm, in or pt), its
modules in `color` (`#RRGGBB`), at the `alignment` of the text column: `'left'` (default), `'center'` or `'right'`. The render step makes it (viva_publisher_converter/toolbox/qr_code_image.py)
and writes it into the rendered folder (`qr_codes/`); without `text` the picture is a warning sign with «QR-CODE
FAILURE», as large, so a missing code shows.

`{{ qr_code('https://example.org/test', style='basic') }}` — `style`, by name only: the look of the code (the warning
sign carries it too). Without it `'round_logo'` (`DEFAULT_STYLE`, the default of `qr_code_svg` in
viva_publisher_converter/toolbox/qr_code_image.py):

| `style` | the look |
|---|---|
| `'round_logo'` (default) | the finder patterns as drops, the other modules as bars and dots, the logo in the middle |
| `'round'` | as `'round_logo'`, without the logo |
| `'basic_logo'` | the finder patterns as drops, the other modules square, the logo in the middle |
| `'basic'` | as `'basic_logo'`, without the logo |
| `'default'` | square modules in one path, no logo: the look before the styles |

A code with the logo corrects more errors (level H) and has at least 25 modules a side. Another value is a problem.
The code's SVG carries its style (`data-qr-code-style`), and so does its file name; the Word import writes it back
(`'round_logo'`, the default, as no `style`). The demo document draws each style (demo_starter `_2_bilder.md`).

`{{ qr_code(id='sk_12') }}`, `{{ qr_code(id='sk_12', size='2cm') }}` — instead of `text`, by name only: the code of
a QR code of the database (`publisher.cnt_qr_codes`, its `id`), whose text, mostly a URL, can differ per language. The
render step takes it from `qr_codes.json` next to the manifest (`_main_.md`): a JSON object, each key an id, each
value its texts — `all` for every language, `de`, `fr`, `it`, `en` a language's own —, at least one, none blank:

```json
{"sk_12": {"all": "https://viva.ch/sk/12", "fr": "https://viva.ch/fr/sk/12"}}
```

The code shows the text of the document's language ([`document(language=…)`](#document)), else `all`; without a
`document()` only `all`. The API writes the file from the database when it builds a document; written by hand, it
serves the same. A file that is no such object, or a wrong entry in it, is a problem; an id without text (no file, the
id not in it, no text for the language) is a reference without target: a problem, in a document before `'proof'` the
warning sign (see [`document()`](#document)). `text` and `id` together are a problem. The Word import reads the id back
(the code's SVG carries it) and keeps a `qr_codes.json` in the folder it overwrites; in the JSON (db_json) the
argument is `qr_code_id`.

### content

`{% call content(uuid='…') %} … {% endcall %}` — in a table cell (an HTML table's `<td>` or `<th>`, a pipe-table
cell): what it encloses gets the identifier `uuid` (required). A cell may hold several, and text between them:

```markdown
<td>{% call content(uuid='…') %}Motor<br>Typ B3{% endcall %}<br>{% call content(uuid='…') %}- Pumpe{% endcall %}<br>{% call content(uuid='…') %}- Lüfter{% endcall %}</td>
```

or, in an HTML cell, over several lines (line breaks are spaces, as in HTML; a new line of the cell's text needs a
`<br>`, as without the call):

```markdown
<td>
{% call content(uuid='…') %}
Die Gleichstrommaschine konnte sich … behaupten.
{% endcall %}
</td>
```

What a call encloses is written as the cell writes its text (lines, list items, pictures and their captions, formulas)
in paragraphs of its own, which the conversion puts in a content control tagged with the uuid (see **uuid**); the
text between two calls is a paragraph of its own, without one. A picture or formula keeps its own `uuid=` inside. A
numbered list item in a call of its own starts at its written number (number them `1.`, `2.`, `3.`); a call around
nothing visible (an author comment, which a cell drops) leaves the cell empty. Not as `{{ content() }}`; without
`uuid`, outside a table cell or with its `{% endcall %}` in another cell it is a problem; a `uuid()` in a table cell
too (it would be lost): `content()` identifies a cell's text.

### uuid

`# Antriebe aufbauen {{ uuid('ce52bc2d-f681-4a49-9d3b-e150292d042a') }}`,
`Die Spannung steigt. {{ uuid('0f8fad5b-d9cb-469f-a165-70867728950e') }}` — the identifier of a heading or a
paragraph, a UUID of version 4, after the text it identifies: in a heading at its end, in a paragraph after its text
(the end of its last line is the place to aim for). One per heading or paragraph; a list item is a paragraph of its own.
So is a row `Key: value` of the imprint (under `#### …` of `cover.md` or `impressum.md`): its uuid at the end of
the row. A line that starts with `|` but belongs to no table (no separator row, no `table()` before it) is a
paragraph and takes a uuid like one.
Alone on a line, before the text, inside a heading, a second one in a paragraph or one in a table cell (there:
[`content()`](#content)) is a problem. The conversion drops it with the spaces before it and puts the heading, paragraph or list
item in a content control tagged with it (see **uuid** above); the text shows nothing of it.

### grid

`{{ grid() }}`, `{{ grid(n_height=10) }}`, `{{ grid('4mm', 30, 20, '0.2mm', '#03A4C0', 'center') }}` — squared
paper on a line of its own: a grid of `n_width` × `n_height` squares, each `spacing` wide and high, its lines
`thickness` wide (both cm, mm, in, pt or px, above zero) in `color` (`#RRGGBB`), the background transparent, at the
`alignment` of the text column: `'left'` (default), `'center'` or `'right'`. The picture is `n_width * spacing +
thickness` wide (the outer lines in full); the default, 32 × 47 squares of 5 mm, fills the 16 cm text column and
nearly the height of a page's text. A grid wider than the text column is reduced to it (the default by its 0.15 mm
line). The render step makes it (viva_publisher_converter/toolbox/grid_image.py) and writes it into the rendered folder
(`grids/`).

### learning_objectives

`{{ learning_objectives() }}`, `{{ learning_objectives('2.5cm', '13.5cm') }}` — the next table as the learning
objectives, on a line of its own directly before a pipe table or an HTML table (no `Tabelle: …` line: the learning
objectives have no caption number), one objective per row: `| LZ_1057 | Sie erklären den Aufbau. |`; the separator row `| --- | --- |`
may be left out (the table has no header row). The table gets the style Learning Objectives Table (lines in the accent colour, no header row: its first row is an objective like the others) and
these column widths, given and checked as for `table()`; without widths `'2.3cm', '13.7cm'` (the id, the
text: the 16 cm text column). Both imports write it for an LZ table of the source (a first column of `LZ_…` numbers;
the template import also for a table in the style Learning Objectives Table), without separator row:

```markdown
{{ label('Lernziel', icon='learning_objective') }}

{% call learning_objectives() %}
| LZ_1057 | Sie erklären den Aufbau. |
| LZ_7865 | Sie benennen Geräte. |
{% endcall %}
```

The line form, `{{ learning_objectives() }}` directly before the table, is the same; in `{% call %}` … `{% endcall %}`
only the table may stand. Each objective's id stays as written, without a link: in Word and in the PDF it is the
cell's text. `link_leo()` after it stays right after it (the render step drops the spaces between).

### link_leo

`{{ link_leo('4DB5AA70-18E2-DC4F-9E3C-8C6650BD5BF9') }}`, `{{ link_leo('4DB5AA70-…', 'D004F129-…') }}` — the keys of a
learning objective in the database futuremem (link learning objective), in the first cell of its row of
`learning_objectives()`, right after the number of the objective; each key a GUID of 8-4-4-4-12 hexadecimal digits,
at least one:

```markdown
{% call learning_objectives() %}
| LZ_1057 {{ link_leo('4DB5AA70-18E2-DC4F-9E3C-8C6650BD5BF9', 'D004F129-989D-18BA-92A8-68F10EB3D8FC') }} | Sie erklären den Aufbau. |
| LZ_7865 {{ link_leo('1566CE6E-5F41-DDCD-81D2-44E2CBF1D575') }} | Sie benennen Geräte. |
{% endcall %}
```

The converter writes the keys as the Word comment `link_leo: <key>; <key>` of the author futuremem on the number, as
the authors write them (author guide, chapter 6.1.3); the PDF shows no comments. Several keys in one call are one
comment; several calls on one number, `| LZ_1057 {{ link_leo('…') }} {{ link_leo('…', '…') }} |`, one comment each. The
template import writes such a comment on the number of a learning objective back as `link_leo()`. It replaces the
former `link_lo()`: a call of `link_lo()` is a problem, and the template import reads a Word comment `link_lo: …` as
an ordinary comment (reported, not written).

`link_leo()` at the end of a heading or a text paragraph links that section (the heading and what follows it, up to
the next heading of the same or a higher level) or that paragraph to the learning objective: after its text, before
`anchor()` and `uuid()`; several calls are possible:

```markdown
## Leistung bei Drehbewegungen {{ link_leo('4DB5AA70-18E2-DC4F-9E3C-8C6650BD5BF9') }} {{ anchor('drehbewegung') }}

Die Welle eines Motors überträgt ein Drehmoment. {{ link_leo('D004F129-989D-18BA-92A8-68F10EB3D8FC') }}
```

The converter writes the comment over the whole heading or paragraph (not into the chapter overview of the colour
band); the template import writes such a comment anywhere in a heading or a text paragraph — also on a few words of
it — back as `link_leo()` at its end.

`year` (default `None`: the keys are valid for every year) names the futuremem years the keys are valid for, in two
digits (`26` is 2026): a year `27`, a list of years `[26, 27]` (each once), a comparison `'>=26'`, `'>26'`, `'<=27'`,
`'<27'` or a range `'26-28'` (both years included). A year futuremem does not have yet is valid: `'>=26'` takes in
2028 as soon as futuremem has it.

```markdown
## Leistung bei Drehbewegungen {{ link_leo('4DB5AA70-18E2-DC4F-9E3C-8C6650BD5BF9', year='>=26') }}

Die Welle eines Motors überträgt ein Drehmoment. {{ link_leo('D004F129-989D-18BA-92A8-68F10EB3D8FC', year=[26, 27]) }}
```

The comment names the years after the keys: `link_leo: <key>; <key>; year: >=26` (a list: `year: 26, 27`); the
template import reads them back as `year=`, a comment whose year is none of these forms as an ordinary comment
(reported, not written). Errors: a year of four digits (`2027`), a year as text (`'27'`), a range that ends before it
starts, an empty list, a year twice in the list. A `link_leo:` comment elsewhere (a list item, a note, a table cell …) or without a
key, and any other comment, the import leaves out, each with a note in `CONVERT.md`. Errors: no key, a key that is no
GUID, a keyword argument `keys=`, a call anywhere else (inside the text of a paragraph, not at its end, in a list item,
a box, a `note()` or `frame()`, another cell, a normal table, before the number or with text after it).

### link_fm

The link of a heading to futuremem, the FmLink of viva_common (`viva_common/models/futuremem.py`), as its JSON on the
lines right after the heading:

```markdown
## Leistung bei Drehbewegungen {{ link_leo('4DB5AA70-18E2-DC4F-9E3C-8C6650BD5BF9') }} {{ uuid('0f8fad5b-d9cb-469f-a165-70867728950e') }}
{% call link_fm() %}
{
  "uuid": "3d813cbb-47fb-42ba-91df-831e1593ac29",
  "pk_lze2bpl": {
    ">=26": ["4DB5AA70-18E2-DC4F-9E3C-8C6650BD5BF9"],
    "27": ["1566CE6E-5F41-DDCD-81D2-44E2CBF1D575"]
  }
}
{% endcall %}
```

The call takes no arguments: its body, a JSON object, is its arguments, the fields of FmLink. `pk_lze2bpl`: by
futuremem years the pk_fm of each linked row of the table lze2bpl in those years' fm_calc schemas. A key names the
years as `year=` of [link_leo](#link_leo) does, in two digits (`26` is 2026) and as JSON text (FmYears of
viva_common):

| key | years |
|---|---|
| `"all"` | every year (`"None"`, the former text, is read too) |
| `"27"` | that year |
| `"[26, 27]"` | those years, at least one, each once (`"[26,27]"` is read too) |
| `">=26"`, `">26"`, `"<=27"`, `"<27"` | a comparison |
| `"26-28"` | a range, both years included |

A year futuremem does not have yet is valid (`">=26"` takes in 2028 as soon as futuremem has it). Keys may overlap: a
year's rows are those of every key that takes it in, in the order of the keys, each once (`FmLink.get(year)`; above:
2026 the first key, 2027 both). At least one key, no two naming the same years (`"[26,27]"` and `"[26, 27]"`), each
with at least one row, each row once. `uuid`: the FmLink's, the identifier of the call (a UUID of version 4, once in
the document). Any layout of the JSON is read; the JSON conversion (`db_json`) writes it as above (a list as
`"[26, 27]"`).

`{% call link_fm() %}` stands on the line right after its heading, so at most once per heading. The converter writes
nothing of it: neither Word nor the PDF show it, and the Word imports cannot read it back. In the JSON of `db_json` it
is the heading's `fm_link`. Errors: `{{ link_fm() }}` (only as `{% call %}`), arguments in the call, a body that is no
JSON or no JSON object, an unknown field, a uuid that is none, no key, a key that names no years (`"2026"`, `"[]"`,
`"=>26"`, `"28-26"`, `"[26, 26]"`), two keys naming the same years (also `"all"` and `"None"`), a key without rows,
an empty row, a row twice in a key, the call anywhere else (after an empty line, a paragraph or a list item, in a
`note()` or `frame()`).

A heading without `link_fm()` gets its `fm_link` in the JSON calculated from the [link_leo](#link_leo) calls: those at
the end of the heading and in its section up to the next heading (at the end of a paragraph, in a learning objectives
row) give their keys by their `year=` (none: `"all"`), each key once. A heading without `link_leo()` in its section
takes the link of the nearest higher heading before it (`#` the highest; a heading of the same or a lower level passes
nothing on). A chapter's first `learning_objectives()` (in the chapter file or a subchapter) also gives the keys of
its rows to the chapter's `#` heading, after the heading's own: the `#` passes them on to the headings without
`link_leo()` (e.g. «Einführung / Lernsituation»); a later `learning_objectives()` does not. This starts afresh in
each chapter file; a subchapter file carries on its chapter. A written `link_fm()` is never changed: it stays as
written, and the headings below it without `link_leo()` take it. The calculated links are not written back into the
Markdown (`json_2_md`).

### label

`{{ label('Lernziel', icon='learning_objective') }}`,
`{{ label('Selbstkontrolle', icon='arrow_right', link='https://example.org/test') }}`,
`{{ label('Hinweis', icon='bell', offset_x='4mm', offset_y='50%') }}`,
`{{ label('Beispiel', icon='magnifying_glass') }}` — a label on a line of its own, e.g. above the learning
objectives, for a self-check, above the notes of a Hinweis or above an example: icon and text in a grey box (the style Label, accent
colour on grey) as wide as they are, at the left edge of the text column; the next block follows without an empty
line. `text` must not be empty; `icon` is a file name in `reference/template/icons/` without `.svg` (letters, digits,
`-`, `_`) and must exist; `link` (a URL: `https://…`, `http://…`, `mailto:…`) makes the label a hyperlink, clickable
in Word and in the PDF. `offset_x` (cm, mm, pt or % of the text column) moves the label this far to the right;
`offset_y` (cm, mm, pt or % of the label's height, at most the label's height of 15 pt) lets it reach this far down
into the box of the `note()` directly below it (the note colour behind that part of the label: `'50%'` puts the
label half on the box's top edge); `offset_y` without a `note()` as the next block is a problem. Both default to
`None`: no offset. The InDesign import writes the label of each LZ table, each Selbstkontrolle button (with its
hyperlink, if it has one, and a `qr_code()` below it) and each Hinweis (with `offset_x='4mm'`, the label's left edge
at the note text, and `offset_y='50%'`); the template import a `label()` for each paragraph in the style Label.

### list

`{% call list() %}` … `{% endcall %}` — a list (`- …`, `1. …`, also with its sub-items) between the two lines, each
on a line of its own: the list as it is without them; the call gives it its identifier (`uuid=`, as the imports
write it). Only as such a call (`{{ list() }}` is a problem), with one list inside and nothing else (no list or
another block is a problem); inside `{% call note() %}` its items are notes as without it:

```markdown
{% call list() %}
- Vorgehensweise
- benötigtes Material
- Wahl der Messinstrumente
{% endcall %}
```

### note

`{{ note() }}` — on a line of its own directly before a paragraph or a list (no empty line between): that block in
the style Note (a light blue box), its Markdown as usual (bold, italic, links, `formula()`, `index()`); a list item
gets «– » (numbered: «1.», «2.», …) before its text. Notes one after another form one box, without an empty paragraph
between them. A `note()` without a paragraph or a list directly below it is a problem. A Hinweis box below its label:

```markdown
{{ label('Hinweis', icon='bell', offset_x='4mm', offset_y='50%') }}

{{ note() }}
Vor dem Einschalten die Motordaten prüfen.

{{ note() }}
- falsche Motordaten
- Rampe zu kurz
```

Several blocks in one note: `{% call note() %}` and `{% endcall %}` on lines of their own around paragraphs, lists
and `formula()` lines (empty lines between them as usual). They are written as if a `note()` stood before each of
them: one box, without empty paragraphs. Nothing inside, another block (a heading, a table, a picture, a label, …)
or a note inside is a problem. The InDesign import writes the paragraphs and lists of each Hinweis box so, below its
label; the template import the paragraphs in the style Note:

```markdown
{{ label('Hinweis', icon='bell', offset_x='4mm', offset_y='50%') }}

{% call note() %}
Sicherheit steht auch hier an oberster Stelle.

- Anlage spannungsfrei schalten
- gegen Wiedereinschalten sichern

{{ formula('U = R \cdot I') }}
{% endcall %}
```
