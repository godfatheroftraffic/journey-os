// Validate the FullJourney-derived event stream against the frozen TargetIQ
// outcome contract (shape + policy). Proof only: reads, never writes upstream.
//
//   node journeyos/fulljourney/tools/validate_outcome_stream.mjs \
//        --json journeyos/fulljourney/proofs/oN8-outcome-validation.json

import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { evaluateDoc } from "../../../targetiq/schemas/validate.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "../../..");
const STREAM = join(ROOT, "journeyos/fulljourney/proofs/oN8-outcome-events.jsonl");

const args = process.argv.slice(2);
const jsonIdx = args.indexOf("--json");
const jsonOut = jsonIdx >= 0 ? args[jsonIdx + 1] : null;

if (!existsSync(STREAM)) {
  console.error(`missing stream: ${STREAM}`);
  process.exit(2);
}

const lines = readFileSync(STREAM, "utf8").split("\n").filter((l) => l.trim());
const verdicts = { ACCEPT: 0, DROP: 0, REJECT: 0 };
const byOutcome = {};
const failures = [];

for (const [i, line] of lines.entries()) {
  const doc = JSON.parse(line);
  const r = evaluateDoc("outcome", doc);
  verdicts[r.verdict] = (verdicts[r.verdict] ?? 0) + 1;
  byOutcome[doc.outcome] = byOutcome[doc.outcome] ?? { ACCEPT: 0, DROP: 0, REJECT: 0 };
  byOutcome[doc.outcome][r.verdict] += 1;
  if (r.verdict !== "ACCEPT") {
    failures.push({
      line: i + 1,
      outcome_id: doc.outcome_id,
      verdict: r.verdict,
      errors: r.schemaErrors,
      drops: r.policyDrops.map((d) => `${d.rule} ${d.where}`),
    });
  }
}

const ok = failures.length === 0;
console.log(
  `${ok ? "PASS" : "FAIL"}  ${lines.length} events | ACCEPT=${verdicts.ACCEPT} DROP=${verdicts.DROP} REJECT=${verdicts.REJECT}`,
);
for (const [outcome, v] of Object.entries(byOutcome).sort()) {
  console.log(`  ${outcome.padEnd(24)} ACCEPT=${v.ACCEPT} DROP=${v.DROP} REJECT=${v.REJECT}`);
}
for (const f of failures.slice(0, 10)) {
  console.log(`  line ${f.line} ${f.verdict} ${f.outcome_id} — ${[...f.errors, ...f.drops].join("; ")}`);
}

if (jsonOut) {
  writeFileSync(
    jsonOut,
    JSON.stringify(
      {
        generated_at: new Date().toISOString(),
        node: process.version,
        stream: "journeyos/fulljourney/proofs/oN8-outcome-events.jsonl",
        contract: "targetiq/schemas/TargetIQ_outcome-event.schema.json",
        events: lines.length,
        verdicts,
        by_outcome: byOutcome,
        failures,
        result: ok ? "PASS" : "FAIL",
      },
      null,
      2,
    ),
  );
  console.log(`evidence written: ${jsonOut}`);
}

process.exit(ok ? 0 : 1);
