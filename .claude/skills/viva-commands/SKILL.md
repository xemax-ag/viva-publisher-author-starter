---
name: viva-commands
description: Format, write, convert and check the Markdown content of a viva publisher document (template textbook_2026_V02 → Word → PDF) with the render-step commands of COMMANDS.md — {{ image() }}, {{ table() }}, {{ formula() }}, {{ ref() }}/{{ anchor() }}, {{ cite() }}, {{ footnote() }}, {{ index() }}, {{ label() }}, {{ note() }}, {{ frame() }}, {{ learning_objectives() }}/{{ link_leo() }}, {{ uuid() }} and the manifest _main_.md with {{ document() }} (title, state development/production, type subject_knowledge/exercises/exams/…, language de/fr/it/en) and {{ subchapter() }} (a chapter split into files). Use this skill whenever the user wants to create or edit a manifest, chapter, cover, impressum, management summary, glossar or quellen file (e.g. under 2_md_content/), turn plain Markdown, Word-exported or pasted text into this format, add pictures, tables, formulas, learning objectives, Hinweis/Beispiel/Aufgabe boxes or cross references, or find and fix render-step problems — even if they don't mention COMMANDS.md or "commands".
---

# viva-commands: Markdown for the viva publisher converter

A document is a folder of Markdown files. Its manifest `_main_.md` lists the cover, the chapters and the
directories in order. The files contain Jinja calls `{{ name(…) }}`. The render step checks every call. **A single
failing call stops the whole conversion.** That is why exactness matters more than anything else here: a
nicely worded chapter with one wrong argument produces no Word document at all.

The pipeline of an author project: `content/1_docx_source/` (Word sources) →
**`content/2_md_content/<document>/`** (what you edit) → `content/3_md_rendered/` (render output, markers
`⟦name {…}⟧`) → `content/4_docx_pdf_result/`. Edit only the `2_md_content` files. The other folders are produced by
the converter, so changes there are overwritten.

## This skill's files

Everything this skill needs is in its own folder, written `<skill>` below (the base directory shown when the skill
is loaded):

| Path | What it is |
| --- | --- |
| `<skill>/references/COMMANDS.md` | the reference of every command |
| `<skill>/assets/demo_starter/` | a complete example document that passes the checker and uses every command |
| `<skill>/scripts/check_commands.py` | the checker (step 3 of the workflow) |
| `<skill>/scripts/calibrate.py` | for maintainers: compares the checker with the converter's render step |

The files in `<skill>` are reference material. Don't edit them while working on a user's document. Copy what you
need into the document instead. A `demo_starter` document in the user's project is a separate copy that the user
may edit.

## Sources of truth

1. **`<skill>/references/COMMANDS.md`** is the authoritative description of every command: arguments, defaults,
   where it may stand, and what counts as a problem. When this skill and COMMANDS.md disagree, COMMANDS.md wins.
   Read its *Writing a call* section and the *Overview* table once per session. Then read the section of each
   command you use before you write it, because the details (units, allowed values, combinations) live there.
   Each command has a heading of its own (`grep -n '^### image' <skill>/references/COMMANDS.md`). The file is a
   copy of the converter's `viva_publisher_converter/COMMANDS.md`. If a converter checkout is at hand
   (see step 4) and its copy differs, the converter's copy is newer.
