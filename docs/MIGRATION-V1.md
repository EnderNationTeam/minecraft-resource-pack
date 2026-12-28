# Migration von V1 auf das neue Paket

Anleitung für Entwickler und Server-Admins: Plugins und Live-Configs von den Schlüsseln des V1-Pakets auf das neue Paket
(ab Version `1.0.6`) umstellen und alte Schlüssel vollständig entfernen.

## Grundsatz

- Keine alten Tags und Aliase, kein Fallback in Paket oder Plugins.
- Ein fehlender oder alter Schlüssel soll auffallen: Sound stumm, Item ohne Modell, Glyphe als Kästchen.
- Das Paket liefert nur noch die neuen Schlüssel; die Übergangs-Aliase `minecraft:<name>` sind gelöscht (`e588cda`).

## Tabellen alt → neu

Codepoints stehen als `\uXXXX`. Maßgeblich ist das Paket (`java/assets/*/sounds.json`, `items/`, `font/default.json`).

### Sounds

Die 32 ehemaligen Aliase in `java/assets/minecraft/sounds.json` (Stand vor `e588cda`, ergänzt in `f87173a`/`690374f`).
Das neue Event heißt mit Punkt statt Schrägstrich (`enderguns:pistols.m9`); das Bedrock-Pendant in
`bedrock/sounds/sound_definitions.json` hat denselben Namen.

| alt                             | neu                               |
| ------------------------------- | --------------------------------- |
| `minecraft:flashbanggg`         | `enderguns:utilities.flashbang`   |
| `minecraft:hitmarker`           | `enderguns:hitmarker`             |
| `minecraft:kill`                | `enderguns:kill`                  |
| `minecraft:aa12`                | `enderguns:shotguns.aa12`         |
| `minecraft:spas12`              | `enderguns:shotguns.spas12`       |
| `minecraft:striker`             | `enderguns:shotguns.striker`      |
| `minecraft:remington870`        | `enderguns:shotguns.remington870` |
| `minecraft:m1014`               | `enderguns:shotguns.m1014`        |
| `minecraft:m98b`                | `enderguns:snipers.m98b`          |
| `minecraft:m39`                 | `enderguns:snipers.m39`           |
| `minecraft:msr`                 | `enderguns:snipers.msr`           |
| `minecraft:sv98`                | `enderguns:snipers.sv98`          |
| `minecraft:cz550`               | `enderguns:snipers.cz550`         |
| `minecraft:mp7`                 | `enderguns:rifles.mp7`            |
| `minecraft:p90`                 | `enderguns:rifles.p90`            |
| `minecraft:fal`                 | `enderguns:rifles.fal`            |
| `minecraft:ak47`                | `enderguns:rifles.ak47`           |
| `minecraft:m16`                 | `enderguns:rifles.m16`            |
| `minecraft:m9`                  | `enderguns:pistols.m9`            |
| `minecraft:g17`                 | `enderguns:pistols.g17`           |
| `minecraft:fiveseven`           | `enderguns:pistols.fiveseven`     |
| `minecraft:m1911`               | `enderguns:pistols.m1911`         |
| `minecraft:deserteagle`         | `enderguns:pistols.deserteagle`   |
| `minecraft:waitmusic`           | `endernation:music.wait`          |
| `minecraft:never`               | `endernation:music.never`         |
| `minecraft:scare2`              | `endernation:board.scare`         |
| `minecraft:ssstik`              | `endernation:board.ssstik`        |
| `minecraft:demonic`             | `endernation:board.demonic`       |
| `minecraft:notification`        | `endernation:notification.info`   |
| `minecraft:report_notification` | `endernation:notification.report` |
| `minecraft:warn_notification`   | `endernation:notification.warn`   |
| `minecraft:error_notification`  | `endernation:notification.error`  |

Alle neuen Events haben `volume` 0.5 wie V1.

### `item_model`

