<h1 align="center">🎉 EnderNation-Resource-Pack</h1>
<p align="center">Das offizielle Resource-Pack des EnderNation-Servers für Minecraft Java Edition und – über GeyserMC – Bedrock Edition</p>

[![Release](https://img.shields.io/github/v/release/EnderNationTeam/minecraft-resource-pack?label=Release&style=for-the-badge)](https://github.com/EnderNationTeam/minecraft-resource-pack/releases)

## 📥 Download (Java Edition)

[EnderNation-ResourcePack-Java.zip herunterladen](https://github.com/EnderNationTeam/minecraft-resource-pack/releases/latest/download/EnderNation-ResourcePack-Java.zip) \
`https://github.com/EnderNationTeam/minecraft-resource-pack/releases/latest/download/EnderNation-ResourcePack-Java.zip`

## 📂 Installation (Java Edition)

1. Datei **nicht entpacken**.
2. In den Ordner `resourcepacks` im Minecraft-Verzeichnis verschieben \
   (unter Windows standardmäßig `%appdata%\.minecraft\resourcepacks`).
3. In Minecraft unter **Optionen → Ressourcenpakete** aktivieren ✅

## 📱 Bedrock Edition

Jedes Release enthält zusätzlich `EnderNation-ResourcePack-Bedrock.mcpack` und `geyser_mappings.json` für den
Server (GeyserMC) sowie `EnderNation-ResourcePack-Bedrock-Mobile.mcpack` mit kleineren Rang-Bildern für Touch-Geräte
(Handy, Tablet), das ProxyEnderCore je Sitzung statt des normalen Packs schickt.

## ⚠️ Hinweis

Das Pack ist für den EnderNation-Server gemacht; auf anderen Servern funktioniert es womöglich nicht wie gewünscht.

## 📋 Voraussetzungen (Entwicklung)

Node.js ab 22.11 und pnpm 10.34 (`packageManager`, per Corepack); für `pnpm generate:glyph:e2` zusätzlich python3 und ImageMagick.

## 🛠️ Klonen und Prüfen

```sh
git clone https://github.com/EnderNationTeam/minecraft-resource-pack.git
cd minecraft-resource-pack
pnpm install
pnpm test           # JSON gegen die Schemas, Pack-Verweise und Geyser-Grundmaterialien prüfen
pnpm format:check   # Prettier (pnpm format formatiert)
```

Releases baut der Workflow `release.yaml` bei einem Push auf `main` mit neuer Version (Tag `v<version>`) (Ablauf und Prüfsummen:
[docs/STRUCTURE.md](docs/STRUCTURE.md#release)). Commit-Format und Branches: [CONTRIBUTING.md](CONTRIBUTING.md).

## 📚 Weitere Doku

Weitere Doku in [`docs/`](docs/) – Aufbau in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), Ordnerstruktur in [`docs/STRUCTURE.md`](docs/STRUCTURE.md), Umstieg von V1-Schlüsseln in
[`docs/MIGRATION-V1.md`](docs/MIGRATION-V1.md).