2. **`<skill>/assets/demo_starter/`** is a complete document that passes the checker and uses every command. Copy
   its patterns:

   | Demo file | Shows |
   | --- | --- |
   | `_main_.md` | manifest: document (title, state, type, language), watermark, cover with picture, imprint, management summary, TOC, chapters with opener pictures, a chapter with two subchapters, lists of figures/tables, glossar, bibliography, keyword index |
   | `cover.md`, `impressum.md`, `management_summary.md`, `glossar.md`, `quellen.md` | the formats of these files |
   | `_1_text_und_struktur.md` | headings + `anchor()`, bold/italic, `color()`, `<br>`, escapes, lists, `{% call list() %}`, a Markdown link `[…](…)`, `ref()`, `footnote()`, `cite()`, `index()`, `uuid()`, an author comment `<!-- … -->`, a code block, `page_break()`; `link()` and the comments `{# … #}` and `[//]: # (…)` only as shown source; line and character spacing of single texts (`text_rendering.json`) |
   | `_2_bilder.md` | `image()` with every option (also `overlay`: arrows over a picture, reaching beside it), placeholder `((…))`, `qr_code()` (also by `id=`, its text from `qr_codes.json`), a picture over 5 MiB with its file server place in `big_media.json`, `grid()`, a picture and a QR code some points lower (`image_rendering.json`); a Markdown picture `![…](…)` only as shown source |
   | `_3_0_tabellen.md` | `Tabelle:` captions, `table()` widths/anchor/`numbered`/`heading`/`note`, on HTML tables (the Word import writes every table as one); a pipe table only as shown source (the source of Tabelle 3.1, below it); the chapter of the two subchapters below |
   | `_3_1_html_tabellen.md` | a subchapter (no `#` heading, starts at `##`): how `subchapter()` and `document(state=…)` work, HTML tables, colspan/rowspan, turned cells, row `height`, `bgcolor`, a table's `overlay` |
   | `_3_2_bilder_in_tabellen.md` | a subchapter: `type='pictures'`, `type='layout'`, a cell picture with its `overlay` beside a cell with `indent`, `content()` |
   | `_4_formeln.md` | `formula()` inline, on its own line, `align`, LaTeX examples |
   | `_5_didaktische_elemente.md` | `label()` + icons, `learning_objectives()` + `link_leo()` (in the table and at the end of a paragraph, as at the end of a heading; with `year=`), `link_fm()`, `note()`, `frame()`, boxes `> [!AUFGABE]` etc., Selbstkontrolle |

   The demo was regenerated from Word (its blocks carry uuids), so most sections show their source as text: a
   paragraph after the working element, its lines joined with `<br>`, each call in `{% raw %}` … `{% endraw %}` (a
   few are still `{% raw %}` code blocks). That text is only there to teach the commands. Copy the working element,
   never the shown source: its `<br>` joins lines that must stand on lines of their own (a pipe table's rows, a call
   alone on its line). What the demo has only as shown source (a pipe table, a Markdown picture, `link()`, the
   comments `{# … #}` and `[//]: # (…)`) takes its form from the table below and COMMANDS.md. Its two checker
   warnings are expected, leave them: `qr_code()` without text (on purpose), and the shown source `Tabelle: …` in
   `_3_0_tabellen.md`.

## Workflow

1. **Orient.** Find the document folder and read its `_main_.md`. Before adding `ref()` or `cite()`, collect what
   already exists: the anchors (`grep -rn "anchor" <folder>`) and the keys in the sources file. If the user gives
   a single loose file, ask which document it belongs to, or check it on its own.
2. **Format.** Use the mapping table below. Change markup, not content. Keep the author's wording, language and
   spelling (the demo is Swiss German: «ss» instead of «ß», «…» quotes). New text you have to write yourself, such as
   captions and label texts, follows the document's style.
3. **Check.** Run the checker and fix every error:
   ```bash
   python3 <skill>/scripts/check_commands.py <document folder | any file in it>
   ```
   It finds `_main_.md` and checks the whole document together: call syntax and arguments, where each command may
   stand, the files it names, table widths against columns, the tags and attributes of HTML tables, uuids, anchors,
   `ref()` targets and `cite()` keys. It was calibrated against the real render step. `error` means the render step
   rejects it. `warning` means the render step accepts it, but the result is probably not what was meant (e.g. a
   `Tabelle:` line that is not directly above its table loses its caption number, a row of only turned cells without
   `height` is missing in the PDF, a cell line `+ ja` becomes a list item). `info` lists placeholders for pictures
   that are still missing.
   Unlike the render step, which stops at the first Jinja syntax error, the checker lists every problem in one
   pass, so fix them all and then run it again.
