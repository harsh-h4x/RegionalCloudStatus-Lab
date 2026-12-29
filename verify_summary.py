"""Audit consistency of the published aggregate and provenance counts."""
import argparse
import json
from pathlib import Path


def audit(results, provenance):
    a, f = results["archive"], results["flow"]
    s, t, o = results["sensitivity"]["non-global"], results["temporal"]["24"], results["onset_revisions"]["by_hours"]["24"]
    checks = {
        "archive accounting": a["snapshots_attempted"] == a["valid_snapshots"] + len(a["bad_snapshots"]),
        "archive pin": a["pin"] == provenance["upstream"]["pinned_commit"],
        "cohort accounting": f["eligible_incidents"] + f["active_missing_or_empty"] == f["closed_with_active"],
        "year totals": all(sum(y[k] for y in results["year"].values()) == s[k] for k in ("n", "differ", "shared", "omitted", "added")),
        "severity totals": sum(y["n"] for y in results["severity"].values()) == s["n"] and sum(y["different"] for y in results["severity"].values()) == s["differ"],
        "onset direction": o["earlier"] + o["later"] == o["changed"] <= o["n"],
        "temporal sample": t["first_vs_retained"]["differ"] <= t["n"] <= s["n"],
        "cohort size": f["eligible_incidents"] == results["cohort"]["incidents"],
        "reported counts": provenance["reported_counts"] == dict(
            attempted_archive_revisions=a["snapshots_attempted"], valid_json_snapshots=a["valid_snapshots"],
            eligible_closed_incidents=f["eligible_incidents"], active_retained_updates=s["n"],
            non_global_final_substitution_disagreements=s["differ"], first_observed_matched_messages_24h=t["n"],
            first_observed_scope_changes=t["first_vs_retained"]["differ"], onset_revision_cases=o["n"],
            onset_revision_changes=o["changed"]),
    }
    return {"checks": checks, "passed": all(checks.values()),
            "disagreement_pct": round(100*s["differ"]/s["n"], 2),
            "scope": "Published aggregate consistency only; does not reproduce raw archive or establish peer review."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results", type=Path, default=Path("results-summary.json"))
    p.add_argument("--provenance", type=Path, default=Path("reproducibility.json"))
    args = p.parse_args()
    try:
        report = audit(json.loads(args.results.read_text(encoding="utf-8")),
                       json.loads(args.provenance.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        p.exit(2, f"Invalid aggregate input: {exc}\n")
    print(json.dumps(report, indent=2))
    return int(not report["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