28 Schlüssel `enderguns:<x>` → `enderguns:item/<klasse>/<x>` (EnderGuns `shop/UsedMaterial`). Das Paket enthält zusätzlich
`enderguns:item/special/bullet`, `enderguns:item/utilities/medikit`, `enderguns:item/utilities/advanced_medikit`, `enderguns:item/utilities/bandage`
sowie `enderguns:item/special/flamethrower`, `enderguns:item/ammo/flamethrower_ammo` und `enderguns:item/utilities/molotov`
(V1 hatte dafür keinen `UsedMaterial`-Eintrag; die letzten drei sind flache Item-Modelle, der Molotow mit 32×32, sonst 16×16).
`enderguns:item/ammo/rocket_launcher_ammo` ist eine kleine Rakete (flaches Modell mit den Hand-Werten des Molotows); die echte
Raketen-Munition ist TNT (`actualAmmo`), `utilities/medikit` (goldener Apfel) und `utilities/advanced_medikit` (verzauberter goldener Apfel) sind die Modelle der Shop-Äpfel.

| alt                              | neu                                        |
| -------------------------------- | ------------------------------------------ |
| `enderguns:rocket_launcher`      | `enderguns:item/special/rocket_launcher`   |
| `enderguns:rocket_launcher_ammo` | `enderguns:item/ammo/rocket_launcher_ammo` |
| `enderguns:grenade`              | `enderguns:item/utilities/grenade`         |
| `enderguns:flashbang`            | `enderguns:item/utilities/flashbang`       |
| `enderguns:pistol_ammo`          | `enderguns:item/ammo/pistol_ammo`          |
| `enderguns:m9`                   | `enderguns:item/pistols/m9`                |
| `enderguns:g17`                  | `enderguns:item/pistols/g17`               |
| `enderguns:five_seven`           | `enderguns:item/pistols/five_seven`        |
| `enderguns:m1911`                | `enderguns:item/pistols/m1911`             |
| `enderguns:desert_eagle`         | `enderguns:item/pistols/desert_eagle`      |
| `enderguns:rifle_ammo`           | `enderguns:item/ammo/rifle_ammo`           |
| `enderguns:mp7`                  | `enderguns:item/rifles/mp7`                |
| `enderguns:p90`                  | `enderguns:item/rifles/p90`                |
| `enderguns:fal`                  | `enderguns:item/rifles/fal`                |
| `enderguns:ak_47`                | `enderguns:item/rifles/ak_47`              |
| `enderguns:m16`                  | `enderguns:item/rifles/m16`                |
| `enderguns:shotgun_ammo`         | `enderguns:item/ammo/shotgun_ammo`         |
| `enderguns:m1014`                | `enderguns:item/shotguns/m1014`            |
| `enderguns:remington_870`        | `enderguns:item/shotguns/remington_870`    |
| `enderguns:striker`              | `enderguns:item/shotguns/striker`          |
| `enderguns:spas_12`              | `enderguns:item/shotguns/spas_12`          |
| `enderguns:aa_12`                | `enderguns:item/shotguns/aa_12`            |
| `enderguns:sniper_ammo`          | `enderguns:item/ammo/sniper_ammo`          |
| `enderguns:cz_550`               | `enderguns:item/snipers/cz_550`            |
| `enderguns:sv98`                 | `enderguns:item/snipers/sv98`              |
| `enderguns:msr`                  | `enderguns:item/snipers/msr`               |
| `enderguns:m39`                  | `enderguns:item/snipers/m39`               |
| `enderguns:m98b`                 | `enderguns:item/snipers/m98b`              |

`endernation:trash_bin` heißt jetzt `enderguns:item/objects/trash_bin`, der alte Schlüssel geht vorerst weiter. Vanilla-Items mit CustomModelData (z. B. Snowball, Wooden Axe) behalten ihre
Definitionen in `java/assets/minecraft/items/` für Java.

