// Source of truth for geysermc/geyser_mappings.json: the Java base item of every pack item model, as the plugins
// set it. Geyser uses a definition only if both the Java item and the item_model component match, so a model needs a
// definition under every Java item that carries it. Change this list together with the plugin that sets the model.
// Checked by scripts/check-geyser-mappings.mjs (part of pnpm test).

/** Item model -> Java items that carry it (the first one gets the plain Bedrock identifier). */
export const JAVA_BASE_ITEMS = {
    // EnderGuns shop/UsedMaterial = SwornGuns stock/guns ("material"); extra stock guns without shop entry:
    // AA-13 (copper_pickaxe), AutoShotgun (netherite_pickaxe), HavySniper (netherite_axe).
    "enderguns:item/pistols/m9": ["minecraft:wooden_shovel"],
    "enderguns:item/pistols/g17": ["minecraft:stone_shovel"],
    "enderguns:item/pistols/five_seven": ["minecraft:golden_shovel"],
    "enderguns:item/pistols/m1911": ["minecraft:iron_shovel"],
    "enderguns:item/pistols/desert_eagle": ["minecraft:diamond_shovel"],
    "enderguns:item/rifles/mp7": ["minecraft:wooden_hoe"],
    "enderguns:item/rifles/p90": ["minecraft:stone_hoe"],
    "enderguns:item/rifles/fal": ["minecraft:golden_hoe"],
    "enderguns:item/rifles/ak_47": ["minecraft:iron_hoe"],
    "enderguns:item/rifles/m16": ["minecraft:diamond_hoe"],
    "enderguns:item/shotguns/m1014": ["minecraft:wooden_pickaxe"],
    "enderguns:item/shotguns/remington_870": ["minecraft:stone_pickaxe"],
    "enderguns:item/shotguns/striker": [
        "minecraft:golden_pickaxe",
        "minecraft:netherite_pickaxe",
    ],
    "enderguns:item/shotguns/spas_12": ["minecraft:iron_pickaxe"],
    "enderguns:item/shotguns/aa_12": [
        "minecraft:diamond_pickaxe",
        "minecraft:copper_pickaxe",
    ],
    "enderguns:item/snipers/cz_550": ["minecraft:wooden_axe"],
    "enderguns:item/snipers/sv98": ["minecraft:stone_axe"],
    "enderguns:item/snipers/msr": ["minecraft:golden_axe"],
    "enderguns:item/snipers/m39": ["minecraft:iron_axe"],
    // iron_axe: LobbySystem navigator entry "enderguns" (storage.json, NavigatorItemModelStep).
    "enderguns:item/snipers/m98b": [
        "minecraft:diamond_axe",
        "minecraft:netherite_axe",
        "minecraft:iron_axe",
    ],
    "enderguns:item/special/flamethrower": ["minecraft:stick"],
    "enderguns:item/special/rocket_launcher": ["minecraft:blaze_rod"],

    // EnderGuns shop/UsedMaterial (shop icon); bought rocket/flamethrower ammo is TNT/nether wart
    // (ShopItems.actualAmmo, SwornGuns consumes ammo by material) and keeps the model.
    "enderguns:item/ammo/pistol_ammo": ["minecraft:gold_nugget"],
    "enderguns:item/ammo/rifle_ammo": ["minecraft:flint"],
    "enderguns:item/ammo/shotgun_ammo": ["minecraft:wheat_seeds"],
    "enderguns:item/ammo/sniper_ammo": ["minecraft:clay_ball"],
    "enderguns:item/ammo/rocket_launcher_ammo": [
        "minecraft:ghast_tear",
        "minecraft:tnt",
    ],
    "enderguns:item/ammo/flamethrower_ammo": [
        "minecraft:redstone",
        "minecraft:nether_wart",
    ],

    // EnderGuns shop/UsedMaterial = SwornGuns stock/projectile. Smoke grenades that still carry the grenade model
    // (ghast_tear) keep their definition until SwornGuns has moved them to smoke_grenade.
    "enderguns:item/utilities/grenade": [
        "minecraft:slime_ball",
        "minecraft:ghast_tear",
    ],
    "enderguns:item/utilities/smoke_grenade": ["minecraft:ghast_tear"],
    "enderguns:item/utilities/flashbang": ["minecraft:glowstone_dust"],
    "enderguns:item/utilities/molotov": ["minecraft:magma_cream"],
    "enderguns:item/utilities/witch_potion": ["minecraft:experience_bottle"],
    "enderguns:item/utilities/medikit": ["minecraft:golden_apple"],
    "enderguns:item/utilities/advanced_medikit": [
        "minecraft:enchanted_golden_apple",
    ],

    // EnderGuns shop/OwnArmor: own armor of the higher tiers, worn via equipment asset (Java) and attachable
    // (Bedrock). Without a definition Bedrock shows the plain armor of the tier.
    "enderguns:item/armor/iron_helmet": ["minecraft:iron_helmet"],
    "enderguns:item/armor/iron_chestplate": ["minecraft:iron_chestplate"],
    "enderguns:item/armor/iron_leggings": ["minecraft:iron_leggings"],
    "enderguns:item/armor/iron_boots": ["minecraft:iron_boots"],
    "enderguns:item/armor/diamond_helmet": ["minecraft:diamond_helmet"],
    "enderguns:item/armor/diamond_chestplate": ["minecraft:diamond_chestplate"],
    "enderguns:item/armor/diamond_leggings": ["minecraft:diamond_leggings"],
    "enderguns:item/armor/diamond_boots": ["minecraft:diamond_boots"],
    "enderguns:item/armor/netherite_helmet": ["minecraft:netherite_helmet"],
    "enderguns:item/armor/netherite_chestplate": [
        "minecraft:netherite_chestplate",
    ],
    "enderguns:item/armor/netherite_leggings": ["minecraft:netherite_leggings"],
    "enderguns:item/armor/netherite_boots": ["minecraft:netherite_boots"],

    // Framework menu icons: commons/server menu/MenuIcon.
    "endernation:item/gui/previous_page": ["minecraft:arrow"],
    "endernation:item/gui/next_page": ["minecraft:arrow"],
    "endernation:item/gui/back": ["minecraft:arrow"],
    "endernation:item/gui/close": ["minecraft:barrier"],
    "endernation:item/gui/info": ["minecraft:book"],
    "endernation:item/gui/confirm": ["minecraft:lime_concrete"],
    "endernation:item/gui/cancel": ["minecraft:red_concrete"],
    // Former keys, for plugins built before the icons moved.
    "endernation:gui/previous_page": ["minecraft:arrow"],
    "endernation:gui/next_page": ["minecraft:arrow"],
    "endernation:gui/back": ["minecraft:arrow"],
    "endernation:gui/close": ["minecraft:barrier"],
    "endernation:gui/info": ["minecraft:book"],
    "endernation:gui/confirm": ["minecraft:lime_concrete"],
    "endernation:gui/cancel": ["minecraft:red_concrete"],

    // EnderGuns trash/TrashBins (tool and shown item are paper); Bedrock holds it as 3D attachable.
    "enderguns:item/objects/trash_bin": ["minecraft:paper"],
    // Former key, still on placed bins and handed out tools until the plugin has switched them.
    "endernation:trash_bin": ["minecraft:paper"],

    // UselessPlugin display/Item (checkpoint coin) and LobbySystem navigator/NavigatorMenu (spawn entry).
    "lobby:item/coin": ["minecraft:sunflower"],
    "lobby:item/navigator/spawn": ["minecraft:lodestone"],
};

/** Pack item models without a Geyser mapping, with the reason; a mapping for them is an error. */
export const WITHOUT_GEYSER_MAPPING = {
    "enderguns:item/special/bullet":
        "no plugin sets it; the SwornGuns bullet is a snowball with custom_model_data 1",
    "enderguns:item/utilities/bandage": "no plugin sets it",
};
