# EnderNation-Resource-Pack

[![Release](https://img.shields.io/github/v/release/EnderNationTeam/minecraft-resource-pack?label=Release&style=for-the-badge)](https://github.com/EnderNationTeam/minecraft-resource-pack/releases)

Das offizielle Resource-Pack des EnderNation-Servers für Minecraft Java Edition und – über GeyserMC – für
die Bedrock Edition: Waffen, Sounds, Schriftzeichen und Oberflächen für das Spielen auf EnderNation.

## Download (Java Edition)

[EnderNation-ResourcePack-Java.zip herunterladen](https://github.com/EnderNationTeam/minecraft-resource-pack/releases/latest/download/EnderNation-ResourcePack-Java.zip) \
`https://github.com/EnderNationTeam/minecraft-resource-pack/releases/latest/download/EnderNation-ResourcePack-Java.zip`

## Installation (Java Edition)

1. Datei **nicht entpacken**.
2. In den Ordner `resourcepacks` im Minecraft-Verzeichnis verschieben \
   (unter Windows standardmäßig `%appdata%\.minecraft\resourcepacks`).
3. In Minecraft unter **Optionen → Ressourcenpakete** aktivieren.

## Bedrock Edition

Jedes Release enthält zusätzlich `EnderNation-ResourcePack-Bedrock.mcpack` und `geyser_mappings.json`.
Beide sind für den Server (GeyserMC) bestimmt.

## Hinweis

Dieses Resource-Pack wurde speziell für den EnderNation-Server entwickelt. Auf anderen Servern funktioniert
es möglicherweise nicht wie gewünscht.

## Ordnerstruktur

| Ordner      | Inhalt                                                                   |
| ----------- | ------------------------------------------------------------------------ |
| `java/`     | Resource-Pack für die Java Edition                                       |
| `bedrock/`  | Resource-Pack für die Bedrock Edition                                    |
| `geysermc/` | Item-Mappings für GeyserMC                                               |
| `schemas/`  | JSON-Schemas für `pnpm test` und die Editor-Prüfung (`.vscode/`)         |
| `scripts/`  | Hilfsskripte, z. B. Bedrock-Schriftzeichen aus der Java-Schrift erzeugen |

## Entwicklung

Node.js und pnpm; `pnpm install`, danach `pnpm test` (JSON-Prüfung gegen `schemas/`). Details, Commit-Format
und Branches: [CONTRIBUTING.md](CONTRIBUTING.md). Releases baut der Workflow `release.yaml` aus einem Tag.

## Monorepo

Im Hauptrepo [`endernation-netzwerk`](https://github.com/EnderNationTeam/endernation-netzwerk) ist
dieses Repo das Submodul `other/resource-pack` (nicht Teil des Gradle-Builds).

## Lizenz

Alle Rechte vorbehalten, siehe `LICENSE`.