4. **Confirm with the real render step** if the converter is available, because it also checks the LaTeX of
   `formula()`, which the checker cannot. The converter reads `content/<document>/` in the folder it runs in, so
   render a temporary copy:
   ```bash
   tmp=$(mktemp -d) && mkdir "$tmp/content" && cp -r <document folder> "$tmp/content/" && \
     (cd "$tmp" && PYTHONDONTWRITEBYTECODE=1 uv run --project <env> --no-sync \
       python -m viva_publisher_converter.md_render --document <document name>); echo "exit $?"; rm -rf "$tmp"
   ```
   `<env>` is a project whose environment has the converter: the user's project if `uv run python -c "import
   viva_publisher_converter"` works there, otherwise a converter checkout (e.g. `~/viva-publisher-converter`).
   It prints the problems with their file and line, or exits with 0. If no converter is available, say so.
   A Jinja syntax error (e.g. `expected token ',', got 'Entwurf'`: a `'` inside a `'…'` string) makes the render
   step drop that whole file, and with it its anchors: every `ref()` to them, also in other files, then reports
   «no anchor». Fix the syntax error first; those messages go away with it.
5. **Report.** Say what you changed and what is still open: placeholders, refs to targets that don't exist yet,
   pictures that look wrong, anything you couldn't decide, and whether the real render step ran.

## From source text to commands

Much stays plain Markdown: a paragraph (Word: Base Text, Standard), `**bold**`, `*italic*`, `` `code` ``, `<br>` (line
break inside a paragraph), lists `-` / `1.` (Word: Bullet List, Bullet List 2, Numbered List; nested with 4 spaces; a
numbered list starts at its first number), `[text](url)`, code fences and escapes (`3\. Schritt`, `\# kein Titel`,
`2\*3`). For everything else (the Word style in brackets, where a Word export names it):

