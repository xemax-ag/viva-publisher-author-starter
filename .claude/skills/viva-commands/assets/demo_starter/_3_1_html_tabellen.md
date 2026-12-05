## Ein Kapitel in mehreren Dateien {{ uuid('a0d6ca1c-3dcf-4552-bf3e-26596caa6f8f') }}

Ab hier steht dieses Kapitel in eigenen Dateien, \_3_1_html_tabellen.md und \_3_2_bilder_in_tabellen.md: Ein grosses Kapitel lässt sich so auf mehrere Dateien verteilen. Im Manifest steht jede mit subchapter() direkt nach ihrem Kapitel oder einem anderen subchapter(), im Ordner der Kapiteldatei. Das Rendern hängt sie in dieser Reihenfolge an ihr Kapitel an: Word zeigt ein einziges Kapitel, seine Abschnitte weiter nummeriert. Eine solche Datei hat keine Überschrift #, ihre Überschriften beginnen bei ##. {{ uuid('48e44397-bc72-485d-9503-c46e5e00a203') }}

{% raw %}{{ document('Demo Starter', state='development', language='de') }}{% endraw %}<br>…<br>{% raw %}{{ chapter('_3_0_tabellen.md', image='images/3_tabellen/chapter_image.png') }}{% endraw %}<br>{% raw %}{{ subchapter('_3_1_html_tabellen.md') }}{% endraw %}<br>{% raw %}{# {{ subchapter('_3_2_bilder_in_tabellen.md') }} #}{% endraw %} {{ uuid('4c6b4a07-6970-4544-8619-bf6895d56b78') }}

Solange das Dokument entsteht, steht im Manifest document(…, state='development'). Dann lassen sich Kapitel und ihre Teile auskommentieren wie oben, ebenso Glossar, Quellenverzeichnis und Stichwortverzeichnis, und erstellt wird nur, woran man gerade arbeitet; ein auskommentiertes Kapitel nimmt seine Teile mit. Verweise auf Ausgelassenes meldet das Rendern, das Dokument entsteht trotzdem: Ein ref() ohne seinen Anker zeigt ??, ein cite() ohne bibliography() oder ohne Eintrag [?]; ohne keyword_index() fehlt das Stichwortverzeichnis, und ist glossar() auskommentiert, das Glossar mit den Verweisen auf seine Begriffe. Das fertige Dokument hat state='production', die Vorgabe: Dann bricht jeder dieser Verweise ohne Ziel das Erstellen ab. {{ uuid('654e38bc-8b07-44d8-b3c5-aa39d40f82b0') }}

## HTML-Tabelle mit verbundenen Zellen {{ uuid('a5e89261-7d62-491c-89de-217258dcb059') }}

colspan verbindet Zellen nebeneinander, rowspan untereinander. Die Zeilen in <thead> sind Kopfzeilen. In einer Zelle stehen Text mit Markdown, Listen nach \<br>, Formeln und Bilder: {{ uuid('b1ed030e-a298-40cd-b654-b99be2f8017c') }}

{% call table('2.4cm', '2.4cm', '2.4cm', '8.8cm', anchor='bildformate_im_vergleich', uuid='3be00c64-c180-4390-b735-ce12f7930002') %}
Tabelle: Bildformate im Vergleich
<table>
  <thead>
    <tr>
      <th rowspan="2">Format</th>
      <th colspan="2">Eigenschaften</th>
      <th rowspan="2">Geeignet für</th>
    </tr>
    <tr>
      <th>Vektor</th>
      <th>Transparenz</th>
    </tr>
  </thead>
  <tr>
    <td>**SVG**</td>
    <td>ja</td>
    <td>ja</td>
    <td>Geeignet für:<br>- Diagramme<br>- technische Zeichnungen<br>{{ image('images/3_tabellen/01.png', width='5.0cm', alt_text=None, uuid='c6869d52-c13e-4026-b5c0-e157baa408e1') }}</td>
  </tr>
  <tr>
    <td>**PNG**</td>
    <td>nein</td>
    <td>ja</td>
    <td>Bildschirmfotos und Raster mit mindestens 150 dpi, also {{ formula('\frac{1800\text{ px}}{300\text{ dpi}} = 6\text{ in}', uuid='9125d493-013c-47d9-9086-285c74372a22') }}</td>
  </tr>
  <tr>
    <td>**JPG**</td>
    <td colspan="2">*weder noch*</td>
    <td>Fotos</td>
  </tr>
</table>
{% endcall %}

{% raw %}{% call table('2.4cm', '2.4cm', '2.4cm', '\*', anchor='tab_bildformate') %}{% endraw %}<br>Tabelle: Bildformate im Vergleich<br><table><br> <thead><br> <tr><th rowspan="2">Format</th><th colspan="2">Eigenschaften</th><th rowspan="2">Geeignet für</th></tr><br> <tr><th>Vektor</th><th>Transparenz</th></tr><br> </thead><br> <tbody><br> <tr><td><strong>SVG</strong></td><td>ja</td><td>ja</td><br> <td>Geeignet für:<br>- Diagramme<br>{% raw %}{{ image('images/workflow.svg', width='5cm') }}{% endraw %}</td></tr><br> <tr><td><strong>JPG</strong></td><td colspan="2"><em>weder noch</em></td><td>Fotos</td></tr><br> </tbody><br></table><br>{% raw %}{% endcall %}{% endraw %} {{ uuid('4a41707c-63a9-4b21-b411-bd9e9e1de009') }}

#### Ausrichtung, gedrehter Text und Lösungen in Zellen {{ uuid('18c02dcd-c5ad-4272-9ebc-20a65260a8c5') }}

Die Ausrichtung in der Zelle und gedrehter Text bleiben erhalten; die erste Zeile ist eine Kopfzeile: {{ uuid('3c32ffe3-7056-47b9-97de-2421057c7440') }}

{% call table('1.5cm', '5.0cm', '5.0cm', '4.5cm', uuid='f6960dcb-0c11-43d5-a27d-4e0a804deff9') %}
<table>
  <thead>
    <tr>
      <th></th>
      <th>Links, oben</th>
      <th align="center">Zentriert, Mitte</th>
      <th align="right">Rechts, unten</th>
    </tr>
  </thead>
  <tr>
    <td vertical="up" align="center">Werte</td>
    <td>Zeile 1<br>Zeile 2<br>Zeile 3</td>
    <td align="center" valign="middle">Mitte</td>
    <td align="right" valign="bottom">unten</td>
  </tr>
</table>
{% endcall %}

Eine Zelle in der Formatvorlage Solutions ist eine Lösung, z. B. das Kreuz einer Selbstkontrolle: {{ uuid('953d6b42-6b83-4cb2-8b1b-7f16adcfcc85') }}

{% call table('1.5cm', '14.5cm', uuid='d95561fb-6e17-4c28-900a-9c1a1cad80c9') %}
<table>
  <tr>
    <td align="center" solution>X</td>
    <td>Freiformflächen sind stetig gekrümmt.</td>
  </tr>
  <tr>
    <td align="center">□</td>
    <td>Freiformflächen sind immer eben.</td>
  </tr>
</table>
{% endcall %}

#### Auswahlliste mit gedrehter Kopfzeile {{ uuid('b6a97f9d-b48b-42c5-b22c-978200dee582') }}

Eine Kopfzeile nur aus gedrehten Zellen hat eine Zeilenhöhe «Mindestens» (Tabelleneigenschaften › Zeile), so hoch wie ihr längster Text; verbundene Zellen, Bilder und farbige Zeichen in den Zellen bleiben erhalten: {{ uuid('5fbc90ab-8645-44eb-a9fc-4549444cd97e') }}

{% call table('4.6cm', '0.9cm', '0.9cm', '0.9cm', '0.9cm', '0.9cm', '4.9cm', '2.0cm', uuid='65c87efc-f523-4be9-a9db-52b82c598f27') %}
<table>
  <thead>
    <tr>
      <th colspan="8">Auswahlliste</th>
    </tr>
    <tr>
      <th rowspan="3" valign="middle">Variante</th>
      <th colspan="6">Analyse und Beurteilung<br>\+ ja<br>\- nein<br>? fehlende Informationen<br>! Anforderungen abklären</th>
      <th rowspan="3" vertical="up" valign="bottom">Entscheidung</th>
    </tr>
    <tr height="2.3cm">
      <th vertical="up" valign="bottom">Kriterium 1</th>
      <th vertical="up" valign="bottom">Kriterium 2</th>
      <th vertical="up" valign="bottom">Kriterium 3</th>
      <th vertical="up" valign="bottom">Kriterium 4</th>
      <th vertical="up" valign="bottom">Kriterium 5</th>
      <th rowspan="2" vertical="up" valign="bottom">Bemerkungen</th>
    </tr>
    <tr height="4.8cm">
      <th vertical="up" valign="bottom">Sicheres Spannen</th>
      <th vertical="up" valign="bottom">Einfaches Einrichten</th>
      <th vertical="up" valign="bottom">Einfaches Bedienen</th>
      <th vertical="up" valign="bottom">Genauigkeit der Aufspannung</th>
      <th vertical="up" valign="bottom">Herstellkosten</th>
    </tr>
  </thead>
  <tr>
    <td>Variante 1<br>{{ image('images/3_tabellen/02.png', width='4.2cm', alt_text=None, uuid='ab01cb99-069b-4910-9b29-7e32550f98ca') }}</td>
    <td align="center" valign="middle">?</td>
    <td align="center" valign="middle">+</td>
    <td align="center" valign="middle">?</td>
    <td align="center" valign="middle">+</td>
    <td align="center" valign="middle">+</td>
    <td valign="middle">Zeitintensive Spannung mit mehreren Werkzeugen<br>Gabelschlüssel, Innensechskantschlüssel</td>
    <td align="center" valign="middle">{{ color('✗', uuid='1c6517c9-ef0e-4741-95b5-723b20289830') }}</td>
  </tr>
  <tr>
    <td>Variante 2<br>{{ image('images/3_tabellen/03.png', width='4.2cm', alt_text=None, uuid='4bc7850d-a564-415f-89c5-8e7fc4b59316') }}</td>
    <td align="center" valign="middle">+</td>
    <td align="center" valign="middle">+</td>
    <td align="center" valign="middle">+</td>
    <td align="center" valign="middle">!</td>
    <td align="center" valign="middle">+</td>
    <td valign="middle">Spannt schnell mit einem einzigen Werkzeug</td>
    <td align="center" valign="middle">{{ color('✓', '#00B050', uuid='8cd42d0b-da5b-441f-bbc4-3d371c8961b7') }}</td>
  </tr>
</table>
{% endcall %}

## Farbige Zellen und Overlay {{ uuid('73c20584-391b-401c-b5aa-2ccf92d8fe87') }}

`bgcolor` auf `<td>` oder `<th>` gibt einer Zelle eine Hintergrundfarbe, `#RRGGBB` wie bei `color()`; in Word ist es die Schattierung der Zelle. `overlay` im Aufruf von `table()` legt ein Bild über die ganze Tabelle, etwa ein transparentes SVG mit den Lösungslinien einer Zuordnungsaufgabe: Seine linke obere Ecke ist die der Tabelle, es wird auf die Grösse der Tabelle gestreckt, und die Tabelle bleibt auf einer Seite. {{ uuid('9cea5ace-43b7-4c36-8bf2-fb36a72d8e4e') }}

{% call table('4.5cm', '3cm', '*', overlay='images/3_tabellen/zuordnung.svg', overlay_width='16.00cm', overlay_height='2.77cm', uuid='ee1f6eb7-09c9-4c02-a4e2-87066d887ff3') %}
Tabelle: Zuordnung mit farbigen Zellen und Lösungslinien
<table>
  <thead>
    <tr><th>Begriff</th><th></th><th>Bedeutung</th></tr>
  </thead>
  <tr><td bgcolor="#E2F0D9">CAD</td><td></td><td bgcolor="#DDEBF7">Rechnergestützte Fertigung</td></tr>
  <tr><td bgcolor="#E2F0D9">CAM</td><td></td><td bgcolor="#DDEBF7">Produktdatenmanagement</td></tr>
  <tr><td bgcolor="#E2F0D9">PDM</td><td></td><td bgcolor="#DDEBF7">Rechnergestütztes Konstruieren</td></tr>
</table>
{% endcall %}

Ohne `overlay_height` misst der PDF-Schritt die Höhe der Tabelle; danach schreibt der Build `overlay_width` und `overlay_height` in den Aufruf, wie oben zu sehen, und nimmt sie beim nächsten Mal so. Beide lassen sich von Hand anpassen; ohne `overlay_height` wird wieder gemessen. Zeichnen Sie das SVG so breit und so hoch wie die Tabelle. Der Word-Import schreibt ein solches SVG aus den Linien, Kreisen und Rechtecken, die in Word über eine Tabelle gezeichnet sind. {{ uuid('4bda41b0-39e0-4b63-9470-3b82f42c2a46') }}

{% raw %}
```markdown
{% call table('4.5cm', '3cm', '*', overlay='images/zuordnung.svg', overlay_width='16.00cm', overlay_height='2.77cm') %}
Tabelle: Zuordnung mit farbigen Zellen und Lösungslinien
<table>
  <tr><td bgcolor="#E2F0D9">CAD</td><td></td><td bgcolor="#DDEBF7">Rechnergestützte Fertigung</td></tr>
</table>
{% endcall %}
```
{% endraw %}
