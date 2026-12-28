# Ordnerstruktur

| Ordner      | Inhalt                                                                   |
| ----------- | ------------------------------------------------------------------------ |
| `java/`     | Resource-Pack für die Java Edition                                       |
| `bedrock/`  | Resource-Pack für die Bedrock Edition                                    |
| `geysermc/` | Item-Mappings für GeyserMC                                               |
| `schemas/`  | JSON-Schemas für `pnpm test` und die Editor-Prüfung (`.vscode/`)         |
| `scripts/`  | Hilfsskripte, z. B. Bedrock-Schriftzeichen aus der Java-Schrift erzeugen |

## Release

Der Workflow `release.yaml` startet bei einem Push auf `main`, dessen Version in `package.json` noch keinen Tag `v<version>` hat
(der Workflow legt den Tag selbst an), oder bei einem von Hand gesetzten Tag `v<major>.<minor>.<patch>`. Existiert der Tag
(bei einem Tag-Push: das Release) schon, passiert nichts; nur ein klares „nicht gefunden“ (HTTP 404) gilt als fehlend, jede
andere Antwort der GitHub-API (Netz, Rate-Limit, Token) bricht den Lauf ab. Zwei Läufe für dasselbe Repo warten aufeinander
(`concurrency`). Release-Notizen entstehen aus den Conventional Commits (git-cliff):

1. `pnpm check:release-tag` prüft: Tag ohne `v` = Version in `package.json` = `header.version` in
   `bedrock/manifest.json`. Weicht etwas ab, gibt es kein Release.
2. `pnpm test` läuft wie im CI; ein Fehler stoppt das Release.
3. `java/` wird zu `EnderNation-ResourcePack-Java.zip`, `bedrock/` zu `EnderNation-ResourcePack-Bedrock.mcpack`.
   Versteckte Dateien (`.DS_Store` usw.) fehlen auf jeder Ebene. Die Archive sind reproduzierbar (Namen sortiert, Zeit =
   Commit-Zeit, `zip -X`): derselbe Stand ergibt dieselben Bytes und dieselbe SHA-1.
4. Release-Assets: die zwei Packs, `geyser_mappings.json` aus `geysermc/`, `SHA1SUMS.txt` (SHA-1 der drei Dateien, die
   Zeile des Java-Packs = `resource-pack-sha1`) und `SHA256SUMS.txt` (SHA-256 aller Dateien); Format je `<hex>  <datei>`.
   Der Release-Text enthält zusätzlich eine SHA-1-Tabelle.

Vor dem Merge auf `main` also Version in `package.json` und `bedrock/manifest.json` (Header und Module) gleich anheben.
Ändert sich `bedrock/`, gleich mit anheben: Bedrock-Clients
laden ein Pack mit bekannter UUID und Version nicht neu (`pnpm check:bedrock-version` prüft das gegen den letzten Tag).

## Schrift auf Bedrock

Bedrock zeigt eine Glyphen-Seite mit fester Pixeldichte: je größer das Bild, desto größer die Zeichen. Bei der
2560er-Seite `bedrock/font/glyph_E2.png` entsprechen etwa 2 Bildpunkte einem GUI-Pixel (`ATLAS_PX_PER_GUI_PX` in
`scripts/generate_glyph_e2.py`). Zeichen, die in einer Textzeile stehen (Java-`height` bis 9), bekommt Bedrock deshalb
so groß wie auf Java, mal einem Faktor je Ordner (`BEDROCK_SCALE_BY_DIR`): Rang-Zeichen (Dateien unter
`font/tags/ranks/`, U+E200–E212) und Scoreboard-Überschriften der Sidebar (Dateien unter `font/scoreboard/`,
U+E22F–E232, U+E234–E23C) sind auf Bedrock halb so groß wie auf Java, weil sie in Java-Größe auf dem Handy zu groß
wirken und die Touch-Steuerung verdecken. Ebenso die Schilder unter `font/tags/messages/`. Bei Rang-Zeichen und
Schildern hält der Faktor ½ die Pixel-Schrift scharf. Größere Zeichen (Hotbar, Logos) werden auf höchstens das
Doppelte gestreckt. Abgeschnitten wird nur der durchsichtige Rand; der farbige Rand eines Schildes bleibt. Die
Blendgranate (U+E233) füllt auf Java den Bildschirm und bleibt auf Bedrock leer. Neu erzeugen nach einer Änderung der
Java-Schrift: `pnpm generate:glyph:e2`.

