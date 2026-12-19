#!/usr/bin/env python3
"""Finite checks and optional fresh Lean integration verification; no model calls."""
import argparse
import hashlib
import itertools as it
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
COFFEE = '0e9a4d605bfb3ceaff31fabb581c8ad34a305c5a'
GRAY = '366c4f693faaed3382817fce00013fbe296aaa0a'
PINS = {
    'formal/VERIFICATION.json': '01da7977c3804365fb828ed6a00631abecddac3a5ce964d371b55b742e747519',
    'formal/CoffeeBenchAssurance.lean': '54bbd28f5cec09b1c43fa6dffe9082f56fa59c55ff7384875c11ce80344dd04c',
    'formal/verify.py': '347f8bb5b8bb7c5c9ce3fb8e5656f5296336eccb330e2cde68fbcad2be16509c',
}
GRAY_CORE_BLOB = '544ed8d7580e5d78ffe688725cb935db43890b84'
MATHLIB = 'c44e0c8ee63ca166450922a373c7409c5d26b00b'
# Extracted from the pinned public formal/VERIFICATION.json record_projection.
# This is not the restored original raw JSON, and the default run says so.
REPLAY = [
    (3, False, [2, 0], [0, 2], 'CERTIFIED', True),
    (3, True, [0, 4, 2, 0], [0, 4], 'HOLD', False),
    (1, False, [2, 0], [0, 2], 'CERTIFIED', True),
    (1, True, [2, 2, 2, 0], [0, 2], 'CERTIFIED', True),
]
ORIGIN = dict(ordered_kg=10, delivered_kg=7, remaining_kg=3,
              price_cents_per_kg=800, paid_cents=5600,
              initial_cash_cents=10000, observed_cash_cents=4400)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git_blob(p):
    b = Path(p).read_bytes()
    return hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()


