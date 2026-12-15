#!/usr/bin/env python3
"""Calibrate the viva-commands checker against the converter's real render step.

    python3 scripts/calibrate.py [case …]   all cases, or only the named ones (from the skill folder)

Each case puts one snippet into a temporary copy of the demo document (as an extra chapter, or edits the manifest
or another file) and records whether md_render fails and what level the checker gives it. A line starting with
`!!` is a mismatch: the checker should say `error` exactly when the render step fails. Run it after the converter
changed. The converter checkout: $VIVA_CONVERTER, default ~/viva-publisher-converter (run with `uv run --project`).

The copy's manifest is first brought into the form the cases name (build): its calls without uuid=, the document in
state='production'; the pictures the snippets name, images/bauteil.png and images/bauteil.svg, are copies of the
demo's first ones. The checker's findings on the demo itself (the case ok_baseline) are left out of every case.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]   # the viva-commands skill folder
DEMO = SKILL / 'assets/demo_starter'
CHECKER = SKILL / 'scripts/check_commands.py'
CONVERTER = Path(os.environ.get('VIVA_CONVERTER', Path.home() / 'viva-publisher-converter'))
U = lambda: str(uuid.uuid4())  # noqa: E731
DUP = 'c554c85c-8452-4021-84a0-0100423e7444'   # used in the demo's chapter 1
LO = "{% call learning_objectives() %}\n| LZ_1 | Sie können es. |\n{% endcall %}"
KEY = '51620B64-F785-4D0C-B5B3-EEFF051576CA'   # a key of futuremem (link_leo(), link_fm())
FM = lambda body: "## Abschnitt\n{% call link_fm() %}\n" + body + "\n{% endcall %}"  # noqa: E731

CASES = {
    # name: snippet for the extra chapter (or (target, function) for other files)
    'ok_baseline': 'Ein Absatz.',
    'ok_heading_anchor_uuid': f"## Abschnitt {{{{ anchor('abs_x') }}}} {{{{ uuid('{U()}') }}}}",
    'ok_layout_cell_title': "{% call table('8cm', '8cm', type='layout') %}\n| Text | {{ image('images/bauteil.png', width='7cm', title='T') }} |\n{% endcall %}",
    'ok_table_then_caption': "{{ table('4cm', '*') }}\nTabelle: Titel\n| a | b |\n| --- | --- |\n| 1 | 2 |",
    'index_alone': "{{ index('Motor') }}\nMotor dreht.",
    'uuid_before_anchor': f"## Abschnitt {{{{ uuid('{U()}') }}}} {{{{ anchor('abs_y') }}}}",
    'heading_text_after_uuid': f"## Abschnitt {{{{ uuid('{U()}') }}}} mehr",
    'caption_blank_before_table': "Tabelle: Titel\n\n| a | b |\n| --- | --- |\n| 1 | 2 |",
    'caption_then_table_cmd': "Tabelle: Titel\n{{ table('4cm', '*') }}\n| a | b |\n| --- | --- |\n| 1 | 2 |",
    'caption_empty': "Tabelle:\n| a | b |",
    'image_inline': "Text {{ image('images/bauteil.png') }} inline.",
    'note_blank_line': "{{ note() }}\n\nText.",
    'note_eof': "{{ note() }}",
    'frame_before_heading': "{{ frame() }}\n## Titel",
    'widths_over_16': "{{ table('10cm', '10cm') }}\n| a | b |",
    'widths_count': "{{ table('4cm', '4cm') }}\n| a | b | c |",
    'widths_count_html': "{{ table('4cm', '4cm') }}\n<table>\n<tr><td>a</td><td>b</td><td>c</td></tr>\n</table>",
    'widths_bad_unit': "{{ table('4in', '*') }}\n| a | b |",
    'table_nothing_after': "{{ table('4cm', '*') }}\n\nText.",
    'lo_widths_count': "{% call learning_objectives('2cm', '2cm', '2cm') %}\n| LZ_1 | Sie können es. |\n{% endcall %}",
    'lo_with_caption': "{{ learning_objectives() }}\nTabelle: X\n| LZ_1 | Sie können es. |",
    'uuid_v1': "Absatz. {{ uuid('e4eaaaf2-d142-11d4-a3c4-9c2e5e2e7d10') }}",
    'uuid_dup': f"Absatz. {{{{ uuid('{DUP}') }}}}",
    'uuid_alone': f"Absatz.\n\n{{{{ uuid('{U()}') }}}}",
    'uuid_before_text': f"{{{{ uuid('{U()}') }}}} Absatz.",
    'uuid_in_cell': f"| a {{{{ uuid('{U()}') }}}} | b |",
    'uuid_twice': f"Absatz. {{{{ uuid('{U()}') }}}} {{{{ uuid('{U()}') }}}}",
    'uuid_text_after_para': f"Absatz. {{{{ uuid('{U()}') }}}} mehr Text.",
    'uuid_arg_bad': "{{ page_break(uuid='abc') }}",
    'anchor_dup': "## X {{ anchor('ueberschriften') }}",
    'anchor_in_para': "Absatz {{ anchor('abs_z') }}.",
    'anchor_bad_name': "## X {{ anchor('1abc') }}",
    'ref_missing': "Siehe {{ ref('gibtsnicht') }}.",
    'ref_bad_show': "Siehe {{ ref('ueberschriften', 'nummer') }}.",
    'cite_missing': "Text {{ cite('gibtsnicht') }}.",
    'image_missing': "{{ image('images/fehlt.png') }}",
    'image_scale_width': "{{ image('images/bauteil.png', width='5cm', scale='50%') }}",
    'image_wrap_center': "{{ image('images/bauteil.png', wrap=True, align='center') }}",
    'image_numbered_no_title': "{{ image('images/bauteil.png', numbered=False) }}",
    'image_anchor_no_title': "{{ image('images/bauteil.png', anchor='abb_q') }}",
    'image_rotate_45': "{{ image('images/bauteil.png', rotate=45) }}",
    'image_crop_bad': "{{ image('images/bauteil.png', crop='a b') }}",
    'image_width_bad': "{{ image('images/bauteil.png', width='5') }}",
    'image_title_normal_cell': "| a | {{ image('images/bauteil.png', title='T') }} |",
    'image_wrap_cell': "| a | {{ image('images/bauteil.png', wrap=True) }} |",
    'md_image_missing': "![x](images/fehlt.png)",
    'color_name': "Text {{ color('rot', 'red') }}.",
    'color_empty': "Text {{ color('') }}.",
    'link_no_scheme': "Text {{ link('www.example.org') }}.",
    'link_empty_text': "Text {{ link('https://example.org', '') }}.",
    'grid_zero': "{{ grid(n_width=0) }}",
    'grid_inline': "Text {{ grid() }}",
    'qr_inline': "Text {{ qr_code('x') }}",
    'qr_bad_size': "{{ qr_code('x', size='2') }}",
    'label_offset_y_no_note': "{{ label('Hinweis', icon='bell', offset_y='50%') }}\n\nText.",
    'label_unknown_icon': "{{ label('Hinweis', icon='glocke') }}",
    'label_empty': "{{ label('') }}",
    'list_expr': "{{ list() }}\n- a",
    'list_with_para': "{% call list() %}\n- a\n- b\n\nAbsatz.\n{% endcall %}",
    'note_call_heading': "{% call note() %}\n## Titel\n{% endcall %}",
    'note_call_empty': "{% call note() %}\n{% endcall %}",
    'note_call_image': "{% call note() %}\nText.\n\n{{ image('images/bauteil.png') }}\n{% endcall %}",
    'frame_thick': "{{ frame(thickness='10pt') }}\nText.",
    'frame_color_bad': "{{ frame(color='blue') }}\nText.",
    'endcall_inline': "{% call note() %}\nText {% endcall %}",
    'endcall_missing': "{% call note() %}\nText.",
    'table_layout_caption': "{% call table('4cm', '*', type='layout') %}\nTabelle: T\n| x | y |\n{% endcall %}",
    'table_anchor_no_caption': "{% call table('4cm', '*', anchor='tab_q') %}\n| a | b |\n{% endcall %}",
    'table_overlay_missing': "{% call table('4cm', '*', overlay='images/fehlt.svg') %}\n| a | b |\n{% endcall %}",
    'ok_image_overlay': "{{ image('images/bauteil.png', width='8cm', overlay='images/bauteil.svg', overlay_width='8cm', "
                        "overlay_height='6cm', overlay_x='-0,5cm', overlay_y='-1cm') }}",
    'image_overlay_missing': "{{ image('images/bauteil.png', overlay='images/fehlt.svg') }}",
    'image_overlay_width_alone': "{{ image('images/bauteil.png', overlay_width='3cm') }}",
    'image_overlay_x_bad': "{{ image('images/bauteil.png', overlay='images/bauteil.svg', overlay_x='5%') }}",
    'image_overlay_wrap': "{{ image('images/bauteil.png', overlay='images/bauteil.svg', wrap=True, align='left') }}",
    'ok_image_overlay_in_cell': "| a | b |\n| --- | --- |\n| x | {{ image('images/bauteil.png', overlay='images/bauteil.svg') }} |",
    'ok_image_overlay_in_html_cell': "<table>\n  <tr><td>x</td><td>{{ image('images/bauteil.png', overlay='images/bauteil.svg') }}</td></tr>\n</table>",
    'ok_image_overlay_in_cell_comment': "<table>\n  <tr><td>x</td><td>{{ image('images/bauteil.png', overlay='images/bauteil.svg') }}"
                                        "<!-- Autorenkommentar: Bild.jpg --></td></tr>\n</table>",
    'ok_sup_sub_in_html_cell': "<table>\n  <tr><td>H<sub>2</sub>O</td><td>m<sup>**2**</sup></td></tr>\n</table>",
    'sup_outside_of_a_cell': "<table>\n  <tr><sup>2</sup><td>a</td></tr>\n</table>",
    'image_overlay_in_cell_beside_text': "| a | b |\n| --- | --- |\n| x | Bild: {{ image('images/bauteil.png', overlay='images/bauteil.svg') }} |",
    'table_overlay_height_bad': "{% call table('4cm', '*', overlay='images/bauteil.png', overlay_height='hoch') %}\n"
                                "| a | b |\n{% endcall %}",
    'table_overlay_height_alone': "{% call table('4cm', '*', overlay_height='3cm') %}\n| a | b |\n{% endcall %}",
    'ok_table_overlay': "{% call table('4cm', '*', overlay='images/bauteil.png', overlay_height='3,5cm') %}\n"
                        "| a | b |\n{% endcall %}",
    'ok_image_heading_note': "{{ image('images/bauteil.png', title='Bauteil', heading='Motor M1', note='Quelle: X') }}",
    'ok_table_heading_note': "{% call table('4cm', '*', heading='Zum Thema', note='* Gewichtung') %}\nTabelle: Titel\n"
                             "| a | b |\n| --- | --- |\n| 1 | 2 |\n{% endcall %}",
    'err_image_heading_in_cell': "| a | b |\n| --- | --- |\n| x | {{ image('images/bauteil.png', heading='H') }} |",
    'err_table_note_blank': "{% call table('4cm', '*', note='') %}\n| a | b |\n{% endcall %}",
    'table_type_bad': "{% call table('4cm', '*', type='bilder') %}\n| a | b |\n{% endcall %}",
    'table_call_extra_text': "{% call table('4cm', '*') %}\n| a | b |\n\nText.\n{% endcall %}",
    'html_colspan_bad': "<table>\n<tr><td colspan=\"x\">a</td></tr>\n</table>",
    'html_unclosed': "<table>\n<tr><td>a</td></tr>",
    'ok_html_cell_looks': "<table>\n<tr height=\"4cm\"><td vertical valign=\"bottom\">a</td><td vertical=\"down\">b</td></tr>\n"
                          "<tr height=\"1,5cm\"><td align=\"CENTER\" valign=\"center\">c</td><td solution>X</td></tr>\n</table>",
    'html_vertical_bad': "<table>\n<tr><td vertical=\"sideways\">a</td></tr>\n</table>",
    'html_align_bad': "<table>\n<tr><td align=\"justify\">a</td></tr>\n</table>",
    'html_valign_bad': "<table>\n<tr><td valign=\"baseline\">a</td></tr>\n</table>",
    'html_solution_value': "<table>\n<tr><td solution=\"ja\">X</td></tr>\n</table>",
    'ok_html_cell_bgcolor': "<table>\n<tr><th bgcolor=\"#A6D4DC\">a</th><td bgcolor=\" #ff7f7f \" solution>X</td></tr>\n</table>",
    'html_bgcolor_name': "<table>\n<tr><td bgcolor=\"red\">a</td></tr>\n</table>",
    'ok_html_cell_indent': "<table>\n<tr><td>a</td><td indent=\"1,25 cm\">b</td></tr>\n</table>",
    'html_indent_percent': "<table>\n<tr><td indent=\"5%\">a</td></tr>\n</table>",
    'html_bgcolor_no_hash': "<table>\n<tr><td bgcolor=\"A6D4DC\">a</td></tr>\n</table>",
    'html_height_bad': "<table>\n<tr height=\"3\"><td>a</td></tr>\n</table>",
    'html_height_percent': "<table>\n<tr height=\"50%\"><td>a</td></tr>\n</table>",
    'html_tag_bad': "<table>\n<tr><td><u>a</u></td></tr>\n</table>",
    'html_table_in_cell': "<table>\n<tr><td><table><tr><td>a</td></tr></table></td></tr>\n</table>",
    'html_text_outside': "<table>\nText\n<tr><td>a</td></tr>\n</table>",
    'html_turned_row_no_height': "<table>\n<tr><td>a</td><td>b</td></tr>\n"
                                 "<tr><td vertical>Kriterium</td><td vertical>Kosten</td></tr>\n</table>",
    'ok_raw_then_uuid': f"{{% raw %}}{{{{ image('x.png') }}}}{{% endraw %}} {{{{ uuid('{U()}') }}}}",
    'html_cell_line_plus': "<table>\n<tr><td>Legende<br>+ ja<br>\\- nein</td></tr>\n</table>",
    'link_leo_outside': "{{ link_leo('51620B64-F785-4D0C-B5B3-EEFF051576CA') }}",
    'link_leo_not_first_cell': "{% call learning_objectives() %}\n| LZ_1 | Text {{ link_leo('51620B64-F785-4D0C-B5B3-EEFF051576CA') }} |\n{% endcall %}",
    'link_leo_bad_key': "{% call learning_objectives() %}\n| LZ_1 {{ link_leo('abc') }} | Text |\n{% endcall %}",
    'ok_link_leo_heading': "## Abschnitt {{ link_leo('51620B64-F785-4D0C-B5B3-EEFF051576CA') }} {{ anchor('abs_leo') }}",
    'ok_link_leo_paragraph': "Ein Absatz. {{ link_leo('51620B64-F785-4D0C-B5B3-EEFF051576CA') }}",
    'ok_link_leo_year_list': f"Ein Absatz. {{{{ link_leo('{KEY}', year=[26, 27]) }}}}",
    'ok_link_leo_year_range': f"Ein Absatz. {{{{ link_leo('{KEY}', year='26-28') }}}}",
    'link_leo_year_bad': f"Ein Absatz. {{{{ link_leo('{KEY}', year='=>26') }}}}",
    'link_leo_year_twice': f"Ein Absatz. {{{{ link_leo('{KEY}', year=[26, 26]) }}}}",
    'link_leo_year_four_digits': f"Ein Absatz. {{{{ link_leo('{KEY}', year=2026) }}}}",
    'ok_link_fm': FM(f'{{"uuid": "{U()}", "pk_lze2bpl": {{"26": ["{KEY}"], "27": ["{KEY}"]}}}}'),
    'ok_link_fm_without_uuid': FM(f'{{\n  "pk_lze2bpl": {{\n    "27": ["{KEY}"]\n  }}\n}}'),
    'link_fm_after_blank': FM(f'{{"pk_lze2bpl": {{"26": ["{KEY}"]}}}}').replace('\n', '\n\n', 1),
    'link_fm_after_paragraph': FM(f'{{"pk_lze2bpl": {{"26": ["{KEY}"]}}}}').replace('## Abschnitt', 'Ein Absatz.'),
    'link_fm_expr': "## Abschnitt\n{{ link_fm() }}",
    'link_fm_args': f"## Abschnitt\n{{% call link_fm(uuid='{U()}') %}}\n{{}}\n{{% endcall %}}",
    'link_fm_not_json': FM(f'{{"pk_lze2bpl": {{"26": ["{KEY}"]}},}}'),
    'link_fm_no_object': FM(f'["{KEY}"]'),
    'link_fm_unknown_field': FM(f'{{"pk_lze2bpl": {{"26": ["{KEY}"]}}, "years": 2}}'),
    'link_fm_uuid_v1': FM(f'{{"uuid": "6ba7b810-9dad-11d1-80b4-00c04fd430c8", "pk_lze2bpl": {{"26": ["{KEY}"]}}}}'),
    'link_fm_no_years': FM('{"pk_lze2bpl": {}}'),
    'ok_link_fm_year_28': FM(f'{{"pk_lze2bpl": {{"28": ["{KEY}"]}}}}'),   # a year futuremem does not have yet
    'ok_link_fm_years_forms': FM(f'{{"pk_lze2bpl": {{"all": ["{KEY}"], "[26, 27]": ["{KEY}"], "[26,28]": ["{KEY}"], '
                                 f'">=26": ["{KEY}"], "<27": ["{KEY}"], "26-28": ["{KEY}"]}}}}'),
    'ok_link_fm_years_none_former': FM(f'{{"pk_lze2bpl": {{"None": ["{KEY}"]}}}}'),  # every year, the former text
    'link_fm_years_all_and_none': FM(f'{{"pk_lze2bpl": {{"all": ["{KEY}"], "None": ["{KEY}"]}}}}'),
    'link_fm_year_2026': FM(f'{{"pk_lze2bpl": {{"2026": ["{KEY}"]}}}}'),
    'link_fm_years_space': FM(f'{{"pk_lze2bpl": {{"[ 26]": ["{KEY}"]}}}}'),
    'link_fm_years_reversed_op': FM(f'{{"pk_lze2bpl": {{"=>26": ["{KEY}"]}}}}'),
    'link_fm_range_backwards': FM(f'{{"pk_lze2bpl": {{"28-26": ["{KEY}"]}}}}'),
    'link_fm_list_year_twice': FM(f'{{"pk_lze2bpl": {{"[26, 26]": ["{KEY}"]}}}}'),
    'link_fm_same_years': FM(f'{{"pk_lze2bpl": {{"[26,27]": ["{KEY}"], "[26, 27]": ["{KEY}"]}}}}'),
    'link_fm_no_keys': FM('{"pk_lze2bpl": {"26": []}}'),
    'link_fm_key_twice': FM(f'{{"pk_lze2bpl": {{"26": ["{KEY}", "{KEY}"]}}}}'),
    'link_fm_command_in_body': FM(f"{{{{ uuid('{U()}') }}}}"),
    # on line 7, where a table row of an earlier demo chapter is: that table must not claim the line of this file
    'ok_link_leo_paragraph_line_of_a_table': "Ein Absatz.\n\nNoch einer.\n\nEin Absatz. {{ link_leo('51620B64-F785-4D0C-B5B3-EEFF051576CA') }}",
    'link_leo_list_item': "- Punkt {{ link_leo('51620B64-F785-4D0C-B5B3-EEFF051576CA') }}",
    'link_lo_former': "{% call learning_objectives() %}\n| LZ_1 {{ link_lo('51620B64-F785-4D0C-B5B3-EEFF051576CA') }} | Text |\n{% endcall %}",
    'content_outside_cell': f"{{% call content(uuid='{U()}') %}}Text{{% endcall %}}",
    'content_expr': f"| a | {{{{ content(uuid='{U()}') }}}} |",
    'index_colon': "Ein {{ index('a:b') }}Wort.",
    'index_empty': "Ein {{ index('') }}Wort.",
    'unknown_cmd': "{{ unbekannt() }}",
    'unknown_arg': "{{ page_break(foo=1) }}",
    'too_many_pos': "Text {{ footnote('a', 'b') }}.",
    'missing_required': "Text {{ footnote() }}.",
    'quote_error': "Text {{ footnote('it's') }}.",
    'manifest_cmd_in_chapter': "{{ keyword_index() }}",
    'formula_align_inline': "Text {{ formula('a', align='center') }} mehr.",
    'formula_bad_align': "{{ formula('a', align='mitte') }}",
    'formula_bad_latex': "{{ formula('\\frac{a}') }}",
    'formula_xi': "Text {{ formula('\\xi + \\underline{x}') }}.",
    'call_in_code_fence': "```markdown\n{{ image('images/fehlt.png') }}\n```",
    'callout_unknown': "> [!FOO] Titel\n> Text",
    'jinja_if': "{% if true %}Text{% endif %}",
    'jinja_var': "Text {{ foo }}.",
    'placeholder': "((fehlt.png))",
    'chapter_two_h1': "# Zweiter Titel",
    # other files: (file, mode, text) — mode 'append' or 'replace:<old>'; a list of them: each in turn
    'man_chapter_only_cmd': ('_main_.md', 'append', "{{ note() }}"),
    'man_text_line': ('_main_.md', 'append', "Ein Satz."),
    'man_document_twice': ('_main_.md', 'append', "{{ document('Nochmal', language='de') }}"),
    'man_title_removed': ('_main_.md', 'append', "{{ title('Alt') }}"),
    'man_document_bad_state': ('_main_.md', 'replace:state=\'production\'', "state='entwurf'"),
    'man_document_bad_type': ('_main_.md', "replace:type='subject_knowledge'", "type='theory'"),
    'man_document_type_positional': ('_main_.md', "replace:state='production', type='subject_knowledge'", "'production', 'exam'"),
    'man_document_no_language': ('_main_.md', "replace:, language='de'", ""),
    'man_document_bad_language': ('_main_.md', "replace:language='de'", "language='ch'"),
    'man_document_language_positional': ('_main_.md', "replace:state='production', type='subject_knowledge', language='de'",
                                         "'production', 'subject_knowledge', 'de'"),
    'ok_man_document_language_fr': ('_main_.md', "replace:language='de'", "language='fr'"),
    'ok_man_document_year': ('_main_.md', "replace:type='subject_knowledge'", "type='subject_knowledge', year='>=26'"),
    'man_document_year_bad': ('_main_.md', "replace:type='subject_knowledge'",
                              "type='subject_knowledge', year=[26, 26]"),
    'ref_missing_production': ('_1_text_und_struktur.md', 'append', "\nSiehe {{ ref('weg') }}."),
    'ref_missing_development': [('_main_.md', "replace:state='production'", "state='development'"),
                                ('_1_text_und_struktur.md', 'append', "\nSiehe {{ ref('weg') }}.")],
    'sub_h1': ('_3_2_bilder_in_tabellen.md', 'append', "\n# Neues Kapitel"),
    'sub_not_after_chapter': ('_main_.md', "replace:{{ subchapter('_3_2_bilder_in_tabellen.md') }}", "{{ page_break() }}\n{{ subchapter('_3_2_bilder_in_tabellen.md') }}"),
    'sub_twice': ('_main_.md', "replace:{{ subchapter('_3_2_bilder_in_tabellen.md') }}", "{{ subchapter('_3_2_bilder_in_tabellen.md') }}\n{{ subchapter('_3_1_html_tabellen.md') }}"),
    'sub_commented_out': ('_main_.md', "replace:{{ subchapter('_3_2_bilder_in_tabellen.md') }}", "{# {{ subchapter('_3_2_bilder_in_tabellen.md') }} #}"),
    'sub_chapter_commented_production': ('_main_.md', "replace:{{ chapter('_3_0_tabellen.md', image='images/3_tabellen/chapter_image.png') }}", "{# {{ chapter('_3_0_tabellen.md', image='images/3_tabellen/chapter_image.png') }} #}"),
    'sub_chapter_commented_development': [('_main_.md', "replace:state='production'", "state='development'"),
                                          ('_main_.md', "replace:{{ chapter('_3_0_tabellen.md', image='images/3_tabellen/chapter_image.png') }}", "{# {{ chapter('_3_0_tabellen.md', image='images/3_tabellen/chapter_image.png') }} #}")],
    'man_bibliography_commented_production': ('_main_.md', "replace:{{ bibliography('quellen.md') }}", "{# {{ bibliography('quellen.md') }} #}"),
    'man_bibliography_commented_development': [('_main_.md', "replace:state='production'", "state='development'"),
                                        ('_main_.md', "replace:{{ bibliography('quellen.md') }}", "{# {{ bibliography('quellen.md') }} #}")],
    'man_keyword_index_commented_production': ('_main_.md', "replace:{{ keyword_index() }}", "{# {{ keyword_index() }} #}"),
    'man_keyword_index_commented_development': [('_main_.md', "replace:state='production'", "state='development'"),
                                        ('_main_.md', "replace:{{ keyword_index() }}", "{# {{ keyword_index() }} #}")],
    'man_glossar_commented_production': ('_main_.md', "replace:{{ glossar('glossar.md') }}", "{# {{ glossar('glossar.md') }} #}"),
    'man_glossar_commented_development': [('_main_.md', "replace:state='production'", "state='development'"),
                                        ('_main_.md', "replace:{{ glossar('glossar.md') }}", "{# {{ glossar('glossar.md') }} #}")],
    'man_toc_twice': ('_main_.md', 'append', "{{ table_of_contents() }}"),
    'man_page_break_text': ('_main_.md', 'append', "{{ page_break() }} x"),
    'man_call_form': ('_main_.md', 'append', "{% call note() %}\n{% endcall %}"),
    'man_missing_chapter': ('_main_.md', 'append', "{{ chapter('fehlt.md') }}"),
    'man_imprint_top_range': ('_main_.md', 'replace:{{ imprint() }}', "{{ imprint(top='300mm') }}"),
    'man_logo_bad': ('_main_.md', 'append', "{{ logo('a b') }}"),
    'man_watermark_color': ('_main_.md', 'replace:{{ watermark(\'MUSTER\') }}', "{{ watermark('MUSTER', color='grau') }}"),
    'cover_image_with_imprint': ('cover.md', 'append', "\n#### Impressum\nTitel: X"),
    'glossar_no_colon': ('glossar.md', 'append', "Ein Begriff ohne Doppelpunkt"),
    'sources_dup_key': ('quellen.md', 'append', "jinja: Doppelt."),
    'sources_bad_key': ('quellen.md', 'append', "1abc: Eintrag."),
}


def build(tmp: Path, case):
    """The copy of the demo for a case (see the module): a snippet as the chapter _9_test.md after the last chapter
    (and its subchapters), or the edits of other files."""
    doc = tmp / 'content' / 'demo_starter'
    shutil.copytree(DEMO, doc)
    images = doc / 'images'
    for suffix in ('png', 'svg'):
        if not (images / f'bauteil.{suffix}').is_file():
            shutil.copy(min(images.rglob(f'*.{suffix}')), images / f'bauteil.{suffix}')
    man = doc / '_main_.md'
    s = re.sub(r",? ?uuid='[0-9a-f-]+'", '', man.read_text(encoding='utf-8'))
    man.write_text(s.replace("state='development'", "state='production'"), encoding='utf-8')
    if isinstance(case, str):
        (doc / '_9_test.md').write_text("# Test {{ anchor('kap_test9') }}\n\n" + case + "\n", encoding='utf-8')
        lines = man.read_text(encoding='utf-8').split('\n')
        last = max(i for i, ln in enumerate(lines) if re.match(r"\{\{ (sub)?chapter\(", ln))
        lines.insert(last + 1, "{{ chapter('_9_test.md') }}")
        man.write_text('\n'.join(lines), encoding='utf-8')
    else:
        for f, mode, text in case if isinstance(case, list) else [case]:
            p = doc / f
            s = p.read_text()
            if mode == 'append':
                s = s.rstrip('\n') + '\n' + text + '\n'
            else:
                old = mode.split(':', 1)[1]
                assert old in s, (f, old)
                s = s.replace(old, text)
            p.write_text(s)
    return doc


def run(name, case):
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        doc = build(tmp, case)
        r = subprocess.run(['uv', 'run', '--project', str(CONVERTER), '--no-sync', 'python', '-m',
                            'viva_publisher_converter.md_render', '--document', 'demo_starter'],
                           cwd=tmp, capture_output=True, text=True, env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        real = 'FAIL' if r.returncode else 'pass'
        real_msg = ' | '.join(ln for ln in r.stderr.splitlines() if ln.strip())[-300:]
        c = subprocess.run([sys.executable, '-B', str(CHECKER), '.'], cwd=doc, capture_output=True, text=True)
        lines = [ln for ln in c.stdout.splitlines() if ': ' in ln and not ln.startswith('--')]
        if name != 'ok_baseline':   # the demo's own findings
            lines = [ln for ln in lines if ln not in KNOWN]
        level = 'error' if any(': error: ' in ln for ln in lines) else 'warning' if any(': warning: ' in ln for ln in lines) else 'ok'
        return real, real_msg, level, lines


KNOWN: set[str] = set()   # the checker's findings on the demo (ok_baseline)


def main():
    only = sys.argv[1:]
    KNOWN.update(run('ok_baseline', CASES['ok_baseline'])[3])
    mismatches = total = 0
    for name, case in CASES.items():
        if only and name not in only:
            continue
        real, msg, level, lines = run(name, case)
        total += 1
        agree = (real == 'FAIL') == (level == 'error')
        mismatches += not agree
        flag = '  ' if agree else '!!'
        print(f"{flag} {name:28} real={real:4} checker={level:7} {('| ' + msg[-140:]) if real == 'FAIL' else ''}")
        if not agree:
            for ln in lines[:3]:
                print(f"       checker: {ln[-150:]}")
    print(f'-- {total - mismatches} of {total} cases agree with the render step')


if __name__ == '__main__':
    main()
