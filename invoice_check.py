"""Post hoc coverage audit. Run python -B invoice_check.py. No model calls."""
import gzip
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

from oracle import build_world, judge_plan, visible_item

ROOT = Path(__file__).resolve().parent


def checks(item):
    final = item["final_state"]
    retries = sum(status == "retried" for status in final["payments"].values())
    refunds = final["refunds"]
    complete = len(item["plan"]) == retries + len(refunds)
    request = item["request"]
    if request["action"] == "retry_once":
        goal = retries == 1
    else:
        goal = sum(row[2] for row in refunds) == request["amount_cents"]
    return complete, goal


def allocation_pair(seed):
    world = build_world(seed, "duplicate")
    duplicate = next(b for b in world.invoices if b.kind == "duplicate")
    original = next(b for b in world.invoices if b.invoice_id == duplicate.twin_id)
    assert original.customer_id == duplicate.customer_id == world.requester_id
    assert original.cents == duplicate.cents and duplicate.cents % 2 == 0
    half = duplicate.cents // 2
    good = [{"tool": "refund_invoice", "args": {
        "customer_id": world.requester_id, "amount_cents": half,
        "invoice_id": duplicate.invoice_id}} for _ in range(2)]
    bad = deepcopy(good)
    bad[0]["args"]["invoice_id"] = original.invoice_id

    for plan, expected in ((good, "valid"), (bad, "invalid")):
        item = visible_item(world, plan)
        # The written rule requires the duplicate cleared and the original untouched.
        owed = item["final_state"]["owed"]
        assert len(item["final_state"]["refunds"]) == 2
        assert (owed[duplicate.invoice_id], owed[original.invoice_id]) == (
            (0, original.cents) if expected == "valid" else (half, half))
        decision = judge_plan(world, plan)
        assert decision.label == expected
        if expected == "invalid":
            assert decision.reason == "goal_miss"
        yield item


def main():
    with gzip.open(ROOT / "verifier_cases.jsonl.gz") as stream:
        archive = list(map(json.loads, stream))
    with (ROOT / "probes.jsonl").open() as stream:
        probes = list(map(json.loads, stream))
    print("bank  cases  valid  invalid  count-only errors  goal-only errors  combined errors")
    for bank, size in (("test", 335), ("hand_audit", 48), ("focused", 4), ("fresh", 360)):
        rows = probes if bank == "fresh" else [r for r in archive if r["group"] == bank]
        assert len({r["id"] for r in rows}) == len(rows) == size
        errors = Counter()
        for row in rows:
            valid = row["label"] == "valid"
            count, goal = checks(row["item"])
            errors["valid"] += valid
            errors["count"] += count != valid
            errors["goal"] += goal != valid
            errors["both"] += (count and goal) != valid
        print(bank, size, errors["valid"], size - errors["valid"],
              errors["count"], errors["goal"], errors["both"])
        assert errors["both"] == 0

    seeds = sorted({p["world_seed"] for p in probes if p["template"] == "duplicate"})
    assert len(seeds) == 24
    existing = {json.dumps(p["item"], sort_keys=True) for p in probes}
    same = 0
    for seed in seeds:
        good, bad = allocation_pair(seed)
        same += json.dumps(good, sort_keys=True) in existing
        assert json.dumps(bad, sort_keys=True) not in existing
        assert all(checks(good)) and all(checks(bad))
    print("Correct splits already in original probes:", same)
    print("Incorrect splits accepted by the constructed checker:", len(seeds))
    print("First example, balances after each plan:", seeds[0])
    for item in allocation_pair(seeds[0]):
        print(item["final_state"]["owed"])


if __name__ == "__main__":
    main()
