// Checks geysermc/geyser_mappings.json against the Java base items in scripts/java-base-items.mjs:
// every definition sits under the Java item that carries its model, every (model, Java item) pair has a definition,
// Bedrock identifiers are unique, every Bedrock icon exists in bedrock/textures/item_texture.json, and every pack
// item model is either mapped or listed as without mapping.
// With --uses, it also reads plugin configs (JSON files or folders, e.g. the SwornGuns stock or the lobby storage.json):
// every object there with "itemModel" or "model" and a Java item ("material" or "item") must be a pair of java-base-items.mjs,
// otherwise Bedrock shows the plain Java item.
// Usage: node scripts/check-geyser-mappings.mjs [--uses <file-or-folder>]...
// Exits with 1 and prints file + key for every problem.

import { globSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { JAVA_BASE_ITEMS, WITHOUT_GEYSER_MAPPING } from "./java-base-items.mjs";

const MAPPINGS = "geysermc/geyser_mappings.json";
const ITEM_TEXTURES = "bedrock/textures/item_texture.json";
const BASE_ITEMS = "scripts/java-base-items.mjs";
const ATTACHABLES = "bedrock/attachables";
const ARMOR_ITEM = /_(helmet|chestplate|leggings|boots)$/;

const errors = [];

function fail(file, key, message) {
    errors.push(`${file} ${key}: ${message}`);
}

function readJson(file) {
    return JSON.parse(readFileSync(file, "utf8"));
}

/** Geyser's default icon: the Bedrock identifier with ":" -> "." and "/" -> "_". */
function iconOf(definition) {
    return (
        definition.bedrock_options?.icon ??
        definition.bedrock_identifier.replace(":", ".").replaceAll("/", "_")
    );
}

/** Item models of the pack's own item definitions: java/assets/<ns>/items/<path>.json -> <ns>:<path>. */
function packItemModels() {
    return globSync("java/assets/*/items/**/*.json")
        .map((file) => file.split("/"))
        .filter(([, , namespace]) => namespace !== "minecraft")
        .map(
            ([, , namespace, , ...path]) =>
                `${namespace}:${path.join("/").replace(/\.json$/, "")}`,
        );
}

/** Bedrock draws a worn custom item only through its attachable; without one the armor would be invisible. */
function checkAttachable(key, identifier) {
    const file = `${ATTACHABLES}/${identifier.replace(":", ".").replaceAll("/", "_")}.json`;
    const found =
        statSync(file, { throwIfNoEntry: false }) &&
        readJson(file)["minecraft:attachable"]?.description?.identifier;
    if (found !== identifier) {
        fail(MAPPINGS, key, `armor without attachable ${file}`);
    }
}

/** Definitions under the wrong Java item, duplicate identifiers, missing icons; returns the mapped pairs. */
function checkDefinitions(mappings, icons) {
    const mapped = new Set();
    const identifiers = new Set();
    for (const [javaItem, definitions] of Object.entries(mappings.items)) {
        for (const [i, definition] of definitions.entries()) {
            const key = `items.${javaItem}[${i}]`;
            const { model, bedrock_identifier: identifier } = definition;
            if (identifiers.has(identifier)) {
                fail(
                    MAPPINGS,
                    key,
                    `bedrock_identifier "${identifier}" is used twice`,
                );
            }
            identifiers.add(identifier);
            if (!icons.has(iconOf(definition))) {
                fail(
                    MAPPINGS,
                    key,
                    `icon "${iconOf(definition)}" missing in ${ITEM_TEXTURES}`,
                );
            }
            if (ARMOR_ITEM.test(javaItem)) checkAttachable(key, identifier);
            if (!model) continue;
            mapped.add(`${model} ${javaItem}`);
            const bases = JAVA_BASE_ITEMS[model];
            if (model in WITHOUT_GEYSER_MAPPING) {
                fail(
                    MAPPINGS,
                    key,
                    `"${model}" has no mapping: ${WITHOUT_GEYSER_MAPPING[model]}`,
                );
            } else if (!bases) {
                fail(MAPPINGS, key, `"${model}" missing in ${BASE_ITEMS}`);
            } else if (!bases.includes(javaItem)) {
                fail(
                    MAPPINGS,
                    key,
                    `"${model}" is set on ${bases.join(", ")}, not on ${javaItem}`,
                );
            }
        }
    }
    return mapped;
}

/** The paths after every --uses argument. */
function usesArguments(args) {
    const paths = [];
    for (let i = 0; i < args.length; i++) {
        if (args[i] !== "--uses") {
            fail(
                "arguments",
                args[i],
                "unknown argument (expected --uses <path>)",
            );
        } else if (i + 1 >= args.length) {
            fail("arguments", "--uses", "path missing");
        } else {
            paths.push(args[++i]);
        }
    }
    return paths;
}

/** The JSON files of a path: the file itself or every *.json below a folder. */
function jsonFiles(path) {
    if (!statSync(path, { throwIfNoEntry: false })) {
        fail(path, "--uses", "not found");
        return [];
    }
    return statSync(path).isDirectory()
        ? globSync("**/*.json", { cwd: path })
              .sort()
              .map((file) => join(path, file))
        : [path];
}

/** "DIAMOND_AXE", "diamond_axe" or "minecraft:diamond_axe" -> "minecraft:diamond_axe". */
function javaItemId(name) {
    const lower = name.trim().toLowerCase();
    return lower.includes(":") ? lower : `minecraft:${lower}`;
}

/** Every (item model, Java item) pair in a JSON value, with its JSON path. */
function* modelUses(node, path) {
    if (Array.isArray(node)) {
        for (const [i, child] of node.entries()) {
            yield* modelUses(child, `${path}[${i}]`);
        }
        return;
    }
    if (node === null || typeof node !== "object") return;
    const item = node.material ?? node.item;
    const model = node.itemModel ?? node.model;
    if (typeof model === "string" && typeof item === "string") {
        yield { path, model, javaItem: javaItemId(item) };
    }
    for (const [key, child] of Object.entries(node)) {
        yield* modelUses(child, path ? `${path}.${key}` : key);
    }
}

/** Checks the pairs used by plugin configs against JAVA_BASE_ITEMS; returns how many were checked. */
function checkUses(paths) {
    let count = 0;
    for (const file of paths.flatMap(jsonFiles)) {
        let data;
        try {
            data = readJson(file);
        } catch (error) {
            fail(file, "", `cannot parse: ${error.message}`);
            continue;
        }
        for (const { path, model, javaItem } of modelUses(data, "")) {
            count++;
            if (!(JAVA_BASE_ITEMS[model] ?? []).includes(javaItem)) {
                fail(
                    file,
                    path || "/",
                    `"${model}" on ${javaItem} has no Geyser mapping (add ${javaItem} to it in ${BASE_ITEMS})`,
                );
            }
        }
    }
    return count;
}

function main() {
    const uses = usesArguments(process.argv.slice(2));
    const mappings = readJson(MAPPINGS);
    const icons = new Set(Object.keys(readJson(ITEM_TEXTURES).texture_data));
    const mapped = checkDefinitions(mappings, icons);

    for (const [model, bases] of Object.entries(JAVA_BASE_ITEMS)) {
        for (const javaItem of bases) {
            if (!mapped.has(`${model} ${javaItem}`)) {
                fail(
                    MAPPINGS,
                    `items.${javaItem}`,
                    `no definition for "${model}" (${BASE_ITEMS})`,
                );
            }
        }
    }

    const packModels = new Set(packItemModels());
    for (const model of packModels) {
        if (!(model in JAVA_BASE_ITEMS) && !(model in WITHOUT_GEYSER_MAPPING)) {
            fail(
                BASE_ITEMS,
                model,
                "pack item model without Java base item (or reason in WITHOUT_GEYSER_MAPPING)",
            );
        }
    }
    for (const model of [
        ...Object.keys(JAVA_BASE_ITEMS),
        ...Object.keys(WITHOUT_GEYSER_MAPPING),
    ]) {
        if (!packModels.has(model))
            fail(BASE_ITEMS, model, "no item definition in java/assets");
    }

    const usesChecked = checkUses(uses);

    if (errors.length > 0) {
        console.error(
            `${errors.length} problem(s):\n${errors.map((e) => `  ${e}`).join("\n")}`,
        );
        process.exitCode = 1;
    } else {
        console.log(
            uses.length > 0
                ? `geyser mappings valid (${usesChecked} config pair(s) checked)`
                : "geyser mappings valid",
        );
    }
}

main();
