# Hinweise für KI-Agenten

Öffentliches Repo: keine internen Links, Namen von Spielern, Zugangsdaten oder Serverdetails in Dateien oder
Commits.

- **Branches:** nur auf `ai-refactor` arbeiten und pushen. Kein Push auf `main`/`ai-dev` ohne Freigabe, kein
  Force-Push, kein Umschreiben der Historie.
- **Keine Tags:** jeder `v*`-Tag und jeder Push auf `main` mit neuer, noch ungetaggter Version startet `release.yaml` und
  veröffentlicht ein Release, das Spieler und Server laden. Tags (auch `archive/*`) nur nach ausdrücklicher Freigabe.
- **Commits:** `<type>(<scope>): [AI] <subject>`, Details in [CONTRIBUTING.md](CONTRIBUTING.md); ohne GPG-Signatur.
- **Werkzeuge:** pnpm (`pnpm install --frozen-lockfile`, Lockfile nicht nebenbei ändern; nach einer Änderung
  `pnpm format`, da `pnpm-lock.yaml` mit Prettier formatiert ist). Vor dem Commit
  `pnpm test` (JSON gegen `schemas/`, Pack-Verweise, Geyser-Grundmaterialien) und `pnpm format:check`.
- **Sprache:** `.md` auf Deutsch, Commits auf Englisch, Sprachdateien im Pack Deutsch und Englisch.
- **Lizenz:** alle Rechte vorbehalten (`LICENSE`); keine fremden Assets ohne Klärung übernehmen.
- Bei Unklarheit nicht raten, sondern nachfragen.
