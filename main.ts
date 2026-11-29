// Entry for the 29 November 2026 world-news image bounty.
//
// The front page itself is already drawn: build_image.py turns the
// checked story list in news_data.json into entry.png, a 1024x1024
// picture for Sunday 29 November 2026. All this script does is hand
// that one file, unchanged, to wherever the grader looks for it.
// Nothing is fetched and nothing random happens, so running it twice
// leaves two identical files.
//
// Try it locally with:  MAKEFUN_OUTPUT_DIR=out node main.ts

import * as fs from "node:fs";
import * as path from "node:path";
import { fileURLToPath } from "node:url";

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const destinationDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const sourcePath = path.join(scriptDir, "entry.png");
const destinationPath = path.join(destinationDir, "entry.png");

fs.mkdirSync(destinationDir, { recursive: true });

const picture = fs.readFileSync(sourcePath);
const size = picture.length;
if (size < 1) {
  throw new Error("entry.png is empty, refusing to hand over a blank file");
}
if (size > 1024 * 1024) {
  throw new Error(`entry.png is ${size} bytes, over the 1 MiB limit`);
}

fs.writeFileSync(destinationPath, picture);
console.log(`entry.png (${size} bytes) copied to ${destinationPath}`);