Neu (V1 hatte kein Modell dafür): die Münze des UselessPlugin (Checkpoint-Spiel Coins) als `lobby:item/coin` (flaches
16x16-Modell, Textur `lobby/textures/item/coin.png`). Das Plugin setzt es per `item_model` `lobby:item/coin` (Grundmaterial Sonnenblume); eine Definition unter
`minecraft/items/` gibt es nicht mehr.

### Glyphen

Alle V1-Codepoints und ihr neuer Codepoint (gleiche Textur). In Properties, YAML, JSON und Java immer als
`\uE2xx` schreiben, nicht als eingefügtes Zeichen. Rang-Präfixe in LuckPerms siehe „Live-Config-Schlüssel“.

| alt      | neu      | Textur                                                  |
| -------- | -------- | ------------------------------------------------------- |
| `\uE002` | `\uE201` | `endernation:font/tags/ranks/ranks.png`, Zelle 2        |
| `\uE003` | `\uE202` | `endernation:font/tags/ranks/ranks.png`, Zelle 3        |
| `\uE004` | `\uE203` | `endernation:font/tags/ranks/ranks.png`, Zelle 4        |
| `\uE005` | `\uE204` | `endernation:font/tags/ranks/ranks.png`, Zelle 5        |
| `\uE006` | `\uE205` | `endernation:font/tags/ranks/ranks.png`, Zelle 6        |
| `\uE007` | `\uE206` | `endernation:font/tags/ranks/ranks.png`, Zelle 7        |
| `\uE008` | `\uE207` | `endernation:font/tags/ranks/ranks.png`, Zelle 8        |
| `\uE009` | `\uE208` | `endernation:font/tags/ranks/ranks.png`, Zelle 9        |
| `\uE010` | `\uE209` | `endernation:font/tags/ranks/ranks.png`, Zelle 10       |
| `\uE011` | `\uE20A` | `endernation:font/tags/ranks/ranks.png`, Zelle 11       |
| `\uE012` | `\uE20B` | `endernation:font/tags/ranks/ranks.png`, Zelle 12       |
| `\uE013` | `\uE20C` | `endernation:font/tags/ranks/ranks.png`, Zelle 13       |
| `\uE014` | `\uE20D` | `endernation:font/tags/ranks/ranks.png`, Zelle 14       |
| `\uE015` | `\uE20E` | `endernation:font/tags/ranks/ranks.png`, Zelle 15       |
| `\uE016` | `\uE20F` | `endernation:font/tags/ranks/ranks.png`, Zelle 16       |
| `\uE017` | `\uE213` | `endernation:font/tags/logos/logo.png`                  |
| `\uE018` | `\uE210` | `endernation:font/tags/ranks/ehackerlogo.png`           |
| `\uE019` | `\uE211` | `endernation:font/tags/ranks/eherologo.png`             |
| `\uE020` | `\uE212` | `endernation:font/tags/ranks/ekinglogo.png`             |
| `\uE021` | `\uE236` | `enderguns:font/scoreboard/en/coins.png`                |
| `\uE022` | `\uE237` | `enderguns:font/scoreboard/en/deaths.png`               |
| `\uE023` | `\uE238` | `enderguns:font/scoreboard/en/kills.png`                |
| `\uE024` | `\uE234` | `enderguns:font/scoreboard/de/eliminerungen.png`        |
| `\uE025` | `\uE23A` | `enderguns:font/scoreboard/en/next-map.png`             |
| `\uE026` | `\uE230` | `lobby:font/scoreboard/en/ping.png`                     |
| `\uE027` | `\uE232` | `lobby:font/scoreboard/en/rank.png`                     |
| `\uE028` | `\uE22F` | `lobby:font/scoreboard/de/spielzeit.png`                |
| `\uE029` | `\uE231` | `lobby:font/scoreboard/en/playtime.png`                 |
| `\uE030` | `\uE23B` | `endoflife:font/scoreboard/en/farmer.png`               |
| `\uE031` | `\uE23C` | `endoflife:font/scoreboard/de/bauer.png`                |
| `\uE032` | `\uE239` | `enderguns:font/scoreboard/en/kd.png`                   |
| `\uE033` | `\uE21A` | `lobby:font/hotbar/de/inventar.png`                     |
| `\uE034` | `\uE222` | `lobby:font/hotbar/en/inventory.png`                    |
| `\uE035` | `\uE21C` | `lobby:font/hotbar/de/profil.png`                       |
| `\uE036` | `\uE229` | `lobby:font/hotbar/en/profile.png`                      |
| `\uE037` | `\uE224` | `lobby:font/hotbar/en/navigator.png`                    |
| `\uE038` | `\uE219` | `lobby:font/gui/nav_games.png`                          |
| `\uE039` | `\uE217` | `endernation:font/tags/space.png`                       |
| `\uE040` | `\uE218` | `endernation:font/tags/space_split.png`                 |
| `\uE041` | `\uE233` | `enderguns:font/flashbang.png`                          |
| `\uE043` | `\uE225` | `lobby:font/hotbar/en/player-all.png`                   |
| `\uE044` | `\uE223` | `lobby:font/hotbar/en/lobby-switcher.png`               |
| `\uE045` | `\uE226` | `lobby:font/hotbar/en/player-none.png`                  |
| `\uE046` | `\uE227` | `lobby:font/hotbar/en/player-vips-visible.png`          |
| `\uE047` | `\uE228` | `lobby:font/hotbar/en/player-team-visible.png`          |
| `\uE048` | `\uE220` | `lobby:font/hotbar/de/uc/trampolin.png`                 |
| `\uE049` | `\uE22E` | `lobby:font/hotbar/en/uc/trampoline.png`                |
| `\uE050` | `\uE22D` | `lobby:font/hotbar/en/uc/snowball.png`                  |
| `\uE051` | `\uE21F` | `lobby:font/hotbar/de/uc/schneeball.png`                |
| `\uE052` | `\uE22C` | `lobby:font/hotbar/en/uc/partypopper.png`               |
| `\uE053` | `\uE21E` | `lobby:font/hotbar/de/uc/konfettikanone.png`            |
| `\uE054` | `\uE22B` | `lobby:font/hotbar/en/uc/freezecannon.png`              |
| `\uE055` | `\uE21D` | `lobby:font/hotbar/de/uc/frostkanone.png`               |
| `\uE056` | `\uE22A` | `lobby:font/hotbar/en/uc/christmastree.png`             |
| `\uE057` | `\uE221` | `lobby:font/hotbar/de/uc/weihnachtsbaum.png`            |
| `\uE058` | `\uE214` | `endernation:font/tags/logos/endernation-community.png` |
| `\uE059` | `\uE215` | `endernation:font/tags/logos/endoflife.png`             |
| `\uE060` | `\uE216` | `endernation:font/tags/logos/enderguns.png`             |
| `\uE999` | `\uE200` | `endernation:font/tags/ranks/ranks.png`, Zelle 1        |

