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
