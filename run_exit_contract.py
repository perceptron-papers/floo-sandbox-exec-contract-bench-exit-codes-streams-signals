#!/usr/bin/env python3
"""Floo sandbox exec contract: exit codes, stdout/stderr separation, signals.

Creates one small sandbox (keep-warm 0) in floo-org and runs six execs:
  ok       prints to stdout and stderr, exits 0
  fail42   prints to stdout and stderr, exits 42
  missing  a binary path that does not exist
  syntax   python with a syntax error
  signal   python that sends itself SIGTERM
  big      200,000 bytes of stdout, hash-checked locally
Records CLI process exit code, JSON fields, stream contents/lengths, walls.
Terminates the sandbox and verifies the tag list is empty. No model calls.
"""
import hashlib, json, os, subprocess, time

FLOO = os.path.expanduser("~/.local/bin/floo")
APP = os.environ.get("FLOO_APP", "burst-bench")
RATE_PER_S = 0.0525 / 3600  # small, listed: 1 vCPU + 0.5 GiB

def run(args):
    t0 = time.perf_counter()
    p = subprocess.run([FLOO, "--json", "--org", "floo-org"] + args,
                       capture_output=True, text=True, timeout=300)
    dt = round(time.perf_counter() - t0, 3)
    try:
        data = json.loads(p.stdout)
    except json.JSONDecodeError:
        data = {"raw_stdout": p.stdout[-800:], "raw_stderr": p.stderr[-800:]}
    return dt, p.returncode, data, p.stderr

def summarize(name, wall, cli_rc, data):
    d = data.get("data", data) if isinstance(data, dict) else {}
    out = d.get("stdout", "") if isinstance(d, dict) else ""
    err = d.get("stderr", "") if isinstance(d, dict) else ""
    return {
        "case": name, "wall_s": wall, "cli_exit_code": cli_rc,
        "json_keys": sorted(d.keys()) if isinstance(d, dict) else [],
        "json_exit_code": d.get("exit_code", d.get("exitCode")) if isinstance(d, dict) else None,
        "stdout_len": len(out), "stderr_len": len(err),
        "stdout_head": out[:120], "stderr_head": err[:200],
        "stdout_sha256": hashlib.sha256(out.encode()).hexdigest()[:16],
        "error_field": (data.get("error") if isinstance(data, dict) else None),
    }

def main():
    _, _, org, _ = run(["orgs", "list"])
    current = [o for o in org["data"]["orgs"] if o["current"]][0]
    assert current["slug"] == "floo-org", f"active org is {current['slug']}, refusing"

    out = {"org": "floo-org", "app": APP, "size": "small", "keep_warm_s": 0, "cases": []}
    dt, rc, data, _ = run(["sandboxes", "create", "--app", APP, "--size", "small",
                           "--timeout", "600", "--keep-warm", "0",
                           "--tag", "task=exit-contract-guide"])
    sb = data["data"]["id"]
    out["create_wall_s"] = dt
    cases = [
        ("ok", ["python3", "-c",
                "import sys; print('OUT-ok'); print('ERR-ok', file=sys.stderr)"]),
        ("fail42", ["python3", "-c",
                    "import sys; print('OUT-42'); print('ERR-42', file=sys.stderr); sys.exit(42)"]),
        ("missing", ["/no/such/binary-pp"]),
        ("syntax", ["python3", "-c", "def broken(:"]),
        ("signal", ["python3", "-c",
                    "import os, signal, sys; print('before-signal', flush=True); "
                    "os.kill(os.getpid(), signal.SIGTERM)"]),
        ("big", ["python3", "-c",
                 "import sys; sys.stdout.write('x' * 200000)"]),
    ]
    try:
        for name, cmd in cases:
            wall, cli_rc, data, _ = run(["sandboxes", "exec", sb, "--"] + cmd)
            out["cases"].append(summarize(name, wall, cli_rc, data))
    finally:
        dt, rc, _, _ = run(["sandboxes", "terminate", "--yes-i-know-this-destroys-data", sb])
        out["terminate_wall_s"], out["terminate_rc"] = dt, rc
    _, _, data, _ = run(["sandboxes", "list", "--app", APP, "--tag", "task=exit-contract-guide"])
    out["final_list_count"] = len(data.get("data", {}).get("sandboxes", []))
    exec_wall = sum(c["wall_s"] for c in out["cases"])
    out["exec_wall_total_s"] = round(exec_wall, 3)
    out["modeled_cost_usd"] = round(exec_wall * RATE_PER_S, 6)
    out["big_expected_len"] = 200000
    out["big_expected_sha256_16"] = hashlib.sha256(b"x" * 200000).hexdigest()[:16]
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    json.dump(out, open(path, "w"), indent=2)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
