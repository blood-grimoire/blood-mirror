#!/usr/bin/env python3
"""Independent cross-check for Blood Mirror.

A second implementation in Python of the comparison. The lab
runs two Blood Mock stubs: one pair serves the same recorded
account_info to both sides (agreement), the other serves a
doctored Balance to node B (disagreement, staged by hand and
labeled as such). The live run reads the quiet fixture account
from the real rippled node and the real Clio server, pinned to
one ledger, with a control this script fetches itself from both
nodes at the same pin.

Usage: python3 mirror.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_mirror")
PORT_A, PORT_B = 8922, 8923
ALTNET = "http://s.altnet.rippletest.net:51234/"
CLIO = "http://clio.altnet.rippletest.net:51233/"
QUIET = "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML"


def field_lines(a, b):
    pairs = [("balance", a["Balance"], b["Balance"]),
             ("sequence", a["Sequence"], b["Sequence"]),
             ("owner_count", a["OwnerCount"], b["OwnerCount"]),
             ("flags", a["Flags"], b["Flags"])]
    out, agree = [], True
    for name, x, y in pairs:
        same = x == y
        agree = agree and same
        out.append(f"MIRROR_FIELD {name} a={x} b={y} same={str(same).lower()}")
    return out, agree


def rpc(url, body_obj):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def account_at(url, account, ledger):
    params = {"account": account}
    params["ledger_index"] = ledger if ledger else "validated"
    return rpc(url, {"method": "account_info", "params": [params]})["result"]


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=90)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def start_mock(fixture, port):
    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", fixture), str(port)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    line = server.stdout.readline().strip()
    assert line == f"MOCK listening on 127.0.0.1:{port} fixtures=1", line
    time.sleep(0.2)
    return server


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 mirror.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-account-info.json")))
    data = recorded["result"]["account_data"]
    lab_a, lab_b = f"http://127.0.0.1:{PORT_A}/", f"http://127.0.0.1:{PORT_B}/"

    sa = start_mock("mock-node-a.json", PORT_A)
    sb = start_mock("mock-node-a.json", PORT_B)
    try:
        proc = run_spell(["fixtures/policy-lab.txt", QUIET, lab_a, lab_b])
        lines = proc.stdout.splitlines()
        want_fields, want_agree = field_lines(data, data)
        ok = (proc.returncode == 0 and lines[1:5] == want_fields
              and lines[5] == f"MIRROR_VERDICT agree={str(want_agree).lower()}")
        results.append(report("lab agreement", ok, f"stdout={proc.stdout!r}"))
    finally:
        sa.kill()
        sb.kill()

    sa = start_mock("mock-node-a.json", PORT_A)
    sb = start_mock("mock-node-b-doctored.json", PORT_B)
    try:
        doctored = json.loads(json.dumps(data))
        doctored["Balance"] = "777777"
        want_fields, want_agree = field_lines(data, doctored)
        proc = run_spell(["fixtures/policy-lab.txt", QUIET, lab_a, lab_b])
        lines = proc.stdout.splitlines()
        ok = (proc.returncode == 0 and lines[1:5] == want_fields
              and lines[5] == "MIRROR_VERDICT agree=false"
              and not want_agree)
        results.append(report("lab disagreement named", ok, f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", QUIET, lab_a, lab_b])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_a}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        sa.kill()
        sb.kill()

    first = account_at(ALTNET, QUIET, None)
    ledger = first.get("ledger_current_index") or first["ledger_index"]
    ca = account_at(ALTNET, QUIET, ledger)["account_data"]
    cb = account_at(CLIO, QUIET, ledger)["account_data"]
    want_fields, want_agree = field_lines(ca, cb)
    proc = run_spell(["fixtures/policy-testnet.txt", QUIET])
    lines = proc.stdout.splitlines()
    ok = (proc.returncode == 0 and lines[1:5] == want_fields
          and lines[5] == f"MIRROR_VERDICT agree={str(want_agree).lower()}"
          and want_agree)
    results.append(report("live two-node agreement", ok,
                          f"stdout={proc.stdout!r} control_ledger={ledger}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
