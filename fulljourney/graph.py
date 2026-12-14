"""Outcome-graph assembly + invariants.

The graph is aggregate on purpose. Nodes are acquisition cohorts, lifecycle
states and the economic outcome they contributed to; a customer is never a node.
That is what makes it safe to hand to TargetIQ: the only thing it can learn is
"supply pattern X produced lifecycle Y", which is exactly the question, and it
cannot learn anything about a person.

Invariants enforced here (a graph that fails any of them is not written):

1. every node id is unique;
2. every edge endpoint exists as a node;
3. every node and edge carries the same ``site_id`` (tenant isolation);
4. the graph is acyclic, except edges of kind ``reactivated_from`` — the one
   legitimate loop (a cancelled customer who comes back);
5. no node attribute key looks like a person or a health fact.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Set

from outcome_map import cohort_node, economic_node, lifecycle_node, to_edges

LOOP_KINDS = {"reactivated_from"}

FORBIDDEN_ATTR_FRAGMENTS = (
    "email",
    "phone",
    "name",
    "address",
    "ssn",
    "dob",
    "bmi",
    "condition",
    "medication",
    "diagnos",
    "patient",
)


class GraphError(ValueError):
    pass


def build_graph(site_id: str, acquisitions: Iterable[Mapping[str, Any]], events: Iterable[Mapping[str, Any]]) -> Dict[str, Any]:
    """Aggregate canonical events into cohort -> lifecycle -> economics."""
    nodes: Dict[str, Dict[str, Any]] = {}
    edges: Dict[tuple, Dict[str, Any]] = {}

    for acq in acquisitions:
        node = cohort_node(site_id, acq)
        nodes[node["id"]] = node
        econ = economic_node(site_id, acq)
        nodes[econ["id"]] = econ

    for ev in events:
        acq = ev.get("_acquisition") or {}
        canonical = ev["outcome"]
        life = lifecycle_node(site_id, canonical, acq)
        nodes[life["id"]] = life
        for edge in to_edges(site_id, acq, canonical, ev["occurred_at"], ev.get("value")):
            key = (edge["from"], edge["to"], edge["kind"])
            if key in edges:
                existing = edges[key]
                existing["occurrences"] = existing.get("occurrences", 1) + 1
                if edge.get("value_usd") is not None:
                    existing["value_usd"] = round(
                        float(existing.get("value_usd", 0.0)) + float(edge["value_usd"]), 2
                    )
            else:
                edges[key] = {**edge, "occurrences": 1}

    return {
        "graph_version": "1.0",
        "site_id": site_id,
        "nodes": sorted(nodes.values(), key=lambda n: n["id"]),
        "edges": sorted(edges.values(), key=lambda e: (e["from"], e["to"], e["kind"])),
    }


def validate_graph(graph: Mapping[str, Any]) -> Dict[str, Any]:
    ids: Set[str] = set()
    for node in graph.get("nodes", []):
        if node["id"] in ids:
            raise GraphError(f"duplicate node id {node['id']}")
        ids.add(node["id"])
        if node.get("site_id") != graph.get("site_id"):
            raise GraphError(f"node {node['id']} leaks a foreign site_id")
        for key in (node.get("attributes") or {}):
            lowered = str(key).lower()
            if any(frag in lowered for frag in FORBIDDEN_ATTR_FRAGMENTS):
                raise GraphError(f"node {node['id']} carries person/health attribute {key!r}")

    adjacency: Dict[str, List[str]] = {i: [] for i in ids}
    for edge in graph.get("edges", []):
        for endpoint in (edge["from"], edge["to"]):
            if endpoint not in ids:
                raise GraphError(f"edge endpoint {endpoint} has no node")
        if edge.get("site_id") != graph.get("site_id"):
            raise GraphError("edge leaks a foreign site_id")
        if edge["kind"] not in LOOP_KINDS:
            adjacency[edge["from"]].append(edge["to"])

    # cycle detection over the acyclic projection
    state: Dict[str, int] = {}

    def visit(node: str) -> None:
        state[node] = 1
        for nxt in adjacency.get(node, []):
            if state.get(nxt) == 1:
                raise GraphError(f"cycle through {node} -> {nxt}")
            if state.get(nxt, 0) == 0:
                visit(nxt)
        state[node] = 2

    for node in ids:
        if state.get(node, 0) == 0:
            visit(node)

    kinds: Dict[str, int] = {}
    for edge in graph.get("edges", []):
        kinds[edge["kind"]] = kinds.get(edge["kind"], 0) + 1

    return {
        "valid": True,
        "nodes": len(ids),
        "edges": len(graph.get("edges", [])),
        "edge_kinds": kinds,
        "loops_allowed": sorted(LOOP_KINDS),
        "acyclic_projection": "ok",
        "tenant_isolated": True,
        "person_level_attributes": 0,
    }
