# Archiv

Zwischenablage für Tools und Notizen ohne laufenden Zweck, die vielleicht noch gebraucht werden (Regel: Abschnitt „Archiv je
Repo“ in [conventions.md](https://github.com/EnderNationTeam/minecraft-endernation/blob/ai-refactor/docs/agents/conventions.md)).
Wieder genutzt → an den richtigen Ort zurück und Zeile streichen. Löschen nur auf Ansage eines Menschen. Build, Formatierung und
Lint ignorieren diesen Ordner.

Abgelegt wird immer mit Datum in `archive/<JJJJ-MM-TT>/` (Datum = Tag des Ablegens):

| Ordner | Inhalt |
|---|---|
| `<JJJJ-MM-TT>/notes/` | abgelegte Markdown-Dateien: Konzepte, Status, Pläne, Nachweise |
| `<JJJJ-MM-TT>/tools/` | abgelegte Skripte, Generatoren, Prüfprogramme |
| `<JJJJ-MM-TT>/bedrock-attachments-april/` | abgelegte Bedrock-Dateien (Animationen, Geometrien, Texturen) |

## Index

| Datei | Was | Warum abgelegt | Herkunft-Commit | abgelegt am |
|---|---|---|---|---|
| `2026-12-17/bedrock-attachments-april/` | Bedrock-Waffen von Hand (April 2026): 25 Animationen, Geometrien, `_stitched`-Texturen | Ego-Sicht falsch (Waffe quer oben rechts); die Attachables `enderguns:item/…` nutzen jetzt die V1-Geometrien unter `models/entity/endernation/generated/` mit Animationen aus den Java-`display`-Werten | `7a49a87` | 2026-12-17 |
| `2026-12-17/bedrock-mobile/` | Touch-Fassung des Bedrock-Packs (Manifest mit eigenen UUIDs, `font/glyph_E2.png`) | seit 1.0.8 byte-gleich mit `bedrock/`; alle Bedrock-Geräte bekommen dasselbe Pack, ProxyEnderCore tauscht nicht mehr (User 2026-12-17) | `44e8d04` | 2026-12-17 |
| `2026-12-28/tools/render_armor.py` | Übersichtsbild der eigenen Rüstung auf einer selbst gezeichneten Figur (Nachbau, ersetzt keinen Blick in den Client) | nur beim Ändern der Rüstungsbilder nötig | Rüstungs-Commit dieses Tages | 2026-12-28 |
