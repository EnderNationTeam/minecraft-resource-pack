// Checks geysermc/geyser_mappings.json against the Java base items in scripts/java-base-items.mjs:
// every definition sits under the Java item that carries its model, every (model, Java item) pair has a definition,
// Bedrock identifiers are unique, every Bedrock icon exists in bedrock/textures/item_texture.json, and every pack
// item model is either mapped or listed as without mapping.
// Usage: node scripts/check-geyser-mappings.mjs
// Exits with 1 and prints file + key for every problem.

import { globSync, readFileSync } from "node:fs";
import { JAVA_BASE_ITEMS, WITHOUT_GEYSER_MAPPING } from "./java-base-items.mjs";

const MAPPINGS = "geysermc/geyser_mappings.json";
const ITEM_TEXTURES = "bedrock/textures/item_texture.json";
const BASE_ITEMS = "scripts/java-base-items.mjs";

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

function main() {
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

    if (errors.length > 0) {
        console.error(
            `${errors.length} problem(s):\n${errors.map((e) => `  ${e}`).join("\n")}`,
        );
        process.exitCode = 1;
    } else {
        console.log("geyser mappings valid");
    }
}

main();
