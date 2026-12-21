# Mitwirken

Kurzfassung für das Resource-Pack. Die Java-Repos des EnderNation-Netzwerks haben eine eigene, gemeinsame
`CONTRIBUTING.md`; hier gelten nur die Punkte unten.

## Branches

| Branch        | Zweck                                                     |
| ------------- | --------------------------------------------------------- |
| `main`        | Release-Stand; nicht direkt darauf arbeiten               |
| `ai-dev`      | Entwicklungsstand                                         |
| `ai-refactor` | laufendes Refactoring (Aufräumen ohne Verhaltensänderung) |

Weitere Branches gibt es nicht: Abspaltungen und Sicherungen werden als annotierter Tag `archive/<name>`
aufbewahrt. Kein Force-Push, kein Umschreiben der Historie. Releases entstehen per Push auf `main` mit neuer Version
(Tag `vX.Y.Z` legt der Workflow `release.yaml` an) – Tags und Versionssprünge nur nach Absprache.

## Commits

Format: `<type>(<scope>): [AI] <subject>` – Zusammenfassung auf Englisch, Präsens, klein, ohne Punkt.
Typen: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `chore`, `style`. `[AI]` steht direkt hinter dem
Doppelpunkt, wenn eine KI mitgewirkt hat; sonst entfällt es. Kleine, thematisch saubere Commits.

## Werkzeuge

Node.js und pnpm (Versionen in `package.json`):

```bash
pnpm install             # Abhängigkeiten (Prettier, ajv)
pnpm test                # Schemas, Verweise und Geyser-Grundmaterialien prüfen (Liste: scripts/java-base-items.mjs)
pnpm format              # mit Prettier formatieren (4 Leerzeichen, LF)
pnpm format:check        # nur prüfen
pnpm generate:glyph:e2   # bedrock/font/glyph_E2.png aus der Java-Schrift erzeugen (python3, ImageMagick)
```

`pnpm test` muss vor dem Commit grün sein.

`pnpm-lock.yaml` wird mit Prettier formatiert. pnpm schreibt das Lockfile bei Änderungen an den Abhängigkeiten
(`pnpm add`, `pnpm update`, neue Version in `packageManager`) in seinem eigenen Stil neu; danach `pnpm format`
ausführen, sonst schlägt `pnpm format:check` fehl. Ein `pnpm install` ohne Änderung lässt die Datei unverändert.

## Sprache

Alle `.md`-Dateien auf Deutsch, Commit-Nachrichten auf Englisch. Texte im Pack (Sprachdateien) immer
Deutsch **und** Englisch.

## Lizenz

Alle Rechte vorbehalten, siehe `LICENSE`. Beiträge nur nach Absprache mit dem Rechteinhaber.
