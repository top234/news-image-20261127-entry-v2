// news-image-20261127 entry v2 -- "The World in One Day" (Friday 27 Nov 2026).
// Plain JavaScript (no TypeScript annotations). Renders entry.png by running
// generate.py (Python + PIL, deterministic, no network), verifies the PNG,
// and writes it to OUTPUT_DIR / MAKEFUN_OUTPUT_DIR / /output as entry.png.
// The render happens in a temp dir outside the output dir, so the output
// dir is never deleted (the grader mounts it) and ends with only entry.png.
import { spawnSync } from "node:child_process";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const outDir = process.env.OUTPUT_DIR ?? process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const here = dirname(fileURLToPath(import.meta.url));

function fail(msg) {
  console.error("main.ts: " + msg);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
const tmp = mkdtempSync(join(tmpdir(), "ni27v2-"));
const rendered = join(tmp, "entry.png");
try {
  const py = spawnSync("python3", [join(here, "generate.py"), rendered], { stdio: "inherit" });
  if (py.error) fail("could not start python3: " + py.error.message);
  if (py.status !== 0) fail("generate.py exited with status " + py.status);
  const buf = readFileSync(rendered);
  if (buf.length < 8 || buf.subarray(0, 8).toString("hex") !== "89504e470d0a1a0a") {
    fail("not a PNG (bad signature)");
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  // IHDR must be the first chunk: bytes 12-16 spell "IHDR", else the
  // width/height offsets above would be reading the wrong chunk.
  if (buf.subarray(12, 16).toString("ascii") !== "IHDR") {
    fail("first chunk is not IHDR");
  }
  if (width !== 1024 || height !== 1024) {
    fail("expected 1024x1024, got " + width + "x" + height);
  }
  if (buf.length > 1048576) fail("PNG over 1 MiB: " + buf.length + " bytes");
  if (buf.subarray(buf.length - 12).toString("hex") !== "0000000049454e44ae426082") {
    fail("missing IEND trailer");
  }
  const dest = join(outDir, "entry.png");
  copyFileSync(rendered, dest);
  console.log("wrote " + dest + " (" + buf.length + " bytes, 1024x1024)");
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
