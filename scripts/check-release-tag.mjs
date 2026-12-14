// Release guard: the Git tag must name the pack version, so a release never ships a pack with another version.
// Checks tag (without leading "v") = package.json version = bedrock/manifest.json header.version.
// Usage: node scripts/check-release-tag.mjs <tag>   (e.g. v1.0.6; in GitHub Actions: $GITHUB_REF_NAME)
// Exits with 1 and prints file + key on a mismatch.

import { readFileSync } from "node:fs";

const tag = process.argv[2] ?? "";
const readJson = (file) => JSON.parse(readFileSync(file, "utf8"));

const tagVersion = tag.replace(/^v/, "");
const packageVersion = readJson("package.json").version;
const manifestVersion = (
    readJson("bedrock/manifest.json").header?.version ?? []
).join(".");

const errors = [];
if (!/^\d+\.\d+\.\d+$/.test(tagVersion))
    errors.push(
        `tag ${JSON.stringify(tag)}: expected v<major>.<minor>.<patch>`,
    );
if (tagVersion !== packageVersion)
    errors.push(
        `package.json version: ${packageVersion} differs from tag ${JSON.stringify(tag)}`,
    );
if (tagVersion !== manifestVersion)
    errors.push(
        `bedrock/manifest.json header.version: ${manifestVersion} differs from tag ${JSON.stringify(tag)}`,
    );

if (errors.length) {
    for (const error of errors) console.error(error);
    process.exit(1);
}
console.log(`Tag ${tag} matches pack version ${packageVersion}.`);
