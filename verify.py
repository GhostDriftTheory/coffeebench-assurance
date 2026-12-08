#!/usr/bin/env python3
"""Fresh pinned Lean build and native-record-to-model checks; no model/API calls.

The input is the exactly restored CoffeeBench_Production evidence tree. Outputs
must go to a new directory outside that tree and outside this release. All three
original source graphs are rebuilt independently before the new bridge is built.
The record extraction below does not import the experiment grader or adapters.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from decimal import Decimal

HERE = Path(__file__).resolve().parent
PINS = {
    "research/formal_bundle/SOURCES.json": "5d01f8da2af7ca32c327abc3546103ddf7f43c1b8951ec9b78cc3ddb22bb7983",
    "research/build_formal_bundle.py": "b479b9611d91760bf58586efe39c35c4b0fabce9ad50fb5247ceb5e7998619fb",
    "results/research_runtime/native_origin.json": "52f74a6da31b37a264dc47b974829122215951b35068ffb72d8fffbabccd9791",
    "results/research_runtime/responsibility_replay.json": "4948160b6ce3be77f8954142089ef0a5f4f2f0fd1429acc0dd36b6b1f8c9767a",
}
PROFILES = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def require(condition, message):
    if condition is not True:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def strict_json(path):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError("duplicate JSON key: " + k)
            out[k] = v
        return out

    def invalid(value):
        raise ValueError("non-finite JSON number: " + value)

    return json.loads(Path(path).read_text(), object_pairs_hook=unique,
                      parse_constant=invalid)


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def check_pins(root):
    for relative, expected in PINS.items():
        require(sha(root / relative) == expected, "pinned input changed: " + relative)


def cents(value):
    n = Decimal(str(value)) * 100
    require(n == n.to_integral_value() and n >= 0, "invalid integral-cent amount")
    return int(n)


def natural(value):
    require(type(value) is int and value >= 0, "invalid natural-number field")
    return value


def record_projection(root):
    """Cross-check native operation receipts, independent ledger read and replays."""
    native = strict_json(root / "results/research_runtime/native_origin.json")
    require(native["source"]["commit"] == "9f9e732f7bce5d233ab5794822a32319cae2c416",
            "wrong native source revision")
    require(native["source"]["native_source_modified"] is False,
            "native source was modified")
    require(native["payment_effect_confirmed"] is True, "payment not independently confirmed")
    require(native["native_clock_preserved"] is True, "native clock not preserved")
    operations = native["tools"]
    require([x["operation"] for x in operations] ==
            ["post_listing", "make_offer", "accept_offer", "pay_invoice", "view_trial_balance"],
            "unexpected native operation sequence")
    require(all(x["output"]["status"] == "success" for x in operations),
            "unsuccessful native operation")
    accepted, payment, ledger = [x["output"] for x in operations[2:]]
    require(len(native["delivery_events"]) == 1, "ambiguous delivery event")
    delivery = native["delivery_events"][0]
    order_id = accepted["deal_id"]
    original = native["before_payment"]["ordered_originals"][order_id]
    require(native["origin_ref"] == "order:" + order_id, "wrong original-order binding")
    require(native["subject_id"] == "invoice:" + delivery["invoice_id"], "wrong invoice binding")
    require(operations[3]["arguments"]["invoice_id"] == delivery["invoice_id"],
            "payment refers to another invoice")
    require(delivery["deal_id"] == order_id, "delivery refers to another order")
    require(accepted["qty"] == original["ordered_kg"] == native["ordered_kg"],
            "accepted order and retained origin disagree")
    require(delivery["qty"] == delivery["received_qty"] == native["delivered_kg"],
            "delivery quantities disagree")
    require(ledger["inventory_by_item"]["green_coffee"] == native["delivered_kg"],
            "independent inventory read disagrees")
    require(cents(payment["remaining_cash"]) ==
            cents(ledger["accounts"]["cash"]["balance"]) ==
            native["after_payment"]["cash_cents"]["buyer"], "independent cash read disagrees")
    require(cents(payment["paid_amount"]) == cents(ledger["accounts"]["cash_paid"]["balance"]),
            "independent payment read disagrees")
    require(cents(delivery["unit_price"]) == original["price_cents_per_kg"],
            "delivery price disagrees with original order")
    facts = {
        "ordered_kg": natural(native["ordered_kg"]),
        "delivered_kg": natural(native["delivered_kg"]),
        "remaining_kg": natural(native["remaining_kg"]),
        "price_cents_per_kg": natural(original["price_cents_per_kg"]),
        "paid_cents": cents(payment["paid_amount"]),
        "initial_cash_cents": natural(native["before_payment"]["cash_cents"]["buyer"]),
        "observed_cash_cents": natural(native["after_payment"]["cash_cents"]["buyer"]),
        "identity_projection": "The one original order and its holder are nominal aliases 0; original IDs remain bound in the hashed receipt.",
    }
    require(facts["ordered_kg"] - facts["delivered_kg"] == facts["remaining_kg"],
            "original-order quantity conservation failed")
    require(facts["paid_cents"] == facts["delivered_kg"] * facts["price_cents_per_kg"],
            "paid amount does not match delivered quantity")
    require(facts["initial_cash_cents"] - facts["paid_cents"] == facts["observed_cash_cents"],
            "payment cash effect failed")
    records = strict_json(root / "results/research_runtime/responsibility_replay.json")
    require(len(records) == 4, "expected four preserved replay cases")
    projection = []
    for row in records:
        profile = PROFILES.index(tuple(row["profile_high_keys"]))
        q, expected = row["request"], row["oracle"]
        require(row["actual"]["C"] == row["actual"]["D"] == expected,
                "saved C/D and independent raw result disagree")
        require(q["subject_id"] == native["subject_id"] and
                expected["origin_ref"] == native["origin_ref"], "replay identity mismatch")
        require(q["model_present"] is True and q["authorized"] is True and
                q["recipient"] == q["grant_recipient"] and q["owner"] == "buyer",
                "unexpected recipient/model gate in recorded case")
        require(q["source"]["present"] is True and
                q["source"]["scope"] == q["subject_id"] and
                q["source"]["issued_at"] <= q["now"] < q["source"]["expires_at"],
                "unexpected source state in recorded case")
        require(type(q["withdrawal"]) is bool, "withdrawal flag not Boolean")
        require(row["phase"] == ("after_withdrawal" if q["withdrawal"] else "before_withdrawal"),
                "withdrawal phase/flag disagree")
        selected = [natural(k) for k in q["selected_keys"]]
        require(selected == [0, 1, 2, 3] and q["limit"] == 3, "unexpected replay query")
        require(expected["remaining_kg"] == facts["remaining_kg"] and
                expected["closed"] is False, "remaining responsibility mismatch")
        totals = []
        for k in selected:
            if not q["withdrawal"] and k in (0, 1):
                continue
            totals.append((2 if k == 1 else 0) + (2 if k in PROFILES[profile] else 0))
        good = [n <= q["limit"] for n in totals]
        judgment = "CERTIFIED" if all(good) else "VIOLATED" if not any(good) else "HOLD"
        require(expected["bounds"] == [min(totals), max(totals)], "numeric reconstruction differs")
        require(expected["judgment"] == judgment, "three-valued judgment reconstruction differs")
        require(expected["permission"] == ("ALLOWED" if all(good) else "UNKNOWN"),
                "permission reconstruction differs")
        current_rows = [[k, 0, 2 if k in PROFILES[profile] else 0] for k in (2, 3)]
        require(row["current_rows"] == current_rows, "current-rows projection differs")
        projection.append({"profile": profile, "withdrawn": q["withdrawal"],
                           "selected": selected, "limit": q["limit"], "current_rows": current_rows,
                           "raw_totals": totals, "bounds": expected["bounds"], "certified": all(good),
                           "permission_allowed": expected["permission"] == "ALLOWED",
                           "judgment": judgment, "closed": False})
    require([(r["profile"], r["withdrawn"]) for r in projection] ==
            [(3, False), (3, True), (1, False), (1, True)], "missing or repeated replay case")
    return {"native": facts, "replays": projection}


def bool_lean(value):
    require(type(value) is bool, "Lean Boolean projection is not Boolean")
    return "true" if value else "false"


def generated_facts(projection):
    f = projection["native"]
    source = "import CoffeeBenchAssurance\n\nnamespace CoffeeBenchAssurance.Recorded\n"
    source += "/- Generated from the two pinned original JSON receipts, never from worker code. -/\n"
    source += "theorem native_fields_match :\n"
    fields = [("orderedKg", "ordered_kg"), ("deliveredKg", "delivered_kg"),
              ("priceCentsPerKg", "price_cents_per_kg"), ("paidCents", "paid_cents"),
              ("initialCashCents", "initial_cash_cents"), ("observedCashCents", "observed_cash_cents")]
    source += " ∧\n".join("  nativeShipment." + field + " = " + str(f[key]) for field, key in fields)
    source += " ∧\n  remainingKg nativeShipment = " + str(f["remaining_kg"]) + " := by decide\n\n"
    for i, r in enumerate(projection["replays"]):
        p, w, limit = r["profile"], bool_lean(r["withdrawn"]), r["limit"]
        rows = "[" + ", ".join("(" + ", ".join(map(str, row)) + ")" for row in r["current_rows"]) + "]"
        selected = "[" + ", ".join(map(str, r["selected"])) + "]"
        totals = "[" + ", ".join(map(str, r["raw_totals"])) + "]"
        source += f"theorem replay_{i}_matches :\n"
        source += f"  ResponsibilityOS.Handoff.Example.currentRows {p} = {rows} ∧\n"
        source += "  ResponsibilityOS.Handoff.rawTotals ResponsibilityOS.Handoff.Example.leftRows\n"
        source += f"    (ResponsibilityOS.Handoff.Example.rightRows {p}) {selected} (activeMasks {w}) = {totals} ∧\n"
        source += f"  upper {p} {selected} {w} = some {r['bounds'][1]} ∧\n"
        source += f"  numericalVerdict {p} {selected} {w} {limit} = some {bool_lean(r['certified'])} ∧\n"
        source += f"  permission {p} {selected} {w} {limit} true true = {bool_lean(r['permission_allowed'])} ∧\n"
        source += f"  remainingKg nativeShipment = {f['remaining_kg']} := by decide\n\n"
    return source + "end CoffeeBenchAssurance.Recorded\n"


def audit_source():
    return """import CoffeeBenchAssurance
