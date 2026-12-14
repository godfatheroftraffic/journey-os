"""Tests for FullJourney outcome wiring (stdlib unittest).

Run:  python3 -m unittest discover -s journeyos/fulljourney/tests -v
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))

import cohort_ltv  # noqa: E402
import outcome_map  # noqa: E402
from graph import GraphError, build_graph, validate_graph  # noqa: E402

FIXTURE = MOD / "fixtures" / "fulljourney_lifecycle.json"


def fixture() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def one_customer() -> dict:
    return fixture()["customers"][0]


class MappingTests(unittest.TestCase):
    def test_every_mapped_target_is_in_the_frozen_vocabulary(self):
        vocab = set(outcome_map.canonical_vocabulary())
        for raw, (target, _cls, _note) in outcome_map.MAPPING.items():
            if target is None:
                continue
            with self.subTest(raw=raw):
                self.assertIn(target, vocab)

    def test_drift_guard_is_not_vacuous(self):
        # falsify the mapping and prove the guard fires
        original = dict(outcome_map.MAPPING)
        try:
            outcome_map.MAPPING["charge_succeeded"] = ("purchase_completed", outcome_map.EMIT, "bad")
            with self.assertRaises(SystemExit):
                outcome_map.assert_no_drift()
        finally:
            outcome_map.MAPPING.clear()
            outcome_map.MAPPING.update(original)
        outcome_map.assert_no_drift()

    def test_subject_key_is_a_hash_never_the_raw_ref(self):
        c = one_customer()
        raw_event = c["events"][0]
        doc = outcome_map.build_outcome_event("restore", c["customer_ref"], raw_event)
        self.assertEqual(len(doc["subject_key"]), 64)
        self.assertEqual(doc["subject_type"], "contact_hash")
        self.assertNotIn(c["customer_ref"], json.dumps(doc))

    def test_enrich_only_facts_never_become_events(self):
        raw = {
            "type": "refund_issued",
            "event_id": "x1",
            "occurred_at": "2026-07-02T10:00:00Z",
            "amount_usd": 99.0,
            "acquisition": {},
        }
        self.assertIsNone(outcome_map.build_outcome_event("restore", "fj_x", raw))

    def test_kept_cycle_without_a_settled_charge_is_not_revenue(self):
        raw = {
            "type": "continuity_kept",
            "event_id": "x2",
            "occurred_at": "2026-07-02T10:00:00Z",
            "settled": False,
            "cycle_number": 3,
        }
        self.assertIsNone(outcome_map.build_outcome_event("restore", "fj_x", raw))
        raw["settled"] = True
        doc = outcome_map.build_outcome_event("restore", "fj_x", raw)
        self.assertEqual(doc["outcome"], "renewal_succeeded")

    def test_renewal_events_carry_value_cycle_and_no_postback(self):
        raw = {
            "type": "charge_succeeded",
            "event_id": "x3",
            "occurred_at": "2026-07-02T10:00:00Z",
            "amount_usd": 99.0,
            "cycle_number": 2,
        }
        doc = outcome_map.build_outcome_event("restore", "fj_x", raw)
        self.assertEqual(doc["value"], 99.0)
        self.assertEqual(doc["currency"], "USD")
        self.assertEqual(doc["cycle_number"], 2)
        self.assertFalse(doc["postback_eligible"])
        self.assertEqual(doc["source"], "fulljourney")

    def test_unknown_reason_code_is_refused(self):
        raw = {
            "type": "charge_declined",
            "event_id": "x4",
            "occurred_at": "2026-07-02T10:00:00Z",
            "amount_usd": 99.0,
            "cycle_number": 2,
            "reason_code": "crypto_declined",
        }
        with self.assertRaises(ValueError):
            outcome_map.build_outcome_event("restore", "fj_x", raw)

    def test_cohort_id_is_tenant_scoped(self):
        acq = one_customer()["acquisition"]
        self.assertNotEqual(
            outcome_map.cohort_id("restore", acq), outcome_map.cohort_id("justanswer", acq)
        )


class GraphTests(unittest.TestCase):
    def _graph(self):
        doc = fixture()
        site = doc["site_id"]
        acqs = {outcome_map.cohort_id(site, c["acquisition"]): c["acquisition"] for c in doc["customers"]}
        events = []
        for c in doc["customers"][:60]:
            for raw in c["events"]:
                doc_ev = outcome_map.build_outcome_event(site, c["customer_ref"], raw)
                if doc_ev:
                    events.append({**doc_ev, "_acquisition": c["acquisition"]})
        return build_graph(site, acqs.values(), events)

    def test_graph_is_valid_and_aggregate(self):
        report = validate_graph(self._graph())
        self.assertTrue(report["valid"])
        self.assertEqual(report["person_level_attributes"], 0)

    def test_edges_reference_existing_nodes(self):
        graph = self._graph()
        ids = {n["id"] for n in graph["nodes"]}
        for edge in graph["edges"]:
            self.assertIn(edge["from"], ids)
            self.assertIn(edge["to"], ids)

    def test_foreign_site_id_is_rejected(self):
        graph = copy.deepcopy(self._graph())
        graph["nodes"][0]["site_id"] = "someone_else"
        with self.assertRaises(GraphError):
            validate_graph(graph)

    def test_person_attribute_is_rejected(self):
        graph = copy.deepcopy(self._graph())
        graph["nodes"][0]["attributes"]["email"] = "a@b.co"
        with self.assertRaises(GraphError):
            validate_graph(graph)

    def test_cycle_is_rejected(self):
        graph = copy.deepcopy(self._graph())
        a = graph["edges"][0]
        graph["edges"].append(
            {"from": a["to"], "to": a["from"], "kind": "progressed_to", "site_id": graph["site_id"], "occurrences": 1}
        )
        with self.assertRaises(GraphError):
            validate_graph(graph)

    def test_reactivation_loop_is_allowed(self):
        graph = copy.deepcopy(self._graph())
        graph["edges"].append(
            {
                "from": "life:reactivated:cohort_x",
                "to": "life:subscription_cancelled:cohort_x",
                "kind": "reactivated_from",
                "site_id": graph["site_id"],
                "occurrences": 1,
            }
        )
        for node_id in ("life:reactivated:cohort_x", "life:subscription_cancelled:cohort_x"):
            graph["nodes"].append({"id": node_id, "type": "lifecycle_state", "site_id": graph["site_id"], "attributes": {}})
        self.assertTrue(validate_graph(graph)["valid"])


class CohortLtvTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = cohort_ltv.build_cohorts(fixture()["customers"])
        cls.feed = cohort_ltv.targetiq_feed(cls.doc)

    def test_cohorts_cover_every_customer(self):
        self.assertEqual(self.doc["totals"]["customers"], len(fixture()["customers"]))
        self.assertEqual(
            sum(c["customers"] for c in self.doc["cohorts"]), self.doc["totals"]["customers"]
        )

    def test_projected_ltv_is_bounded_by_the_plan(self):
        for c in self.doc["cohorts"]:
            self.assertLessEqual(c["expected_cycles_12mo"], 12.0 + 1e-9)
            self.assertGreaterEqual(c["expected_cycles_12mo"], 1.0)

    def test_small_cohorts_are_shrunk_toward_the_site_prior(self):
        prior = self.doc["site_priors"]["cycle2_rate"]
        tiny = [c for c in self.doc["cohorts"] if c["cycle2"]["attempts"] <= 2]
        for c in tiny:
            self.assertLess(abs(c["cycle2"]["rate"] - prior), 0.5)

    def test_thin_cohorts_are_labelled_thin(self):
        for c in self.doc["cohorts"]:
            expected = "measured" if c["cycle2"]["attempts"] >= 20 else "thin"
            self.assertEqual(c["evidence_grade"], expected)

    def test_cluster_rollup_reconciles_and_carries_the_thin_cohorts(self):
        clusters = self.doc["cluster_cohorts"]
        self.assertTrue(clusters)
        self.assertEqual(sum(c["customers"] for c in clusters), self.doc["totals"]["customers"])
        measured = [c for c in clusters if c["evidence_grade"] == "measured"]
        self.assertTrue(measured, "clusters should pool enough volume to be measured")
        for c in clusters:
            self.assertTrue(c["cluster_key"].startswith("ctx_"))

    def test_feed_is_keyed_by_env_id_and_matches_contexts(self):
        self.assertEqual(self.feed["join_key"], "env_id")
        self.assertTrue(self.feed["rows"])
        envs = {c["env_id"] for c in self.doc["cohorts"]}
        self.assertEqual({r["env_id"] for r in self.feed["rows"]}, envs)

    def test_quality_labels_are_from_the_allowed_set(self):
        allowed = {"premium", "solid", "marginal", "churn_prone", "unranked"}
        for c in self.doc["cohorts"]:
            self.assertIn(c["quality_label"], allowed)


class EndToEndTests(unittest.TestCase):
    def test_run_writes_proofs_and_all_events_come_from_the_vocabulary(self):
        import run as runner

        summary = runner.run()
        vocab = set(outcome_map.canonical_vocabulary())
        proofs = MOD / "proofs"
        lines = [
            json.loads(line)
            for line in (proofs / "oN8-outcome-events.jsonl").read_text().splitlines()
            if line.strip()
        ]
        self.assertTrue(lines)
        self.assertTrue(all(e["outcome"] in vocab for e in lines))
        self.assertEqual(summary["counts"]["canonical_events_emitted"], len(lines))
        self.assertTrue(summary["graph"]["valid"])
        self.assertFalse(summary["policy"]["raw_pii_present"])
        for e in lines:
            self.assertFalse(e["postback_eligible"])


if __name__ == "__main__":
    unittest.main()
