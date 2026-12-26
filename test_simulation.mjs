import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
const match = html.match(/<script id="core">([\s\S]*?)<\/script>/);
assert.ok(match, "core script exists");
const context = {};
vm.runInNewContext(match[1], context);
const core = context.EntangleCore;
assert.ok(core, "EntangleCore exported");

const clean = core.simulateE91({ pairs: 4096, rng: core.mulberry32(7) });
assert.equal(clean.keyAccepted, true, `clean QBER ${clean.qber}`);
assert.ok(clean.siftedCount > 1700 && clean.siftedCount < 2400);
assert.ok(clean.keyBits.length >= 128);

const eve = core.simulateE91({ pairs: 4096, eavesdropper: true, rng: core.mulberry32(7) });
assert.equal(eve.keyAccepted, false, `eve QBER ${eve.qber}`);
assert.ok(eve.qber > 0.11);

const trusted = { lat: 12.9716, lon: 77.5946 };
const away = { lat: trusted.lat + 0.045, lon: trusted.lon + 0.035 };
const awayDistance = core.haversineMeters(trusted, away);
assert.ok(awayDistance > 5000 && awayDistance < 7000, `away distance ${awayDistance}`);
assert.equal(core.haversineMeters(trusted, trusted), 0);

assert.equal(core.decide({ keyAccepted: true, distanceMeters: 0, radiusMeters: 500, amount: 150000, balance: 482650 }).authorised, true);
assert.equal(core.decide({ keyAccepted: true, distanceMeters: awayDistance, radiusMeters: 500, amount: 150000, balance: 482650 }).authorised, false);
assert.equal(core.decide({ keyAccepted: false, distanceMeters: 0, radiusMeters: 500, amount: 150000, balance: 482650 }).authorised, false);

console.log(`PASS clean qber=${(clean.qber * 100).toFixed(1)}% sifted=${clean.siftedCount}`);
console.log(`PASS eavesdropper qber=${(eve.qber * 100).toFixed(1)}% rejected`);
console.log(`PASS wrong-place distance=${Math.round(awayDistance)}m blocked`);
console.log("PASS 3 authorisation outcomes");