Die Zeichen aus `font/glyph_E0.png` und `glyph_E9.png` (alte Codepoints) gibt es nicht mehr,
`bedrock/font/glyph_E2.png` deckt den neuen Bereich ab.

### Entfernte Bedrock-Legacy-Mappings

- `geysermc/geyser_mappings.json`: die V1-Basis-Mappings (30 Vanilla-Items mit `legacy` CustomModelData und
  `geyser_custom:eg_*`) sind gelöscht (`e588cda`). Übrig sind nur Definitionen je Java-Grundmaterial (siehe [STRUCTURE.md](STRUCTURE.md#geyser-mappings)), die per
  `item_model` auf das Modell zeigen. Items, die nur über CustomModelData unterscheidbar sind, erscheinen auf Bedrock als
  Vanilla-Item.
- `bedrock/sounds/sound_definitions.json`: die 64 Einträge `minecraft:<name>` und `<name>` sind gelöscht, es bleiben die
  32 neuen Events.

### `geysermc/cmd_registry.json`

Die V1-Legacy-CMD-Registry (31 Einträge), ihr Schema `schemas/geysermc-cmd-registry.schema.json` und der Eintrag in
`scripts/validate-json.mjs` sind gelöscht. Nichts im Release oder in den Plugins liest sie.

## Plugins umbauen

Schlüssel stehen zentral in je einer Klasse; dort ändern, nirgends im Code verstreut.

| Repo                 | Klasse                          | Inhalt                                                                                   |
| -------------------- | ------------------------------- | ---------------------------------------------------------------------------------------- |
| `server/swornguns`   | `PackKeys`                      | Sounds `enderguns:utilities.flashbang`, `enderguns:hitmarker`, Glyphe `\uE233`           |
| `server/enderguns`   | `shop/PackKeys`                 | `enderguns:kill`, `item(<klasse>, <x>)` für `item_model`                                 |
| `server/enderguns`   | `shop/UsedMaterial`             | 28 `item_model` über `PackKeys.item`                                                     |
| `server/lobbysystem` | `hotbar/InventoryItems`         | Hotbar-Glyphen (`\uE21A`, `\uE222` u. a.), dieselben in `lobbysystem_{de,en}.properties` |
| `server/endercore`   | `plugin/identity/IdentityRanks` | `DEFAULT_RANK_GLYPH` = `\uE20F`                                                          |
| `proxy/proxysystem`  | `nick/NickRank`                 | `DEFAULT_RANK_GLYPH` = `\uE20F`                                                          |

### Alte Schlüssel finden

Im Repo (Code, Properties, Ressourcen; `build/` auslassen) und in den Live-Configs, jeweils im Plugin- bzw. Config-Ordner:

```sh
# Glyphen: \uE0xx (auch in YAML/JSON/Properties), 0xE0xx, echtes Zeichen (U+E000-U+E0FF)
grep -rnEi --exclude-dir=build '\\uE0[0-9a-f]{2}|0xE0[0-9a-f]{2}' .
grep -rnP --exclude-dir=build '[\x{E000}-\x{E0FF}]' .

# Sounds mit Namespace
grep -rnE --exclude-dir=build '"?minecraft:(flashbanggg|hitmarker|kill|aa12|spas12|striker|remington870|m1014|m98b|m39|msr|sv98|cz550|mp7|p90|fal|ak47|m16|m9|g17|fiveseven|m1911|deserteagle|waitmusic|never|scare2|ssstik|demonic|notification|report_notification|warn_notification|error_notification)"?' .

# nackte Altnamen in YAML/JSON (Sound-Felder)
grep -rnEi --include=*.yml --include=*.yaml --include=*.json \
  '(sound|gunSound|customGunSound)[^:]*:\s*"?(flashbanggg|hitmarker|kill|aa12|spas12|striker|remington870|m1014|m98b|m39|msr|sv98|cz550|mp7|p90|fal|ak47|m16|m9|g17|fiveseven|m1911|deserteagle|waitmusic|never|scare2|ssstik|demonic|notification|report_notification|warn_notification|error_notification)"?\s*$' .

# alte item_model ohne item/<klasse>/
grep -rnE --exclude-dir=build '"?enderguns:(rocket_launcher|rocket_launcher_ammo|grenade|flashbang|pistol_ammo|m9|g17|five_seven|m1911|desert_eagle|rifle_ammo|mp7|p90|fal|ak_47|m16|shotgun_ammo|m1014|remington_870|striker|spas_12|aa_12|sniper_ammo|cz_550|sv98|msr|m39|m98b)([^a-z0-9_/.]|$)' .
```

Treffer bei kurzen Namen (`m9`, `kill`, `never`) einzeln prüfen; Tests, die alte Werte bewusst als Negativfall
enthalten, sind kein Fehler.

### Live-Config-Schlüssel

| Plugin                       | Schlüssel                                      | Neu                                                                                                                                                                                              |
| ---------------------------- | ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| SwornGuns `config.json`      | `bullet-sound.sound`                           | Bukkit-Name (z. B. `ENTITY_MAGMA_CUBE_JUMP`) oder voller Schlüssel `enderguns:<klasse>.<waffe>`. Ein Name ohne Namespace wird zu `minecraft:<name>`: alte Namen wie `flashbanggg` bleiben stumm. |
| SwornGuns `guns/*.yml`       | `customGunSound` (nur zusammen mit `gunSound`) | `enderguns:<klasse>.<waffe>`; `gunSound` bleibt Bukkit-Name                                                                                                                                      |
| SwornGuns `guns/*.yml`       | `itemModel`, `customModelData`                 | `itemModel`: `enderguns:item/<klasse>/<x>`; `customModelData` wirkt nur auf Java                                                                                                                 |
| LobbySystem Navigator        | `itemModel` je Eintrag                         | Schlüssel aus dem Paket (`java/assets/*/items/`)                                                                                                                                                 |
| EndOfLife                    | `item-model` der Job-Rezepte                   | dito                                                                                                                                                                                             |
| EnderGuns `shop-prices.json` | `item-model`                                   | leer oder Schlüssel aus dem Paket                                                                                                                                                                |
| LuckPerms (Gruppen-Präfixe)  | `prefix.<gewicht>.<white>\uE0xx`               | Codepoint aus der Glyphen-Tabelle, z. B. `admin` `\uE003` → `\uE202`, `default` `\uE016` → `\uE20F`, `cb-owner` `\uE999` → `\uE200`                                                              |

Gültig ist ein Schlüssel `<ns>:<pfad>` genau dann, wenn `java/assets/<ns>/items/<pfad>.json` existiert (Sounds:
Schlüssel in `java/assets/<ns>/sounds.json`).

## Alte Schlüssel löschen

Im Paket (alle gepusht, Branch `ai-refactor`):

| Commit    | Entfernt                                                                                                         |
| --------- | ---------------------------------------------------------------------------------------------------------------- |
| `e588cda` | Java `minecraft/sounds.json` (32 Aliase), Bedrock-Sound-Aliase (64), V1-Basis-Mappings in `geyser_mappings.json` |
| `5906ef6` | `cmd_registry.json`, Schema, Validator-Eintrag                                                                   |

Prüfen, dass nichts Altes mehr da ist:

1. Die grep-Befehle oben liefern in allen Plugin-Repos und Live-Configs keine Treffer (außer begründeten Negativfällen).
2. `pnpm test` und `pnpm format:check` im Paket sind grün.
3. Auf einem Testserver mit neuem Paket: Waffe ausgeben, schießen (Sound, Hitmarker), Flashbang werfen (Overlay),
   Lobby-Hotbar und Rang-Glyphe ansehen. Kästchen, stumme Sounds oder Items ohne Modell zeigen einen übersehenen alten
   Schlüssel.

## Live-Reihenfolge

1. Paket (ab `1.0.6`) und alle Plugins mit neuen Schlüsseln **gleichzeitig** umschalten; es gibt keinen Alias-Übergang.
2. Live-Configs vorher auf neue Schlüssel umstellen (Tabelle oben).
3. Spieler mit gecachtem altem Paket sind betroffen, bis sie es neu laden (Rejoin): neue Schlüssel sind dort stumm bzw.
   ohne Modell.
4. Bereits ausgegebene Items mit altem `item_model` bleiben ohne Modell, bis sie neu ausgegeben werden. Es gibt bewusst
   keine Migration.

## Nicht Teil dieses Pakets

Die Schrift `endextraction:hud` (EndExtraction, `\uE400…`) liegt in einem eigenen Paket und ist von dieser Migration nicht
betroffen.
