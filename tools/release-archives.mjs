// Makes what is attached to a release on GitHub, all of it and under its names there: the archives and the files that are
// attached one by one (tools/archives.mjs, ADR 4.4).
// Usage: node tools/release-archives.mjs <folder> [--unreleased]   (needs zip)
//   <folder>       where they go, made if it is not there
//   --unreleased   from unreleased/, to try it; else from dist/ and dist-<body>/, where a release lies
import { mkdirSync } from "node:fs";
import { join, resolve } from "node:path";
import { pack, singles } from "./archives.mjs";
import { BODIES, filesOf, root } from "./body.mjs";

const [out] = process.argv.slice(2).filter((arg) => !arg.startsWith("--"));
if (!out) {
  console.error("usage: node tools/release-archives.mjs <folder> [--unreleased]");
  process.exit(64);
}
const from = process.argv.includes("--unreleased") ? "dist" : "release";
mkdirSync(resolve(out), { recursive: true });
for (const id of BODIES)
  for (const make of [pack, singles])
    for (const file of make(join(root, filesOf(id)[from]), id, resolve(out))) console.log(file);