Schilder für private Nachrichten liegen in `font/tags/messages/signs.png` (Höhe 7 wie die Rang-Zeichen, 2 Bildpunkte je
Schriftpunkt, der Umschlag ist feiner mit 1 Bildpunkt): U+E241 „Umschlag MSG“, U+E242 „CHAT“, U+E243 „WEB“. Bedrock
nimmt nur jeden zweiten Bildpunkt; der Umschlag ist so gezeichnet, dass auch dann einer zu sehen ist (bei Änderungen beide
Fassungen ansehen).

## Waffen auf Bedrock

Die Attachables `bedrock/attachables/enderguns.item_*.json` (Kennung = `bedrock_identifier` der Geyser-Mappings) nutzen
die Geometrien `models/entity/endernation/generated/<name>.geo.json` (Knochen `anchor` → `display_x/y/z` wie beim
Konverter java2bedrock) und die Animationen `animations/endernation/<name>.animation.json`. Die Animationen sind die
`display`-Werte des Java-Modells (`firstperson_righthand` usw.) umgerechnet; ändert sich `display` im Java-Modell, die
Animation mit anpassen.

Flache Items zeigt Bedrock ohne Attachable; das passt nur bei Texturen mit 16×16, größere wären in der Hand zu groß. Der
Molotow (32×32) hat deshalb ein Attachable: Geometrie aus den Pixeln der Textur, Animation aus dem Java-Modell. Ändert sich
sein Bild oder `display`, beides mit `scripts/generate_flat_attachable.py` neu erzeugen.

Fremd-Actions mit Schreibrecht im Release (`orhun/git-cliff-action`, `softprops/action-gh-release`) stehen auf einem
festen Commit-SHA mit der Version als Kommentar; zum Aktualisieren den SHA des neuen Tags eintragen. Die Actions von
GitHub (`actions/*`) und `pnpm/action-setup` bleiben auf der Hauptversion.

## Schemas

`pnpm test` (`scripts/validate-json.mjs`) prüft jede Datei gegen ihr Schema; VS Code nutzt dieselben lokalen Schemas
(`.vscode/settings.json`). Findet ein Muster keine Datei, schlägt die Prüfung fehl.

| Schema                                     | Dateien                          |
| ------------------------------------------ | -------------------------------- |
| `schemas/geysermc-mappings.schema.json`    | `geysermc/**/*.json`             |
| `schemas/java-item-definition.schema.json` | `java/assets/*/items/**/*.json`  |
| `schemas/java-model.schema.json`           | `java/assets/*/models/**/*.json` |
| `schemas/java-lang.schema.json`            | `java/assets/*/lang/*.json`      |
| `schemas/java-sounds.schema.json`          | `java/assets/*/sounds.json`      |
| `schemas/java-font.schema.json`            | `java/assets/*/font/*.json`      |
| `schemas/java-pack-mcmeta.schema.json`     | `java/pack.mcmeta`               |
| `schemas/bedrock-manifest.schema.json`     | `bedrock/manifest.json`          |

Von `bedrock/` wird nur das Manifest geprüft. Nicht geprüft: übrige Bedrock-Dateien, `.png.mcmeta` und `.rpo`.

## Items und Modelle

