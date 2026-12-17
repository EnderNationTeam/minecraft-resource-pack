// Bedrock clients keep a downloaded pack by UUID and version: a pack with new content under an old version is never
// loaded again. So if bedrock/ or bedrock-mobile/ changed since the last release tag (v*), the version in package.json
// (= both manifests, see check-pack.mjs) must differ from that tag.
// Needs the tags (CI: checkout with fetch-depth 0); without any tag it only prints a note.
// Usage: node scripts/check-bedrock-version.mjs
// Exits with 1 and prints the tag and the version on a problem.

import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";

const BEDROCK_FOLDERS = ["bedrock", "bedrock-mobile"];

function git(...args) {
    return execFileSync("git", args, {
        encoding: "utf8",
        stdio: ["ignore", "pipe", "ignore"],
    }).trim();
}

function lastReleaseTag() {
    try {
        return git("describe", "--tags", "--abbrev=0", "--match", "v*");
    } catch {
        return "";
    }
}

/** True if a Bedrock folder differs between the tag and the working tree. */
function bedrockChangedSince(tag) {
    try {
        git("diff", "--quiet", tag, "--", ...BEDROCK_FOLDERS);
        return false;
    } catch {
        return true;
    }
}

const tag = lastReleaseTag();
const version = JSON.parse(readFileSync("package.json", "utf8")).version;
if (!tag) {
    console.log(
        "no release tag found (shallow clone?), Bedrock version not checked",
    );
} else if (bedrockChangedSince(tag) && `v${version}` === tag) {
    console.error(
        `package.json version ${version}: ${BEDROCK_FOLDERS.join("/, ")}/ changed since ${tag}, raise the version ` +
            "(package.json and both manifest.json), otherwise Bedrock clients keep the old pack",
    );
    process.exit(1);
} else {
    console.log(`Bedrock version ${version} fits the last release ${tag}`);
}