| In the source | Write |
| --- | --- |
| chapter title (Word: Überschrift 1 / Heading 1) | exactly one `# Title` as the first line; `{{ anchor('kap_…') }}` at its end only if something refers to it with `ref()`. `##`/`###` (Überschrift 2/3) are numbered (1.1, 1.1.1), `####` (Subheading) is an unnumbered subheading. Do not type the numbers yourself. |
| a chapter too large for one file | the chapter file (with its `#` title) + one file per part, each without a `#` heading (it starts at `##`), in the chapter file's folder; in the manifest `{{ subchapter('_3_1_….md') }}` right after its `chapter()`, in order. The render step appends each to its chapter. |
| picture + «Abbildung 3: Aufbau» | `{{ image('images/aufbau.png', title='Aufbau') }}` on its own line, `anchor='abb_aufbau'` only if something refers to it with `ref()`. Drop «Abbildung n:» because the converter numbers the caption. Leave out `width` unless the picture should be smaller: without it the picture keeps its native size (pixels ÷ dpi, at most the text column), and a larger `width` blows it up and blurs it. |
| a picture the text flows around (Word's layout «Quadrat», «Passend», «Rechteck» …; «Mit Text in Zeile» is none) | `wrap=True` in its `image()`, on its own line before the paragraph that flows around it: the picture on the left, with `align='right'` on the right. Not with `overlay`, not in a table cell. |
| picture not yet available | `((aufbau.png))` placeholder. An `image()` pointing to a missing file is a problem. |
| «siehe Abbildung 3 / Tabelle 2 / Abschnitt 1.2» | `{{ ref('abb_aufbau') }}` (`'title'`, `'page'` for title or page) + an anchor on the target. Never hard-code numbers. |
| table + «Tabelle 2: Werte» (Word: Figure Caption below the table) | `Tabelle: Werte` directly above the table (no blank line). Drop «Tabelle n:» because the converter numbers the caption and puts it below the table in Word. For widths, `anchor=`, `heading=`/`note=`: `{{ table(…) }}` on the line above, or `{% call table(…) %}` around both. |
| a line above or below a table or picture that belongs to it («Zum Thema …:», «* Mögliche Gewichtung», «Quelle: …»; Word: Element Title, Element Note) | `heading='…'` / `note='…'` of its `table()` or `image()`, not a paragraph of its own: kept on the element's page, unnumbered, not listed; the note below the caption (a leading `*` escaped, the backslash doubled: `note='\\* Mögliche Gewichtung'`). Not on a picture in a table cell. |
| a table's header row (Word: Tabellenentwurf › Überschrift, repeated on each page) | the separator row `\| --- \|` after the first row of a pipe table (`<thead>` in an HTML table); without it the table has no header row |
| merged cells, multi-line cells, `\|` in a cell | an HTML `<table>` (pipe tables cannot do these) |
| a solution in a table cell (red), an aligned, turned, coloured or indented cell | on a `<td>`/`<th>` of an HTML table: `solution` without a value (`<td solution>X</td>`: the cell's text in the style Solutions, red by the template), `align="center"`/`"right"`, `valign="middle"`/`"bottom"`, `vertical="up"`/`"down"`, `bgcolor="#A6D4DC"` (the cell's background, `#RRGGBB`), `indent="1.25cm"` (the cell's text indented on the left) |
| lines or circles drawn over a table (a path from cell to cell, a marked cell) | `overlay='images/…/01.svg'` in its `table()` call: a transparent SVG over the whole table, from its top-left corner (an SVG of your own is stretched to the table, the Word import's is fitted: its circles stay round); without `overlay_height` the PDF step measures the table, and the build writes `overlay_width` and `overlay_height` into the call (each it lacks): every overlay call then shows both, change them by hand |
| arrows, lines, circles or text drawn over a picture (pointing at a detail of a screenshot) | `overlay='images/…/03.svg'` in its `image()` call: a transparent SVG over the picture from its top-left corner, `overlay_x`/`overlay_y` move it (negative: left/up; where it sticks out above or below, the picture gets that room); its size defaults to the picture's drawn size, and the build writes `overlay_width` and `overlay_height` into the call; not with `wrap`; in a table cell only for a picture alone on its line of the cell (placed from the picture, it may reach over the cell's edge). Arrows that are part of the picture file stay in the file |
| a header row of only turned cells (criteria written upwards) | `<tr height="4cm">`, as high as its longest turned text: without a height LibreOffice leaves such a row out of the PDF |
| a cell line starting with `+ `, `- `, `* ` or `1. ` that is no list item (`+ ja`, `- nein`) | escape its first character: `\+ ja`, `\- nein` (else the line becomes a bullet or numbered item) |
| pictures side by side / text beside a picture | `{% call table(…, type='pictures') %}` / `type='layout'` |
| program code or other text that must stay exactly as written (Word: Code, Courier New) | a code block: ```` ```python ```` … ```` ``` ```` on lines of their own, the lines as written (no Markdown, no escapes inside); `{% raw %}` … `{% endraw %}` around it if it shows calls. In Word one paragraph in the style Code. |
| superscript or subscript (Word: Hochgestellt, Tiefgestellt; H₂O, m², «¹⁾») | `H<sub>2</sub>O`, `m<sup>2</sup>`: text in the text's font, also in the cells of pipe and HTML tables; Markdown and inline calls work inside (`<sup>**2**</sup>`). No `formula()` for it (that is an equation); inside a formula an exponent stays LaTeX. `<sup>` meant as text: `\<sup>` |
| formula (`$…$`, Word equation) | `{{ formula('U = R \cdot I') }}`: inline in the sentence, or on its own line for a display formula. `$…$` stays text. |
| footnote `[^1]` | `{{ footnote('Text') }}` right after the word, no space before it |
| literature reference «[1]», «(Meier 1999, S. 23)» | `{{ cite('meier1999', '23') }}` + `meier1999: …` line in the sources file + `bibliography()` in the manifest |
| keyword for the index | `{{ index('Motor') }}Motor` directly before its word, inline only + `keyword_index()` in the manifest |
| learning objectives | `{{ label('Lernziele', icon='learning_objective') }}`, blank line, `{% call learning_objectives() %}` with rows `\| LZ_0101 \| Sie erklären … \|` |
| a learning objective's keys in futuremem (Word comment «link_leo: KEY; KEY») | `{{ link_leo('4DB5AA70-18E2-DC4F-9E3C-8C6650BD5BF9', …) }}` (each key a GUID 8-4-4-4-12): right after the number in the first cell, `\| LZ_0101 {{ link_leo('…') }} \| Sie erklären … \|`, or at the end of a heading or text paragraph (links that section or paragraph), after its text, before `anchor()` and `uuid()`. In the JSON (db_json) they also give each heading its futuremem link (`fm_link`, see the next row). Not in a list item, box or other cell. `year=` limits the keys to futuremem years, two digits: `27`, `[26, 27]`, `'>=26'`, `'26-28'` (none: every year; comment «link_leo: KEY; year: >=26»). The former `link_lo()` no longer exists. |
| a heading's link to futuremem (FmLink: by years its lze2bpl rows) | on the line right after the heading: `{% call link_fm() %}`, the FmLink's JSON `{"uuid": "…", "pk_lze2bpl": {">=26": ["…", "…"], "27": ["…"]}}` (any layout; a key names years as `link_leo(year=)` does, as text: `"all"` every year, `"27"`, `"[26, 27]"`, `">=26"`, `"26-28"`; keys may overlap, a year's rows are those of every key taking it in), `{% endcall %}`; once per heading. Nothing of it in Word or the PDF; in the JSON (db_json) the heading's `fm_link`. **Usually not written:** without it db_json calculates the heading's `fm_link` from the `link_leo()` of its section (up to the next heading), else takes the nearest higher heading's; a chapter's first `learning_objectives()` also gives its keys to the chapter's `#` heading, which passes them on (e.g. to «Einführung / Lernsituation»); afresh in each chapter, a subchapter carries on. Write `link_fm()` only where the author wants a fixed link: it is never changed (later `link_leo()` edits no longer reach that heading) and the headings below it without `link_leo()` take it. Keep an existing one as it is. |
| «Hinweis» box | `{{ label('Hinweis', icon='bell', offset_x='4mm', offset_y='50%') }}`, blank line, `{{ note() }}` directly above the paragraph/list, or `{% call note() %}` … `{% endcall %}` for several blocks |
| «Hinweis» label above a normal paragraph (no box) | `{{ label('Hinweis', icon='bell', offset_x='4mm') }}`, blank line, the paragraph. No `offset_y`: it reaches into a `note()` box and is a problem without one. |
| example / summary / link to a quiz | `label('Beispiel', icon='magnifying_glass')`, `label('Zusammenfassung', icon='summary')`, `label('Selbstkontrolle', icon='arrow_right', link='https://…')` + `{{ qr_code('https://…') }}` |
| a QR code of the database (by its id; its URL kept in one place, per language) | `{{ qr_code(id='sk_12') }}` (by name only, no text): the text from `qr_codes.json` next to `_main_.md`, `{"sk_12": {"all": "https://…", "fr": "https://…"}}` (`all` every language, `de`/`fr`/`it`/`en` a language's own), in the document's `language=`. The API writes the file from the database; don't invent ids or URLs: ask, or keep `qr_code('https://…')`. A missing file, id or text is an error (development: a warning, the «QR-CODE FAILURE» sign) |
| a picture larger than 5 MiB (`medium_in_db_max_size`: the database keeps it on a file server) | `{{ image(…) }}` as always, the file in `images/` with the others; its place in `big_media.json` next to `_main_.md`, keyed by its path from the manifest folder: `{"images/2_bilder/grosses_bild.png": {"file_server_type": "viva_pub_file_server", "file_server_path": "media/…/grosses_bild.png"}}` (relative to the file server's root, no leading `/`, no `..`). Nothing of it in the call. The API writes the file from the database; don't invent places: ask. A big picture without entry is an error (development: a warning, built as usual); an entry no `image()` names a warning |
| a picture or QR code some points lower or higher, so that a single line stays on its page (typesetting: orphans, widows) | the call as always, its size unchanged; the offset in `image_rendering.json` next to `_main_.md`, keyed by the call's `uuid=`: `{"d72fb91a-5bef-4bc1-86af-d912a91acddc": {"height": -12}}` (added to the drawn height, the width in proportion: a number of points, or a length `"-4mm"`, `"-0.4cm"`, `"-12pt"`; for the language of this Markdown only). Only when the user asks for it; keep existing entries and the uuids they name |
| exercise, solution, other boxes | `> [!AUFGABE] Aufgabe 1: Titel` then `> text` lines; also `LOESUNG`, `HINWEIS`, `MERKSATZ`, `LERNZIEL`, `SELBSTKONTROLLE`, `KOMMENTAR` (an unknown kind becomes a Hinweis) |
| definition that should stand out (Word: style Frame, or a paragraph with a box border) | `{{ frame() }}` directly above the paragraph (`color=`, `background=`, `thickness=`) |
| coloured warning text | `{{ color('Lebensgefahr!') }}` (default signal red) |
| note for the editor, visible in Word | `<!-- … -->` becomes an author comment in Word (style Author Comment) |
| note that must not appear anywhere | `{# … #}` or `[//]: # (…)` |
| forced page break | `{{ page_break() }}`, sparingly; the styles do the layout |

## Rules that the render step enforces

These are the mistakes the render step most often rejects. The full lists are in COMMANDS.md.

- **Syntax.** Write `{{ name(…) }}` with spaces inside the braces. Strings go in `'…'`; a text containing `'` goes
  in `"…"`. Positional arguments only in the documented order. Unknown, missing or doubled arguments are problems.
- **A backslash in a string is doubled**: `note='\\* Mögliche Gewichtung'`, `title='C:\\Daten'`, as the imports
  write it. Jinja reads a single one as an escape (`'\n'` a newline) or as an invalid escape sequence (`'\*'`:
  deprecated, an error in a future Python); the checker warns about it. Keep the doubled ones the imports wrote.
- **LaTeX is written as is**, with single backslashes: `formula('\frac{U}{R}')`, decimal comma `0{,}5`, units
  `5\,\text{m}`. `formula()` is the only call whose strings take single backslashes.
- **Placement.** Block commands stand on a line of their own with blank lines around them: `image`, `label`,
  `qr_code`, `grid`, `page_break`. `image()` may also sit in a table cell. There are two exceptions:
  `note()`/`frame()` stand *directly* above their paragraph or list, and the line form of `table()`/
  `learning_objectives()` stands *directly* above the table (or its `Tabelle:` line). `index`, `link`, `color`,
  `footnote`, `ref`, `cite` are inline. `anchor()` goes at the end of a heading. `uuid()` goes at the very end of
  its heading or paragraph.
- **`note()` takes no text.** Its paragraph is the next line: `{{ note('Text') }}` is a problem («takes 0
  positional arguments»). A `label()` with `offset_y` needs a `note()` as the next block.
- **Enclosing calls.** `{% call x() %}` and `{% endcall %}` each stand on a line of their own. The only
  exception is `content()` inside a cell. A `note`/`frame` call holds only paragraphs, lists and `formula()`
  lines. A `table` call holds only the `Tabelle:` line and the table. `list()` and `content()` exist only as calls.
- **Tables.** Column widths are optional: without them (`table()`, or no `table()` at all) the columns share the
  text column equally. Given, there is one per column, either `cm`/`mm`/`pt`/`%` or `*` (the `*` columns share the
  rest), and the fixed widths add up to at most the 16 cm text column. `anchor=` and `numbered=False` need the
  `Tabelle:` line; `heading=` and `note=` (a title above, a note below) work on every table type.
  Tables with `type='pictures'` or `type='layout'` have no `Tabelle:` line. An HTML table takes only the tags of
  COMMANDS.md (no `<u>`, no table in a cell, no text outside a cell); on a cell `vertical` is `up`/`down`, `align`
  `left`/`center`/`right`, `valign` `top`/`middle`/`bottom`, `bgcolor` `#RRGGBB`, `indent` a length in
  `cm`/`mm`/`pt`, `solution` has no value; `height` on a `<tr>` is a length in `cm`/`mm`/`pt`. `overlay=` names an existing file (relative to the calling file);
  `overlay_width=` and `overlay_height=` are lengths in `cm`/`mm`/`pt` and need `overlay=`. The same for
  `image(overlay=…)`, plus `overlay_x=`/`overlay_y=` (lengths, negative allowed); an image overlay is not possible
  with `wrap`, and in a table cell only for a picture alone on its line of the cell.
- **Pictures.** Paths are relative to the calling file (a leading `/` means relative to the manifest folder) and
  the file must exist. `scale` cannot be combined with `width`/`height`. `numbered`/`anchor` only work with
  `title`. In a table cell, `wrap`/`title` are not allowed, except `title` inside `type='layout'`.
- **Names.** An anchor name or citation key is a letter followed by letters, digits, `-` or `_`, at most 40
  characters, and is unique across the whole document. Follow the demo's prefixes: `kap_`, `abb_`, `tab_`.
- **uuids.** `uuid=` / `uuid()` are optional and identify a block in Word. The Word imports write them. **Keep
  existing uuids exactly where they are**, because they connect later Word edits back to the Markdown. Never
  invent a uuid by hand or copy one. Each must be a version-4 UUID and unique per document. Don't add new ones
  unless asked. When fixing a duplicate or an invalid uuid, give the copy a fresh one:
  `python3 -c "import uuid; print(uuid.uuid4())"`.
- **Showing a command as text.** Jinja also runs calls inside code fences and code spans. To show a call
  literally, wrap it in `{% raw %}` … `{% endraw %}`, as the demo does.
- **Manifest.** It holds only calls, one per line, plus `{# … #}` comments. `document()`, `logo()`, `watermark()`
  and `bibliography()` appear at most once. Each chapter file must appear in a `chapter()` call, otherwise it is not
  part of the document; the checker warns about such orphans. `document()` needs `language=`, the language the
  document is written in: `'de'`, `'fr'`, `'it'` or `'en'` (by name only; without it the render step stops).
  `{{ document('Titel', state='development', language='de') }}` while the document is being written: chapters, the Glossar, the bibliography and the Stichwortverzeichnis may be
  commented out (`{# {{ chapter(…) }} #}`) to build only the chapter being edited, and a reference whose target is
  then missing is only a warning: a `ref()` without its anchor (the Word document shows `??`), a `cite()` without
  `bibliography()` or entry (`[?]`), an `index()` without `keyword_index()`, a `glossar()` commented out (its terms
  are not linked). The same holds in the states `'outline'`, `'review'` and
  `'editing'`; with `state='proof'` or `state='production'` (the default) each is an error. `type` says what kind of content the
  document holds: `'subject_knowledge'` (default, Fachwissen), `'self_check'`, `'activation_task'`, `'task'`,
  `'exercise'`, `'exam'`, `'assignment_template'` or `'author_assignment'`; `year=` the futuremem years it is valid
  for, as `link_leo(year=)` writes them (not used yet). The former `title()` no longer exists. A `subchapter()` stands
  right after its `chapter()` or another `subchapter()`; commenting out the `chapter()` line leaves out its
  subchapters too (they are never appended to the chapter before it).

## Starting a new document

Mirror `<skill>/assets/demo_starter/`: create a document folder (in an author project
`content/2_md_content/<name>/`) with `_main_.md`, `cover.md` (and `impressum.md` if the cover has a picture), one
file per chapter (`_1_….md`, `_2_….md`; a large one split with `subchapter()`), an `images/` folder, and
`glossar.md`/`quellen.md` if they are needed. Start from a copy of the demo's `_main_.md` and remove the entries you
don't need, and set its title and `language=`; while the document is being written use
`document(…, state='development', language=…)`. Don't copy whole demo chapters:
they carry the demo's uuids, and a copied uuid connects the new document to the wrong Word blocks. Then run the
checker on the new folder.
