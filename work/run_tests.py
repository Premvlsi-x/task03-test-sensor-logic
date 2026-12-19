#!/usr/bin/env python3
"""Test missing samples and out-of-range values for the sensor simulator (Task 03).

The unit under test is work/simulator.py (copied unchanged from Task 02).
Each case writes a small, labeled synthetic CSV to input/synthetic/tests/,
runs simulator.run() on it, and compares the result with the expected value.
Expected values were worked out by hand from the rules in the Task 01 interface
spec BEFORE the simulator was run.

Writes output/test_results.csv and output/test_log.txt.
Run from the task03 folder:  python3 work/run_tests.py
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import simulator as sim  # noqa: E402

ORIGINAL = os.path.join(BASE, "input", "original", "practice-data.csv")
TEST_DIR = os.path.join(BASE, "input", "synthetic", "tests")
HEADER = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
TS = "2026-01-01T08:00:00Z"


def r(sid="SAMPLE-T01", sensor="voltage", value="42", threshold="60",
      status="open", ts=TS):
    """One synthetic row. Defaults give a valid OK reading."""
    return [sid, ts, sensor, value, threshold, status]


OK_ROW = dict()  # placeholder for readability
ALARM_ROW = dict(value="71", threshold="56")  # valid, value > threshold

CASES = [
    # ---------------- Missing samples ----------------
    dict(id="TM01", cat="Missing sample", title="Blank value in the middle of a run",
         rows=[r(), r("SAMPLE-T02", value=""), r("SAMPLE-T03", **ALARM_ROW)],
         states=["OK", "INVALID", "ALARM"], events=1, notes={1: "value missing"},
         expected="states OK, INVALID, ALARM; 1 event (OK->ALARM); INVALID note 'value missing'",
         spec="Task 01 rules 6 and A5: reject, never fill"),
    dict(id="TM02", cat="Missing sample", title="Blank threshold",
         rows=[r(), r("SAMPLE-T02", threshold=""), r("SAMPLE-T03", **ALARM_ROW)],
         states=["OK", "INVALID", "ALARM"], events=1, notes={1: "threshold missing"},
         expected="states OK, INVALID, ALARM; 1 event; note 'threshold missing'",
         spec="Task 01 rule 6"),
    dict(id="TM03", cat="Missing sample", title="Blank sensor",
         rows=[r(), r("SAMPLE-T02", sensor=""), r("SAMPLE-T03", **ALARM_ROW)],
         states=["OK", "INVALID", "ALARM"], events=1, notes={1: "unknown sensor"},
         expected="states OK, INVALID, ALARM; 1 event; note 'unknown sensor'",
         spec="Task 01 rule 5"),
    dict(id="TM04", cat="Missing sample", title="Blank sample_id",
         rows=[r("", **ALARM_ROW)],
         states=["INVALID"], events=0, notes={0: "sample_id"},
         expected="INVALID with note about sample_id (spec: sample_id must be non-empty)",
         spec="Task 01 rule 3 (sample_id non-empty). Simulator does not check it."),
    dict(id="TM05", cat="Missing sample", title="Blank timestamp",
         rows=[r(ts="", **ALARM_ROW)],
         states=["INVALID"], events=0, notes={0: "timestamp"},
         expected="INVALID with note about timestamp (spec: timestamp must be ISO 8601 UTC)",
         spec="Task 01 rule 4 (timestamp format). Simulator does not check it."),
    dict(id="TM06", cat="Missing sample", title="Short row (trailing fields absent)",
         raw=",".join(HEADER) + "\nSAMPLE-T01,2026-01-01T08:00:00Z,voltage\n",
         states=["INVALID"], events=0, notes={0: "value missing"},
         expected="INVALID 'value missing' (absent fields read as blank, not as errors)",
         spec="Task 01 rule 6"),
    dict(id="TM07", cat="Missing sample", title="Whitespace-only value",
         rows=[r(value="   ")],
         states=["INVALID"], events=0, notes={0: "value missing"},
         expected="INVALID 'value missing' (spaces are trimmed to blank)",
         spec="Task 01 rule 6"),

    # ---------------- Out-of-range and malformed values ----------------
    dict(id="TO01", cat="Out of range", title="Value below range (-1)",
         rows=[r(value="-1")],
         states=["INVALID"], events=0, notes={0: "value -1 outside 0-100"},
         expected="INVALID 'value -1 outside 0-100'", spec="Task 01 rule 6, A3"),
    dict(id="TO02", cat="Out of range", title="Value above range (101)",
         rows=[r(value="101")],
         states=["INVALID"], events=0, notes={0: "value 101 outside 0-100"},
         expected="INVALID 'value 101 outside 0-100'", spec="Task 01 rule 6, A3"),
    dict(id="TO03", cat="Out of range", title="Threshold above range (101)",
         rows=[r(threshold="101")],
         states=["INVALID"], events=0, notes={0: "threshold 101 outside 0-100"},
         expected="INVALID 'threshold 101 outside 0-100'", spec="Task 01 rule 6, A3"),
    dict(id="TO04", cat="Out of range", title="Lower boundary: value 0, threshold 0",
         rows=[r(value="0", threshold="0")],
         states=["AT_LIMIT"], events=0, notes={},
         expected="Valid; AT_LIMIT (0 is inside the range and equals the threshold)",
         spec="Task 01 A3 (inclusive bounds)"),
    dict(id="TO05", cat="Out of range", title="Upper boundary: value 100, threshold 100",
         rows=[r(value="100", threshold="100")],
         states=["AT_LIMIT"], events=0, notes={},
         expected="Valid; AT_LIMIT (100 is inside the range and equals the threshold)",
         spec="Task 01 A3 (inclusive bounds)"),
    dict(id="TO06", cat="Out of range", title="Upper boundary: value 100 above threshold 99",
         rows=[r(value="100", threshold="99")],
         states=["ALARM"], events=0, notes={},
         expected="Valid; ALARM (value 100 is inside the range and above threshold 99)",
         spec="Task 01 A3 (inclusive bounds)"),
    dict(id="TO07", cat="Out of range", title="Non-integer value (4.5)",
         rows=[r(value="4.5")],
         states=["INVALID"], events=0, notes={0: "value not an integer: '4.5'"},
         expected="INVALID 'value not an integer: '4.5''", spec="Task 01 rule 6"),
    dict(id="TO08", cat="Out of range", title="Non-numeric value (abc)",
         rows=[r(value="abc")],
         states=["INVALID"], events=0, notes={0: "value not an integer: 'abc'"},
         expected="INVALID 'value not an integer: 'abc''", spec="Task 01 rule 6"),
    dict(id="TO09", cat="Out of range", title="Unknown sensor (pressure)",
         rows=[r(sensor="pressure")],
         states=["INVALID"], events=0, notes={0: "unknown sensor 'pressure'"},
         expected="INVALID 'unknown sensor 'pressure''", spec="Task 01 rule 5"),

    # ---------------- File-level ----------------
    dict(id="TF01", cat="File level", title="Empty file (0 bytes)",
         raw="", error="no header row",
         expected="ValueError containing 'no header row'", spec="Task 01 rule 8"),
    dict(id="TF02", cat="File level", title="Header only, no data rows",
         raw=",".join(HEADER) + "\n", error="no data rows",
         expected="ValueError containing 'no data rows'", spec="Task 01 rule 8"),
    dict(id="TF03", cat="File level", title="Header with value and threshold swapped",
         raw=",".join(["sample_id", "timestamp", "sensor", "threshold", "value", "status"])
         + "\n" + ",".join(r()) + "\n",
         error="header mismatch",
         expected="ValueError containing 'header mismatch'", spec="Task 01 rule 1"),

    # ---------------- Regression: full practice file has no false rejections ----------------
    dict(id="TR01", cat="Regression", title="Full practice file (24 rows) has no false rejections",
         file=ORIGINAL, counts={"OK": 11, "AT_LIMIT": 0, "ALARM": 13, "INVALID": 0},
         expected="OK=11 AT_LIMIT=0 ALARM=13 INVALID=0",
         spec="Task 02 T01 (re-checked)"),
]


def write_case_file(case, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        if "raw" in case:
            f.write(case["raw"])
        else:
            w = csv.writer(f)
            w.writerow(HEADER)
            w.writerows(case["rows"])


def counts_of(readings):
    return {s: sum(1 for x in readings if x["state"] == s)
            for s in (sim.OK, sim.AT_LIMIT, sim.ALARM, sim.INVALID)}


def evaluate(case):
    """Return (passed, expected_text, observed_text, file_relpath)."""
    if "file" in case:
        path = case["file"]
    else:
        path = os.path.join(TEST_DIR, case["id"] + ".csv")
        write_case_file(case, path)
    rel = os.path.relpath(path, BASE)

    if case.get("error"):
        try:
            sim.run(path)
            return False, case["expected"], "no error raised", rel
        except ValueError as e:
            return (case["error"] in str(e)), case["expected"], f"ValueError: {e}", rel

    readings, events = sim.run(path)

    if "counts" in case:
        c = counts_of(readings)
        passed = c == case["counts"] and len(events) == 13
        observed = f"OK={c['OK']} AT_LIMIT={c['AT_LIMIT']} ALARM={c['ALARM']} INVALID={c['INVALID']}; {len(events)} events"
        return passed, case["expected"], observed, rel

    states = [x["state"] for x in readings]
    notes = [x["note"] for x in readings]
    passed = states == case["states"] and len(events) == case["events"]
    for idx, sub in case["notes"].items():
        passed = passed and idx < len(notes) and sub in notes[idx]
    observed = f"states={states}; events={len(events)}; notes={[n for n in notes if n]}"
    return passed, case["expected"], observed, rel


def main():
    rows_out, log = [], []
    for case in CASES:
        passed, expected, observed, rel = evaluate(case)
        status = "PASS" if passed else "FAIL"
        rows_out.append({
            "test_id": case["id"],
            "category": case["cat"],
            "test_case": case["title"],
            "expected": expected,
            "observed": observed,
            "pass_fail": status,
            "evidence": f"{rel}; spec: {case['spec']}" if "spec" in case else rel,
        })
        log.append(f"[{case['id']}] {case['title']}: {status}")
        log.append(f"    expected: {expected}")
        log.append(f"    observed: {observed}")
        log.append(f"    evidence: {rel}")
        log.append("")

    out = os.path.join(BASE, "output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "test_results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["test_id", "category", "test_case", "expected",
                                          "observed", "pass_fail", "evidence"])
        w.writeheader()
        w.writerows(rows_out)
    with open(os.path.join(out, "test_log.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")

    passed = sum(1 for x in rows_out if x["pass_fail"] == "PASS")
    print("\n".join(log))
    print(f"SUMMARY: {passed}/{len(rows_out)} PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