def run(cmd, cwd=None, env=None):
    return subprocess.run([str(x) for x in cmd], cwd=cwd, env=env,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def checked(cmd, cwd=None, env=None, log=None):
    p = run(cmd, cwd, env)
    if log is not None:
        Path(log).write_text(p.stdout + '\n' + p.stderr)
    require(p.returncode == 0, f'command failed: {cmd}\n{(p.stdout+p.stderr)[-5000:]}')
    return p.stdout


def clean_pin(root, commit):
    require(checked(['git', 'rev-parse', 'HEAD'], root).strip() == commit,
            f'wrong revision: {root}; expected {commit}')
    require(not checked(['git', 'status', '--porcelain', '--untracked-files=no'], root).strip(),
            f'tracked files changed: {root}')


def verify_receipt(coffee):
    clean_pin(coffee, COFFEE)
    for p, expected in PINS.items():
        require(sha(coffee / p) == expected, 'source hash mismatch: ' + p)
    r = json.loads((coffee / 'formal/VERIFICATION.json').read_text())
    require(r['status'] == 'PASS' and r['lean_version'] == '4.19.0', 'old receipt status')
    projection = r['record_projection']
    require(len(projection['replays']) == len(REPLAY), 'record count')
    for actual, expected in zip(projection['replays'], REPLAY):
        row = (actual['profile'], actual['withdrawn'], actual['raw_totals'],
               actual['bounds'], actual['judgment'], actual['permission_allowed'])
        require(row == expected, 'receipt projection differs')
        require(actual['selected'] == [0, 1, 2, 3] and actual['limit'] == 3 and
                actual['current_rows'] == [[2, 0, 2], [3, 0, 0]] and
                actual['closed'] is False, 'replay context differs')
    require(all(projection['native'][k] == v for k, v in ORIGIN.items()), 'native projection')
    return 'PINNED_RECEIPT_HASH_AND_PROJECTION_VERIFIED'


def witness(xs, limit):
    if not xs:
        return 'INCONSISTENT'
    yes = any(x <= limit for x in xs)
    no = any(x > limit for x in xs)
    return 'HOLD' if yes and no else 'PASS' if yes else 'FAIL'


def raw_check(xs, limit):
    return all(x <= limit for x in xs) if xs else None


def from_checks(p, n):
    # Reject malformed paired summaries instead of treating them as valid evidence.
    require((p is None) == (n is None) and not (p is True and n is True), 'invalid check pair')
    if p is None:
        return 'INCONSISTENT'
    return 'PASS' if p else 'FAIL' if n else 'HOLD'


def dual(xs, limit):
    return from_checks(raw_check(xs, limit), raw_check([-x for x in xs], -limit-1))


def bounds(xs, limit):
    if not xs:
        return 'INCONSISTENT'
    lo, hi = min(xs), max(xs)
    return 'PASS' if hi <= limit else 'FAIL' if lo > limit else 'HOLD'


def permit(verdict, available, authorized):
    return verdict == 'PASS' and available and authorized


def raw_totals(left, right, selected, active):
    return [x+y for k in selected for m in active for x in left[k][m]
            for n in active for y in right[k][n]]


def certificate_upper(left, right, selected, active, sign):
    # Summarize each bucket first, then combine only compatible key maxima.
    def local(side, k):
        parts = [max(sign*x for x in side[k][m]) for m in active if side[k][m]]
        return max(parts) if parts else None
    totals = []
    for k in selected:
        a, b = local(left, k), local(right, k)
        if a is not None and b is not None:
            totals.append(a+b)
    return max(totals) if totals else None


def replay_checks():
    rows = []
    for profile, withdrawn, expected, endpoints, judgment, allowed in REPLAY:
        # Independent reconstruction of the pinned Handoff Example profile rows.
        high = {3: {1, 2}, 1: {0, 2}}[profile]
        left = tuple(((0,) if k not in (0, 1) else (),
                      ((2 if k == 1 else 0),) if k in (0, 1) else ()) for k in range(4))
        right = tuple((((2 if k in high else 0),), ()) for k in range(4))
        active = (0, 1) if withdrawn else (0,)
        xs = raw_totals(left, right, range(4), active)
        require(xs == expected, 'replayed totals differ')
        hi = certificate_upper(left, right, range(4), active, 1)
        neg_lo = certificate_upper(left, right, range(4), active, -1)
        require([-neg_lo, hi] == endpoints, 'replayed extrema differ')
        v = dual(xs, 3)
        require(v == witness(xs, 3) == bounds(xs, 3), 'replay semantics')
        require({'CERTIFIED': 'PASS', 'VIOLATED': 'FAIL', 'HOLD': 'HOLD'}[judgment] == v,
                'old judgment differs')
        require(permit(v, True, True) == allowed, 'old permission differs')
        rows.append(dict(profile=profile, withdrawn=withdrawn, totals=xs, bounds=endpoints,
                         legacy_judgment=judgment, verdict=v, allowed=allowed, closed=False))
    o = ORIGIN
    require(o['ordered_kg']-o['delivered_kg'] == o['remaining_kg'] == 3, 'quantity')
    require(o['delivered_kg']*o['price_cents_per_kg'] == o['paid_cents'], 'payment')
    require(o['initial_cash_cents']-o['paid_cents'] == o['observed_cash_cents'], 'cash')
    return rows


def finite_checks():
    lists = decisions = gates = 0
    counts = dict(PASS=0, FAIL=0, HOLD=0, INCONSISTENT=0)
    for n in range(6):
        for xs in it.product(range(-2, 3), repeat=n):
            lists += 1
            for limit in range(-3, 4):
                v = witness(xs, limit)
                require(v == dual(xs, limit) == bounds(xs, limit), 'list semantics mismatch')
                counts[v] += 1
                decisions += 1
                for a, b in it.product((False, True), repeat=2):
                    require(permit(v, a, b) == (raw_check(xs, limit) is True and a and b),
                            'permission mismatch')
                    gates += 1
    masks = [(), (0,), (1,), (0, 1)]
    choices = [(), (-1,), (0, 2)]
    contexts = comparisons = 0
    for config in it.product(choices, repeat=8):
        left = (config[0:2], config[2:4])
        right = (config[4:6], config[6:8])
        for selected, active in it.product(masks, repeat=2):
            xs = raw_totals(left, right, selected, active)
            hi = certificate_upper(left, right, selected, active, 1)
            neg_lo = certificate_upper(left, right, selected, active, -1)
            require(hi == (max(xs) if xs else None), 'upper certificate mismatch')
            require(neg_lo == (-min(xs) if xs else None), 'dual lower certificate mismatch')
            contexts += 1
            for limit in (-3, -1, 0, 1, 4):
                p = hi <= limit if hi is not None else None
                n = neg_lo <= -limit-1 if neg_lo is not None else None
                require(from_checks(p, n) == witness(xs, limit), 'bucket semantics mismatch')
                comparisons += 1
    # Named counterexamples and exact boundary cases.
    expected = [([], 'INCONSISTENT'), ([4], 'FAIL'), ([0,4], 'HOLD'), ([3], 'PASS')]
    for xs, v in expected:
        require(dual(xs, 3) == v, 'counterexample classification')
    require(max([4]) == max([0,4]) and raw_check([4],3) == raw_check([0,4],3), 'upper collision')
    require(all(not permit(v, True, True) for _, v in expected[:3]), 'binary collision')
    require(not permit('PASS', True, False) and not permit('PASS', False, True), 'gate bypass')
    # Full product assumption is material: correlated worlds may differ.
    require(witness([2,2], 3) == 'PASS' and witness([0,2,2,4], 3) == 'HOLD', 'correlation control')
    for p,n in [(None,False),(True,None),(True,True)]:
        try:
            from_checks(p,n)
        except ValueError:
            pass
        else:
            raise ValueError('malformed pair accepted')
    return dict(list_count=lists, list_threshold_checks=decisions,
                permission_checks=gates, verdict_counts=counts,
                bucket_contexts=contexts, bucket_threshold_checks=comparisons,
                named_controls='PASS')


AUDIT = '''import CoffeeGrayBridge
import Lean
open Lean in
run_cmd do
  let env ← getEnv
  let mut checked := 0
  let mut theorems := 0
  for (name, _) in env.constants.toList do
    let selected := match env.getModuleIdxFor? name with
      | none => false
      | some idx => (env.header.moduleNames[idx.toNat]!).toString == "CoffeeGrayBridge"
    if selected then
      match env.checked.get.find? name with
      | none => pure ()
      | some info =>
        unless info.isUnsafe do
          match info with
          | .axiomInfo _ => throwError "New axiom forbidden: {name}"
          | .thmInfo _ => theorems := theorems + 1
          | _ => pure ()
          let axioms ← collectAxioms name
          for ax in axioms do
            unless ax == ``propext || ax == ``Classical.choice || ax == ``Quot.sound do
              throwError "Unapproved transitive axiom: {name} -> {ax}"
          checked := checked + 1
  if theorems < 20 || checked < theorems then
    throwError "Expected proof declarations missing"
  logInfo m!"COFFEE_GRAY_AXIOM_AUDIT: {theorems} theorems; {checked} declarations."
'''
# Deliberately false claims: reject the assertion, not an import failure.
NEGATIVES = [
    'example : classify 3 [] = .pass := by decide',
    'example : classify 3 [4] = classify 3 [0, 4] := by decide',
    'example : permit .pass true false = true := by decide',
    'example : classify 3 [3] = .fail := by decide',
]


def formal(coffee, gray, lean, out):
    require(coffee and gray and lean and out, '--formal needs --coffee --gray --lean --out')
    clean_pin(gray, GRAY)
    require(git_blob(gray / 'GrayZone/Core.lean') == GRAY_CORE_BLOB, 'Gray Core blob differs')
    require(checked([lean, '--short-version']).strip() == '4.19.0', 'Lean version mismatch')
    require(checked(['lake','env','lean','--short-version'], gray).strip() == '4.19.0', 'Gray Lean version')
    require(not any(out.is_relative_to(p) for p in (coffee, gray, HERE)),
            'output must be outside both repositories and the bridge package')
    out.mkdir(parents=True, exist_ok=False)
    # Rebuild the existing Coffee proof and independently re-extract sealed records.
    checked([sys.executable, '-B', coffee/'run.py', 'formal', '--out', out/'coffee', '--lean', lean],
            coffee, log=out/'coffee.log')
    cb = out/'coffee/formal'
    receipt = json.loads((cb/'SUMMARY.json').read_text())
    require(receipt['status'] == 'PASS' and receipt['record_projection']['replays'], 'Coffee fresh receipt')
    for actual, expected in zip(receipt['record_projection']['replays'], REPLAY):
        require((actual['profile'],actual['withdrawn'],actual['raw_totals'],actual['bounds'],
                 actual['judgment'],actual['permission_allowed']) == expected, 'raw replay differs')
    require(len(receipt['record_projection']['replays']) == 4, 'raw replay count')
    require(all(receipt['record_projection']['native'][k] == v for k,v in ORIGIN.items()),
            'fresh native projection differs')
    # Freshly compile the exact imported Gray Core; other Gray domain modules
    # are not dependencies of this bridge. Mathlib may use its pinned cache.
    clean_pin(gray/'.lake/packages/mathlib', MATHLIB)
    (out/'GrayZone').mkdir()
    checked(['lake','env',lean,'-DwarningAsError=true','-o',out/'GrayZone/Core.olean',
             'GrayZone/Core.lean'], gray, log=out/'gray.log')
    path = checked(['lake','env','printenv','LEAN_PATH'], gray).strip()
    gray_paths = [(gray/Path(p)).resolve() for p in path.split(os.pathsep) if p]
    require(gray_paths, 'Gray LEAN_PATH missing')
    env = dict(os.environ)
    env['LEAN_PATH'] = os.pathsep.join(map(str,[out,cb/'compiled',
        cb/'upstream/compiled/responsibility',cb/'upstream/compiled/economics',*gray_paths]))
    src = HERE/'CoffeeGrayBridge.lean'
    require(not re.search(r'\b(sorry|admit|native_decide)\b|^\s*(axiom|unsafe)\s', src.read_text(), re.M),
            'proof shortcut found')
    shutil.copyfile(src,out/src.name)
    checked([lean,'-DwarningAsError=true','-o','CoffeeGrayBridge.olean',src.name],out,env,out/'bridge.log')
    (out/'Audit.lean').write_text(AUDIT)
    log = checked([lean,'-DwarningAsError=true','Audit.lean'],out,env,out/'audit.log')
    require('COFFEE_GRAY_AXIOM_AUDIT:' in log, 'axiom audit marker missing')
    for i, claim in enumerate(NEGATIVES):
        name = f'Negative{i}.lean'
        (out/name).write_text('import CoffeeGrayBridge\nopen CoffeeGrayBridge\n'+claim+'\n')
        p = run([lean,'-DwarningAsError=true',name],out,env)
        diag = p.stdout+p.stderr
        (out/f'negative{i}.log').write_text(diag)
        require(p.returncode != 0 and re.search(rf'{name}:3:\d+: error:',diag) and
                'is false' in diag and "tactic 'decide' proved that the proposition" in diag,
                'negative test failed to reject intended claim: '+name)
    clean_pin(coffee, COFFEE)
    clean_pin(gray, GRAY)
    return dict(status='PASS', lean_version='4.19.0', lean_binary_sha256=sha(lean),
                source_sha256=sha(src), coffee_fresh='PASS', gray_core_fresh='PASS', mathlib_revision=MATHLIB,
                negative_claims_rejected=len(NEGATIVES), axiom_audit=log.strip())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--coffee',type=Path)
    p.add_argument('--gray',type=Path)
    p.add_argument('--lean',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--formal',action='store_true')
    a=p.parse_args()
    for k in ('coffee','gray','lean','out'):
        if getattr(a,k) is not None:
            setattr(a,k,getattr(a,k).resolve())
    r = {'finite_status':'NOT_RUN','lean':{'status':'NOT_RUN'},'new_model_calls':0}
    try:
        r['receipt_status'] = verify_receipt(a.coffee) if a.coffee else 'EXTRACTED_PUBLIC_PROJECTION_ONLY'
        r['replays'] = replay_checks()
        r['finite_checks'] = finite_checks()
        r['finite_status'] = 'PASS'
        if a.formal:
            r['lean'] = {'status':'FAIL'}
            r['lean'] = formal(a.coffee,a.gray,a.lean,a.out)
        if a.formal:
            (a.out/'INTEGRATION_RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps(r,indent=2))
        return 0
    except Exception as e:
        r['error'] = str(e)
        print(json.dumps(r,indent=2),file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