Eigene Items liegen je Namespace (`enderguns`, `lobby`) als Definition in `items/item/…` und Modell in `models/item/…`
mit Textur in `textures/item/…`, gleicher Pfad, ansprechbar per `item_model` (`<ns>:item/<pfad>`). Der Mülleimer heißt
`enderguns:item/objects/trash_bin` (Grundmaterial Papier; auf Bedrock 3D über das gleichnamige Attachable, Icon
`enderguns.item_objects_trash_bin`). Sein früherer Schlüssel `endernation:trash_bin` (`endernation/items/trash_bin.json`) zeigt
auf dasselbe Modell und bleibt, bis EnderGuns alle aufgestellten Mülleimer und Werkzeuge umgestellt hat. `endoflife` hat keine eigenen Items, nur Texturen.
Gemeinsame Menü-Icons liegen im Namespace `endernation` unter `item/gui/`: `endernation:item/gui/previous_page`, `next_page`, `back`,
`close`, `info` („i“ im Kreis), `confirm` (grüner Haken), `cancel` (rotes Kreuz) (Definition `items/item/gui/<name>.json`, Modell
`models/item/gui/`, Textur `textures/item/gui/`, 16×16); die Framework-Menü-API (`MenuIcon`) setzt sie. Die früheren Schlüssel `endernation:gui/<name>` gehen weiter, bis alle Plugins umgestellt sind. Bedrock: Mapping in
`geysermc/geyser_mappings.json` unter dem Grundmaterial aus `MenuIcon` (`arrow`, `barrier`, `book`, `lime_concrete`,
`red_concrete`), Textur `bedrock/textures/endernation/icons/gui_<name>.png` (gleiche Datei wie Java) mit Eintrag
`endernation.item_gui_<name>` in `item_texture.json`. Lobby-Items (`lobby:item/coin`, `lobby:item/navigator/spawn`) haben ihre
Bedrock-Textur unter `bedrock/textures/lobby/item/` (Kopie der Java-Textur, Eintrag `lobby.item_<pfad mit _>`).
Plugins setzen das Modell per `item_model`; Definitionen für Vanilla-Items (`minecraft/items/`) sind dafür nicht nötig.
Die Bedrock-Formulare des Frameworks nehmen diese Texturen als Knopf-Bilder und leiten den Pfad aus dem Modell ab
(`lobby:item/…` → `textures/lobby/item/…`, `enderguns:item/…` → `textures/item/…`, `endernation:item/gui/<name>` →
`textures/endernation/icons/gui_<name>`): beim Verschieben dieser Ordner die Regel im Framework (`UiImages`) mitziehen.

Der Hexentrank `enderguns:item/utilities/witch_potion` (Grundmaterial Erfahrungsflasche) ist auf Java animiert (12 Bilder,
aufsteigende Blasen); Bedrock zeigt das erste Bild, weil Item-Icons dort nicht animiert sind. Das allgemeine Bild der
Erfahrungsflasche unter `minecraft/` bleibt für die anderen Server.

## Eigene Rüstung

EnderGuns-Rüstung aus Eisen, Diamant und Netherit (Leder und Gold bleiben wie in Minecraft). Getragen: Equipment-Asset
`java/assets/enderguns/equipment/<iron|diamond|netherite>.json` mit Texturen unter `textures/entity/equipment/humanoid/`
und `humanoid_leggings/` (128×64, doppelte Vanilla-Auflösung), das Plugin setzt es über `equippable`. Im Inventar:
`item_model` `enderguns:item/armor/<stufe>_<teil>` (32×32). Bedrock: Attachable
`bedrock/attachables/enderguns.item_armor_<stufe>_<teil>.json` (Aufbau wie bei GeyserMC Rainbow), Texturen unter
`bedrock/textures/models/armor/`, Mapping unter dem Vanilla-Rüstungsteil. Alle diese Dateien außer Mappings,
`item_texture.json` und `java-base-items.mjs` schreibt `scripts/generate_armor.py`; nach einer Änderung neu erzeugen.
Ohne Mapping zeigt Bedrock die normale Rüstung der Stufe; ein Mapping ohne Attachable wäre unsichtbar und wird von
`pnpm check:geyser` abgelehnt. Java-Clients ohne dieses Pack sehen die getragene Rüstung gar nicht: Das Pack muss
beim Spieler sein, bevor das Plugin die Rüstung umstellt.

## Geyser-Mappings

