import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const deployment = JSON.parse(fs.readFileSync(path.join(root, "deployment.json"), "utf8"));

test("AdVerbatim V2 schema is available on Studionet", async () => {
  const response = await fetch(deployment.rpcUrl, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "gen_getContractSchema", params: [deployment.contractAddress] }) });
  assert.equal(response.ok, true);
  const payload = await response.json();
  assert.equal(payload.error, undefined);
  const text = JSON.stringify(payload.result);
  assert.match(text, /author_cue_campaign/);
  assert.match(text, /append_cue_rule/);
  assert.match(text, /seal_cue_automaton/);
  assert.match(text, /publish_episode_tape/);
  assert.match(text, /run_cue_automaton/);
  assert.match(text, /queue_makegood_tape/);
  assert.match(text, /release_invoice_gate/);
  assert.match(text, /read_cue_automaton/);
  assert.match(text, /read_episode_alignment/);
  assert.match(text, /read_tape_history/);
});
