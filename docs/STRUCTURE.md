# Ordnerstruktur

| Ordner      | Inhalt                                                                   |
| ----------- | ------------------------------------------------------------------------ |
| `java/`     | Resource-Pack für die Java Edition                                       |
| `bedrock/`  | Resource-Pack für die Bedrock Edition                                    |
| `geysermc/` | Item-Mappings für GeyserMC                                               |
| `schemas/`  | JSON-Schemas für `pnpm test` und die Editor-Prüfung (`.vscode/`)         |
| `scripts/`  | Hilfsskripte, z. B. Bedrock-Schriftzeichen aus der Java-Schrift erzeugen |

Ein Release (Tag, Workflow `release.yaml`) packt `java/` als `EnderNation-ResourcePack-Java.zip` und `bedrock/` als
`EnderNation-ResourcePack-Bedrock.mcpack`; dazu kommt `geyser_mappings.json` aus `geysermc/`.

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
mit Textur in `textures/item/…`, gleicher Pfad, ansprechbar per `item_model` (`<ns>:item/<pfad>`). Ausnahme: der Mülleimer
in `endernation` liegt als Definition direkt in `items/trash_bin.json` (Modell `models/item/trash_bin.json`) und heißt
daher `endernation:trash_bin` (so setzt ihn EnderGuns). `endoflife` hat keine eigenen Items, nur Texturen.
Plugins setzen das Modell per `item_model`; Definitionen für Vanilla-Items (`minecraft/items/`) sind dafür nicht nötig.

## Skripte

| Skript                         | Aufruf                                   | Zweck                                                                                                                                                         |
| ------------------------------ | ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scripts/validate-json.mjs`    | `pnpm test`                              | JSON-Prüfung (siehe oben), Exit 1 mit Datei und Fehlerstelle                                                                                                  |
| `scripts/check-pack.mjs`       | `pnpm check:pack` (Teil von `pnpm test`) | Versionsgleichheit `package.json`/`bedrock/manifest.json`, Verweise auf Texturen/Modelle/Sounds, Glyph-Escapes                                                |
| `scripts/generate_glyph_e2.py` | `pnpm generate:glyph:e2`                 | `bedrock/font/glyph_E2.png` (Zeichen U+E2xx) aus den Bitmap-Zeichen in `java/assets/minecraft/font/default.json`; braucht Python 3 und ImageMagick (`magick`) |

## `.rpo`-Dateien

Unter `java/assets/minecraft/textures/gui/` liegen 47 Respackopts-Dateien (`<textur>.png.rpo`, JSON5 mit `condition`
und `fallback`): Mit der Client-Mod Respackopts wählen sie je GUI-Kategorie (`guicategory.*`,
`otherguicategory.inventorytype.*`) eine andere Textur (dunkle GUIs). Ohne die Mod wirken sie nicht. Eine
Respackopts-Konfiguration (`respackopts.json5`) liegt nicht im Pack; ob die Bedingungen so greifen, ist ungeprüft
(Phase 7).

## Migration von V1

Umbau von Plugins und Live-Configs auf die neuen Schlüssel: [`MIGRATION-V1.md`](MIGRATION-V1.md).
