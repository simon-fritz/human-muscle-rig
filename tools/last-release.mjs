// Fetches the last release from GitHub into dist/ and dist-<body>/, every file held to the release's checksums: what
// `pnpm viewer:build` shows and so what is online (ADR 56).
// Usage: node tools/last-release.mjs   (needs unzip, and gh signed in; it replaces no folder that is there already)
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { sumsOf, unpack } from "./archives.mjs";
import { BODIES, filesOf, root } from "./body.mjs";

const run = (command, ...args) => execFileSync(command, args, { cwd: root, stdio: "inherit" });

const scratch = mkdtempSync(join(tmpdir(), "last-release-"));
try {
  run("gh", "release", "download", "--pattern", "human-muscle-rig*.zip", "--dir", scratch); // not the source meshes beside them
  const archives = readdirSync(scratch).map((zip) => {
    const folder = join(scratch, zip.replace(/\.zip$/, ""));
    run("unzip", "-q", "-j", join(scratch, zip), "-d", folder);
    return folder;
  });
  for (const id of BODIES) {
    const own = archives.filter((folder) => existsSync(join(folder, sumsOf(id))));
    if (!own.length) {
      if (id === BODIES[0]) throw new Error(`the last release has no ${sumsOf(id)}`);
      continue; // released without this body
    }
    const { name, release } = filesOf(id);
    const folder = join(root, release);
    if (existsSync(folder)) throw new Error(`${release}/ is there already: move it away to fetch it anew`);
    const count = unpack(own, id, folder);
    const { version } = JSON.parse(readFileSync(join(folder, `${name}.json`), "utf8"));
    console.log(`${release}/: ${name} ${version}, ${count} files`);
  }
} finally {
  rmSync(scratch, { recursive: true, force: true });
}
