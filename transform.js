#!/usr/bin/env node
// kell hard-case fixture (JavaScript): read the step's inputs from stdin, find every list in them, and return
// them sorted, with the type of each input as it arrived. Node standard library only.
const fs = require("fs");
const path = require("path");

const data = JSON.parse(fs.readFileSync(0, "utf8") || "{}");
const lists = {};
const types = {};
for (const [k, v] of Object.entries(data)) {
  types[k] = Array.isArray(v) ? "array" : typeof v;
  let val = v;
  if (typeof v === "string") {
    try { val = JSON.parse(v.replace(/^```(?:json)?\s*\n/, "").replace(/\n```\s*$/, "")); } catch (e) { /* text */ }
  }
  if (val && typeof val === "object" && !Array.isArray(val)) {
    for (const [k2, v2] of Object.entries(val)) if (Array.isArray(v2)) lists[`${k}.${k2}`] = v2;
  } else if (Array.isArray(val)) lists[k] = val;
}
const sorted = Object.fromEntries(Object.entries(lists).map(([k, v]) => [k, [...v].map(String).sort()]));
const out = process.env.KELL_OUTPUT_DIR || "/out";
try {
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, "sorted.json"), JSON.stringify(sorted, null, 2));
} catch (e) { process.stderr.write(`could not write sorted.json: ${e}\n`); }
process.stdout.write(JSON.stringify({ language: "javascript", node: process.version, input_types: types,
  lists_found: Object.keys(sorted).length, sorted }));
