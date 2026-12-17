# Architektur

Beschreibt den aktuellen Stand des Packs. Ordner, Schemas, Skripte und Release-Ablauf im Detail:
[STRUCTURE.md](STRUCTURE.md).

## Überblick

```text
java/ ──────► EnderNation-ResourcePack-Java.zip ───────► Java-Clients
bedrock/ ───► EnderNation-ResourcePack-Bedrock.mcpack ─► Bedrock-Clients (über GeyserMC)
bedrock/ + bedrock-mobile/ ► …-Bedrock-Mobile.mcpack ──► Bedrock auf Touch-Geräten (ProxyEnderCore tauscht je Sitzung)
geysermc/ ──► geyser_mappings.json ───────────────────► GeyserMC (Java-Item → Bedrock-Item)
                  ▲
       Push auf main mit neuer Version (oder Tag v<version>) → release.yaml → GitHub-Release
```

Das Pack enthält nur Daten (JSON, PNG, Sounds), keinen Code. Die Release-Assets unter `releases/latest/download/`
sind die feste Adresse für Spieler und für die Website (Download-Seite, `frontend/src/config/site.ts`).

## Zusammenspiel mit den Plugins

- **Items:** Plugins setzen auf einem Item die Komponente `item_model` (`<namespace>:item/<pfad>`). Das Pack liefert
  dazu Definition, Modell und Textur unter demselben Pfad; Vanilla-Items werden nicht überschrieben.
- **Namespaces:** einer je Spielmodus bzw. Bereich (`enderguns`, `lobby`, `endoflife`, `endernation` für Netzwerkweites
  wie den Mülleimer). Ein Schlüssel ändert sich nur zusammen mit den Plugins, die ihn setzen
  ([MIGRATION-V1.md](MIGRATION-V1.md)).
- **Schrift:** eigene Zeichen stehen in `java/assets/minecraft/font/default.json`; die
  Bedrock-Fassung (`bedrock/font/glyph_E2.png`) wird daraus erzeugt (`pnpm generate:glyph:e2`), Zeichen einer Textzeile
  so groß wie auf Java; die Touch-Fassung (`bedrock-mobile/font/glyph_E2.png`, heute gleich) mit
  `pnpm generate:glyph:e2 --variant mobile`.
- **Bedrock:** `geysermc/geyser_mappings.json` ordnet je Vanilla-Item jedem Modell (`model`, gleicher Schlüssel wie
  `item_model`) ein Bedrock-Item (`bedrock_identifier`) aus `bedrock/` zu. Das Vanilla-Item muss das Grundmaterial sein,
  das das Plugin setzt (Liste: `scripts/java-base-items.mjs`, siehe [STRUCTURE.md](STRUCTURE.md#geyser-mappings)).

## Prüfungen

`pnpm test` läuft im CI bei jedem Push und vor jedem Release:

- `scripts/validate-json.mjs`: jede JSON-Datei gegen ihr lokales Schema unter `schemas/`.
- `scripts/check-pack.mjs`: Version in `package.json` = `bedrock/manifest.json` = `bedrock-mobile/manifest.json`, die
  Touch-Fassung hat eigene UUIDs und ersetzt nur Dateien aus `bedrock/`, jeder Verweis auf Textur, Modell oder Sound
  zeigt auf eine vorhandene Datei, Schrift-Escapes sind gültig.
- `scripts/check-geyser-mappings.mjs`: jede Geyser-Definition steht unter dem Java-Grundmaterial aus
  `scripts/java-base-items.mjs`, Kennungen eindeutig, Icons vorhanden. Mit `--uses <datei|ordner>` prüft es zusätzlich
  Plugin-Configs (siehe [STRUCTURE.md](STRUCTURE.md#geyser-mappings)).
- `scripts/check-bedrock-version.mjs`: hat sich `bedrock/` oder `bedrock-mobile/` seit dem letzten Release-Tag geändert,
  muss die Version neu sein (Bedrock-Clients behalten ein Pack je UUID und Version und laden neue Inhalte unter alter
  Version nie). Braucht die Tags (CI: `fetch-depth: 0`); ohne Tag nur ein Hinweis.

Das Release prüft zusätzlich, dass der Tag zur Version passt (`scripts/check-release-tag.mjs`).