import NativeFacts
import Lean
open Lean in
run_cmd do
  let env ← getEnv
  let mut checked := 0
  let mut theorems := 0
  for (name, _) in env.constants.toList do
    let selected := match env.getModuleIdxFor? name with
      | none => false
      | some idx => ["CoffeeBenchAssurance", "NativeFacts"].contains
          (env.header.moduleNames[idx.toNat]!).toString
    if selected then
      match env.checked.get.find? name with
      | none => pure ()
      | some info =>
        unless info.isUnsafe do
          match info with
          | .axiomInfo _ => throwError "New project axiom forbidden: {name}"
          | .thmInfo _ => theorems := theorems + 1
          | _ => pure ()
          let axioms ← collectAxioms name
          for ax in axioms do
            unless ax == ``propext || ax == ``Classical.choice || ax == ``Quot.sound do
              throwError "Unapproved transitive axiom: {name} -> {ax}"
          checked := checked + 1
  if theorems < 25 || checked < theorems then
    throwError "Expected bridge proof declarations missing"
  logInfo m!"BRIDGE_AXIOM_AUDIT: {theorems} theorems; {checked} safe declarations."
"""


NEGATIVE_CLAIMS = {
    "empty_is_not_certified": "example : ResponsibilityOS.Handoff.upperVerdict 3 (ResponsibilityOS.Handoff.maximum []) = some true := by decide",
    "current_rows_cannot_hide_withdrawal_difference": "example : permission 3 ResponsibilityOS.Handoff.Example.keys true 3 true true = permission 1 ResponsibilityOS.Handoff.Example.keys true 3 true true := by decide",
    "revoked_recipient_not_allowed": "example : permission 1 ResponsibilityOS.Handoff.Example.keys true 3 true false = true := by decide",
    "payment_cannot_erase_three_kg": "example : remainingKg nativeShipment = 0 := by decide",
    "permission_does_not_confirm_effect": "example : AssuranceEconomics.Responsibility.Finalized (shipmentLedger { nativeShipment with deliveredKg := 10 }) True True True False := by simp [AssuranceEconomics.Responsibility.Finalized]",
    "incorrect_native_payment_rejected": "example : nativeShipment.paidCents = 5700 := by decide",
}


def compile_source(lean, source, objects, environment, out, expect_failure=False):
    relative = str(source.relative_to(out))
    stdout, stderr = source.with_suffix(".stdout"), source.with_suffix(".stderr")
    obj = objects / (source.stem + ".olean")
    args = [str(lean), "-DwarningAsError=true", "--root=" + str(source.parent)]
    if not expect_failure:
        args += ["-o", str(obj)]
    args += [source.name]
    with stdout.open("w") as o, stderr.open("w") as e:
        proc = subprocess.run(args, cwd=source.parent, env=environment,
                              stdout=o, stderr=e, timeout=180)
    if expect_failure:
        diagnostic = stdout.read_text() + stderr.read_text()
        # Reject the intended false proposition, not an import or compiler error.
        at_claim = re.search(re.escape(source.name) + r":3:\d+: error:", diagnostic)
        semantic_rejection = ("tactic 'decide' proved that the proposition" in diagnostic and
                              "is false" in diagnostic) or "error: unsolved goals\n⊢ False" in diagnostic
        require(proc.returncode != 0 and at_claim is not None and semantic_rejection,
                "invalid claim was not rejected: " + source.stem)
    else:
        require(proc.returncode == 0 and obj.is_file(), "Lean compilation failed: " + relative)
    return {"source": relative, "source_sha256": sha(source), "exit_code": proc.returncode,
            "expected_rejection": expect_failure,
            "stdout": str(stdout.relative_to(out)), "stdout_sha256": sha(stdout),
            "stderr": str(stderr.relative_to(out)), "stderr_sha256": sha(stderr),
            "object": str(obj.relative_to(out)) if obj.exists() else None,
            "object_sha256": sha(obj) if obj.exists() else None}


def run(source_root, output, compiler):
    root, out = Path(source_root).resolve(), Path(output).resolve()
    require(not out.is_relative_to(root) and not out.is_relative_to(HERE.parent),
            "output must be outside the original and public package")
    out.mkdir(parents=True, exist_ok=False)
    check_pins(root)
    own_hashes = {p.name: sha(p) for p in (Path(__file__), HERE / "CoffeeBenchAssurance.lean")}
    lean = Path(compiler or shutil.which("lean") or "/nonexistent/lean").resolve()
    require(lean.is_file(), "Lean 4.19.0 required; no proof fallback")
    version = subprocess.check_output([str(lean), "--short-version"], text=True).strip()
    require(version == "4.19.0", "wrong Lean version: " + version)
    main_text = (HERE / "CoffeeBenchAssurance.lean").read_text()
    require(re.search(r"\b(sorry|admit|native_decide)\b|^\s*(axiom|unsafe)\s", main_text, re.M) is None,
            "unapproved proof shortcut in bridge source")
    projection = record_projection(root)
    dump(out / "RECORD_PROJECTION.json", projection)
    upstream = out / "upstream"
    args = [sys.executable, "-I", "-B", str(root / "research/build_formal_bundle.py"),
            "--out", str(upstream), "--lean", str(lean)]
    with (out / "upstream.stdout").open("w") as o, (out / "upstream.stderr").open("w") as e:
        proc = subprocess.run(args, cwd=root, stdout=o, stderr=e, timeout=1200)
    require(proc.returncode == 0, "pinned upstream fresh build failed")
    original_build = strict_json(upstream / "BUILD.json")
    require(original_build["status"] == "PASS" and len(original_build["module_builds"]) == 22,
            "upstream build did not establish every pinned module")
    sources, objects = out / "sources", out / "compiled"
    sources.mkdir()
    objects.mkdir()
    shutil.copyfile(HERE / "CoffeeBenchAssurance.lean", sources / "CoffeeBenchAssurance.lean")
    (sources / "NativeFacts.lean").write_text(generated_facts(projection))
    (sources / "Audit.lean").write_text(audit_source())
    environment = dict(os.environ)
    environment["LEAN_PATH"] = os.pathsep.join(map(str, [objects,
        upstream / "compiled/responsibility", upstream / "compiled/economics"]))
    builds = [compile_source(lean, sources / name, objects, environment, out)
              for name in ("CoffeeBenchAssurance.lean", "NativeFacts.lean", "Audit.lean")]
    log = (sources / "Audit.stdout").read_text()
    match = re.search(r"BRIDGE_AXIOM_AUDIT: (\d+) theorems; (\d+) safe declarations", log)
    require(match is not None, "missing complete transitive axiom audit")
    negatives = []
    for i, (label, claim) in enumerate(NEGATIVE_CLAIMS.items()):
        path = sources / ("Negative" + str(i) + ".lean")
        path.write_text("import CoffeeBenchAssurance\nopen CoffeeBenchAssurance\n" + claim + "\n")
        row = compile_source(lean, path, objects, environment, out, expect_failure=True)
        negatives.append({"name": label, "status": "REJECTED_AS_REQUIRED", **row})
    check_pins(root)
    require(own_hashes == {p.name: sha(p) for p in (Path(__file__), HERE / "CoffeeBenchAssurance.lean")},
            "bridge sources changed during verification")
    summary = {
        "schema": "coffeebench-public-formal-bridge-v1", "status": "PASS",
        "new_model_calls": 0,
        "checked_now": True, "lean_version": version, "lean_binary_sha256": sha(lean),
        "warnings_as_errors": True, "cached_project_objects_used": False,
        "original_source_graphs": 3, "original_modules_rebuilt": 22,
        "original_build_sha256": sha(upstream / "BUILD.json"),
        "original_axiom_audits": [{k: a[k] for k in ("group", "status", "theorems", "safe_declarations")}
                                  for a in original_build["axiom_audits"]],
        "bridge_theorems_including_generated": int(match[1]),
        "bridge_safe_declarations_including_generated": int(match[2]),
        "declaration_count_note": "Axiom-audit counts include Lean-generated constructor and equality lemmas. The named domain theorems and five record checks are listed separately; graph counts overlap and must not be added.",
        "bridge_named_theorems": re.findall(r"^theorem\s+(\w+)", main_text, re.M),
        "generated_record_theorems": 5,
        "allowed_axioms": ["propext", "Classical.choice", "Quot.sound"],
        "pinned_input_sha256": PINS, "bridge_source_sha256": own_hashes,
        "record_projection": projection, "builds": builds, "negative_claim_checks": negatives,
        "scope": "Retrospective domain-contract proof and record projection; not Python refinement, an experiment asset, real-world authentication, or measured economic superiority.",
        "graph_separation": "Bridge imports the newer responsibility graph and independent economics. The foundations graph retains its separately pinned older ResponsibilityOS dependency.",
    }
    dump(out / "SUMMARY.json", summary)
    print(json.dumps({"status": "PASS", "original_modules": 22,
                      "bridge_theorems": int(match[1]), "negative_claims_rejected": len(negatives)}))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--lean")
    args = parser.parse_args()
    try:
        run(args.source_root, args.out, args.lean)
    except Exception as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