`geysermc/geyser_mappings.json` (Format 2) nutzt eine Definition nur, wenn **Java-Grundmaterial und `item_model`** passen:
Jede Definition steht daher unter dem Java-Item, das das Plugin setzt (Schlüssel unter `items`). Quelle der Wahrheit ist
`scripts/java-base-items.mjs` (`JAVA_BASE_ITEMS`: Modell → Java-Items, mit Herkunft im Plugin, z. B. EnderGuns
`UsedMaterial`, SwornGuns-Waffen, Framework `MenuIcon`). Trägt ein Modell mehrere Grundmaterialien (z. B.
Raketen-Munition: `ghast_tear` im Shop, `tnt` gekauft; ältere Rauchgranaten `ghast_tear` mit Granaten-Modell, neue mit
`enderguns:item/utilities/smoke_grenade`), bekommt jedes eine
eigene Definition; die erste heißt wie das Modell, weitere `<modell>_<java-item>` mit `bedrock_options.icon` des Modells
(Bedrock-Kennungen müssen eindeutig sein). Das Icon ist sonst die Kennung mit `:` → `.` und `/` → `_` (Eintrag in
`bedrock/textures/item_texture.json`). Pack-Modelle ohne Mapping stehen mit Grund in `WITHOUT_GEYSER_MAPPING`
(`bandage`, `bullet`: setzt kein Plugin). Ändert ein Plugin ein Grundmaterial, Liste und Mapping im selben Zug
anpassen; `pnpm check:geyser` prüft beides gegeneinander.

Plugin-Configs, die Material und Modell selbst festlegen, prüft `node scripts/check-geyser-mappings.mjs --uses <pfad>`
(mehrfach möglich; Datei oder Ordner mit `*.json`): Jedes Objekt mit `itemModel` oder `model` und `material` bzw. `item` muss ein Paar
aus `JAVA_BASE_ITEMS` sein, sonst zeigt Bedrock das nackte Java-Item. Beispiele im Monorepo: die SwornGuns-Waffen
(`server/swornguns/src/main/resources/stock`) und die `storage.json` der Lobby (Navigator, z. B. EnderGuns =
`iron_axe` + `enderguns:item/snipers/m98b`).

## Skripte

| Skript                                | Aufruf                                                                                   | Zweck                                                                                                                                                                            |
| ------------------------------------- | ---------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scripts/validate-json.mjs`           | `pnpm test`                                                                              | JSON-Prüfung (siehe oben), Exit 1 mit Datei und Fehlerstelle                                                                                                                     |
| `scripts/check-pack.mjs`              | `pnpm check:pack` (Teil von `pnpm test`)                                                 | Versionsgleichheit `package.json`/`bedrock/manifest.json`, Verweise auf Texturen/Modelle/Sounds, Glyph-Escapes                                                                   |
| `scripts/check-geyser-mappings.mjs`   | `pnpm check:geyser` (Teil von `pnpm test`)                                               | Geyser-Mappings gegen `scripts/java-base-items.mjs`: richtiges Grundmaterial, jedes Paar vorhanden, eindeutige Kennungen, Icon in `item_texture.json`, jedes Pack-Modell erfasst |
| `scripts/generate_glyph_e2.py`        | `pnpm generate:glyph:e2`                                                                 | `bedrock/font/glyph_E2.png` (Zeichen U+E2xx) aus den Bitmap-Zeichen in `java/assets/minecraft/font/default.json`; braucht Python 3 und ImageMagick (`magick`)                    |
| `scripts/generate_armor.py`           | `python3 scripts/generate_armor.py`, dann `pnpm format`                                  | Texturen, Equipment-Assets, Item-Modelle und Bedrock-Attachables der eigenen Rüstung; braucht Python 3 und Pillow                                                                |
| `scripts/generate_flat_attachable.py` | `python3 scripts/generate_flat_attachable.py item/utilities/molotov`, dann `pnpm format` | Bedrock-Attachable, Geometrie und Animation eines flachen Items mit einer Textur größer als 16×16; braucht Python 3 und Pillow                                                   |

## `.rpo`-Dateien

Unter `java/assets/minecraft/textures/gui/` liegen 47 Respackopts-Dateien (`<textur>.png.rpo`, JSON5 mit `condition`
und `fallback`): Mit der Client-Mod Respackopts wählen sie je GUI-Kategorie (`guicategory.*`,
`otherguicategory.inventorytype.*`) eine andere Textur (dunkle GUIs). Ohne die Mod wirken sie nicht. Eine
Respackopts-Konfiguration (`respackopts.json5`) liegt nicht im Pack; ob die Bedingungen so greifen, ist ungeprüft
(Phase 7).

## Migration von V1

Umbau von Plugins und Live-Configs auf die neuen Schlüssel: [`MIGRATION-V1.md`](MIGRATION-V1.md).
