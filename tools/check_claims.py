#!/usr/bin/env python3
"""Connect the public result to sealed study receipts without importing its grader.

This checks reporting arithmetic and evidence identity. It is not an independent
execution of the experiment, a causal analysis, or an external certification.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True

def read_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError(f"nonfinite JSON literal: {value}")
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=pairs, parse_constant=invalid)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def same_json(a, b):
    # Python considers True == 1 and 1 == 1.0. Published evidence identity must
    # preserve those JSON types, not only their Python equality.
    options = {"sort_keys": True, "separators": (",", ":"), "ensure_ascii": False,
               "allow_nan": False}
    return json.dumps(a, **options) == json.dumps(b, **options)

def require(value, message):
    if value is not True:
        raise ValueError(message)

def number_equal(a, b):
    return (type(a) in (int, float) and type(b) in (int, float)
            and math.isfinite(a) and math.isfinite(b)
            and math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-9))

def check(source_root, public_root=ROOT):
    source_root = Path(source_root).resolve()
    public_root = Path(public_root).resolve()
    original = read_json(source_root / "RESULT.json")
    public = read_json(public_root / "RESULT.json")
    require(same_json(public["study"], original), "public study is not the unchanged original result")
    require(public["publication"]["original_result_sha256"] == sha(source_root / "RESULT.json"),
            "original result hash does not match publication metadata")
    primary_dir = source_root / "experiments/adoption_v3/results/adoption_work_study"
    summary = read_json(primary_dir / "SUMMARY.json")
    require(sha(primary_dir / "SUMMARY.json") == original["primary_study"]["summary_sha256"],
            "primary summary hash mismatch")
    require(sha(primary_dir / "SEAL.json") == original["primary_study"]["seal_sha256"],
            "primary seal hash mismatch")
    expected = {(f"{arm}_{pair}", stage) for arm in ("C", "D")
                for pair in ("A", "B") for stage in (1, 2, 3)}
    require(len(summary["stages"]) == len(expected), "stage count mismatch")
    seen = set()
    response_ids = set()
    thread_by_run = {}
    pair_seconds = {p: {a: 0.0 for a in ("C", "D")} for p in ("A", "B")}
    token_keys = ("totalTokens", "inputTokens", "cachedInputTokens", "outputTokens")
    totals = {a: {**{k: 0 for k in token_keys}, "responses": 0,
                  "noncachedInputTokens": 0, "observed_AI_elapsed_seconds": 0.0}
              for a in ("C", "D")}
    public_cases = private_cases = canonical_cases = submissions = 0
    source_receipts = []
    for item in summary["stages"]:
        run, stage = item["run"], item["stage"]
        require(type(stage) is int and (run, stage) in expected and (run, stage) not in seen,
                "unknown or duplicate stage")
        seen.add((run, stage))
        relative = f"stages/{run}_{stage}/RECEIPT.json"
        receipt = read_json(primary_dir / relative)
        require(same_json(receipt, item), "summary stage differs from its actual receipt")
        source_receipts.append({"path": relative, "sha256": sha(primary_dir / relative)})
        require(item["status"] == "QUALITY_PASS" and item["quality_pass"] is True
                and item["execution_valid"] is True and item["isolation_valid"] is True,
                "stage was not a valid quality pass")
        arm, pair = run.split("_")
        elapsed = (item["public_pass_monotonic_ns"] - item["started_monotonic_ns"]) / 1e9
        require(elapsed >= 0 and elapsed <= item["budget_seconds"], "invalid stage clock")
        for field in ("time_to_pass_seconds", "time_to_public_pass_seconds",
                      "observed_work_elapsed_seconds"):
            require(number_equal(elapsed, item[field]), "clock/report mismatch: " + field)
        pair_seconds[pair][arm] += elapsed
        totals[arm]["observed_AI_elapsed_seconds"] += elapsed
        if run in thread_by_run:
            require(thread_by_run[run] == item["thread_id"], "thread changed within a history")
        thread_by_run[run] = item["thread_id"]
        usage = item["usage"]
        require(all(usage.get(k) is True for k in ("measured", "complete", "boundary_complete",
                    "provider_cumulative_matches")), "incomplete usage")
        require(usage["errors"] == [], "usage errors present")
        stage_totals = {k: 0 for k in token_keys}
        records = item["usage_receipts"]
        require(type(usage["responses"]) is int and len(records) == usage["responses"],
                "usage receipt count differs")
        for record in records:
            rid = record["responseId"]
            require(type(rid) is str and rid not in response_ids, "duplicate response usage")
            response_ids.add(rid)
            require(record["threadId"] == item["thread_id"], "usage thread mismatch")
            require(record["validation_errors"] == [], "invalid usage receipt")
            raw = record["usage"]
            for key in token_keys:
                require(type(raw[key]) is int and raw[key] >= 0, "invalid token counter")
                stage_totals[key] += raw[key]
            require(raw["inputTokens"] + raw["outputTokens"] == raw["totalTokens"],
                    "input/output double count")
            require(raw["cachedInputTokens"] <= raw["inputTokens"], "cache exceeds input")
        for key in token_keys:
            require(stage_totals[key] == usage[key], "usage summary mismatch: " + key)
            totals[arm][key] += stage_totals[key]
        totals[arm]["responses"] += len(records)
        require(len(item["public_submissions"]) == 1, "published first-pass count differs")
        for submission in item["public_submissions"]:
            require(submission["quality_pass"] is True and type(submission["cases"]) is int
                    and submission["cases"] == 6,
                    "public evaluation count/pass mismatch")
            public_cases += submission["cases"]
            submissions += 1
        require(all(type(item[k]) is int for k in ("private_evaluations", "private_cases", "private_passed"))
                and item["private_evaluations"] == 1 and item["private_cases"] == 24
                and item["private_passed"] == 24, "private evaluation count/pass mismatch")
        private_cases += item["private_cases"]
        require(item["canonical_result"]["pass"] is True, "canonical evaluation not passed")
        canonical_cases += 1
    require(seen == expected and len(set(thread_by_run.values())) == 4, "history inventory mismatch")
    for arm in ("C", "D"):
        totals[arm]["noncachedInputTokens"] = totals[arm]["inputTokens"] - totals[arm]["cachedInputTokens"]
        require(set(totals[arm]) == set(original["resource_totals"][arm]), "resource field mismatch")
        for key, value in totals[arm].items():
            require(number_equal(value, original["resource_totals"][arm][key]),
                    f"published {arm} {key} differs from receipts")
    for pair, seconds in pair_seconds.items():
        for arm in ("C", "D"):
            require(number_equal(seconds[arm], original["paired_observations"][pair]
                                 ["observed_AI_elapsed_seconds"][arm]), "paired time mismatch")
        require(number_equal(1-seconds["D"]/seconds["C"], original["paired_observations"][pair]
                             ["AI_elapsed_reduction_fraction"]), "paired percentage mismatch")
    primary = original["primary_study"]
    for key, value in {"executed_stages":12,"quality_passed_stages":12,"public_submissions":submissions,
        "public_cases_passed":public_cases,"private_cases_passed":private_cases,
        "independent_canonical_cases_passed":canonical_cases,
        "independently_regraded_actual_runtime_cases":public_cases+private_cases+canonical_cases}.items():
        require(type(primary[key]) is int and primary[key] == value, "published case count differs: "+key)
    reduction = 1 - totals["D"]["observed_AI_elapsed_seconds"] / totals["C"]["observed_AI_elapsed_seconds"]
    require(number_equal(reduction, original["aggregate_observed_AI_elapsed_reduction_fraction"]),
            "aggregate percentage mismatch")
    require(original["economic_conclusion"] == "TOTAL_MONETARY_COST_UNDETERMINED"
            and original["economic_superiority"] is None
            and original["total_monetary_cost_comparison"] is None, "unmeasured economics promoted")
    require(original["original_trial"]["interpretation"] == "INVALID_SPECIFICATION"
            and original["original_trial"]["preserved_unchanged"] is True, "invalid trial suppressed")
    require(original["asset_use"]["unchanged_Goal_or_full_assurance_kernel_direct_reuse_established"] is False
            and original["asset_use"]["time_difference_causally_attributed_to_reuse"] is False,
            "asset-use limitation changed")
    require(type(primary["paired_histories"]) is int and type(primary["seed_draws"]) is int
            and primary["paired_histories"] == 2 and primary["seed_draws"] == 1,
            "independent sample count changed")
    return {"schema":"coffee-public-claim-check-v1","status":"PASS", "new_model_calls":0,
        "scope":"Independent reporting arithmetic from existing clock and provider-usage receipts; original normative and raw replay audits remain separate.",
        "public_study_result_equals_original":True, "stage_receipts_checked":len(seen),
        "distinct_response_receipts_checked":len(response_ids),"resource_totals":totals,
        "paired_seconds":pair_seconds, "aggregate_time_reduction_fraction":reduction,
        "aggregate_total_token_reduction_fraction":1-totals["D"]["totalTokens"]/totals["C"]["totalTokens"],
        "actual_executions_reported":{"public":public_cases,"private":private_cases,"separate_canonical":canonical_cases},
        "independent_economic_samples":{"paired_histories":2,"seed_draws":1},
        "source_receipts":source_receipts, "public_result_sha256":sha(public_root/"RESULT.json"),
        "original_result_sha256":sha(source_root/"RESULT.json"),
        "limits":["Not a new economic experiment or independent organizational audit.",
                  "Reported test cases are not independent economic samples.",
                  "Money savings, noninferiority and causal reuse effects are not established."]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-root",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if sys.flags.optimize:
        p.error("optimized Python is not supported for verification")
    out=a.out.resolve()
    for root in (ROOT, a.source_root.resolve()):
        if out == root or root in out.parents: p.error("output must be outside package and restored evidence")
    if out.exists(): p.error("output must be a new file")
    try:
        result=check(a.source_root)
    except Exception as exc:
        result={"schema":"coffee-public-claim-check-v1","status":"FAIL",
                "error":f"{type(exc).__name__}: {exc}","new_model_calls":0}
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","error") if k in result}))
    return 0 if result["status"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
