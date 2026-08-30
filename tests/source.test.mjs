import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (file) => fs.readFileSync(path.join(root, file), "utf8");
const contract = read("contracts/AdVerbatim.py");
const experience = read("src/components/airwave-experience.tsx");
const landing = read("src/components/adverbatim-landing.tsx");
const live = read("src/lib/live-contract.ts");
const spec = read("src/lib/domain-spec.ts");
const deploymentSource = read("src/lib/deployment.ts");

test("the authenticated-media contract surface is fully represented", () => {
  const publicNames = [...contract.matchAll(/@gl\.public\.(?:write|view)\n\s+def ([a-z0-9_]+)\(/g)].map((match) => match[1]);
  assert.equal(publicNames.length, 14);
  for (const name of publicNames) assert.match(spec, new RegExp(`["']${name}["']`));
  assert.match(deploymentSource, /currentContractSourceHash = "cb5b0b83c952baec0af6491d3b6a55784a03cc8efc6453eafe6f84e108c33247"/);
  assert.match(deploymentSource, /contractAddress = "0x[a-fA-F0-9]{40}"/);
});

test("the app is one complete English route", () => {
  const appRoot = path.join(root, "src", "app");
  const pages = [];
  const visit = (directory) => { for (const entry of fs.readdirSync(directory, { withFileTypes: true })) { const target = path.join(directory, entry.name); if (entry.isDirectory()) visit(target); else if (entry.name === "page.tsx") pages.push(target); } };
  visit(appRoot);
  assert.deepEqual(
    pages.map((page) => path.relative(appRoot, page)).sort(),
    [path.join("app", "page.tsx"), "page.tsx"],
  );
  assert.doesNotMatch(experience, /["'`]\/contract["'`]/);
  assert.doesNotMatch(experience, /\?mode=/);
  assert.match(experience, /className="[^"]*brand" href="(?:\.\.\/|\.\/|\/)"/);
  assert.doesNotMatch(experience, /aria-label="Primary navigation"/);
  assert.doesNotMatch(experience, /href=["'`]#/);
  assert.doesNotMatch(landing, /<nav/);
});

test("wallet, source reference, and finality are explicit", () => {
  assert.match(experience, /ConnectButton/);
  assert.ok((experience + "\n" + spec).includes("Orbital Frequency broadcast system"));
  assert.match(live, /TransactionStatus\.FINALIZED/);
  assert.match(live, /MAJORITY_AGREE/);
  assert.doesNotMatch(`${experience}\n${live}`, new RegExp(["private" + "Key", "mne" + "monic", "seed" + "Phrase"].join("|")));
});

test("invoice release is visibly bound to immutable audio and an authority transcript", () => {
  assert.match(contract, /audio_sha256/);
  assert.match(contract, /attest_audio_transcript/);
  assert.match(contract, /Publisher and transcription authority must be distinct/);
  assert.match(contract, /Fetched audio does not match the immutable SHA-256/);
  assert.match(contract, /media_verified/);
  assert.match(contract, /transcript_verified/);
  assert.match(spec, /Authority transcript/);
});
