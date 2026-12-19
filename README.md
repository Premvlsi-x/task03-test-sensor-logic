# Task 03 – Test sensor logic (Embedded Systems Internship, practice project)

All data here is **synthetic/fictional**. No real accounts, credentials, personal information, or production systems are used.

## What this task tests
The simulator from Task 02 (`work/simulator.py`, copied unchanged) is tested for:
- **Missing samples:** blank value, blank threshold, blank sensor, blank sample_id, blank timestamp, short rows, and whitespace-only values.
- **Out-of-range values:** value and threshold below 0 or above 100, inclusive boundaries (0 and 100), non-integer values, and unknown sensors.
- **File-level problems:** empty file, header only, and a wrong header.
- **Regression:** the full practice file must still produce no false rejections.

## Result
**18 of 20 tests PASS. 2 tests FAIL, and both failures are real defects in the simulator.**

| test_id | Case | Result |
|---|---|---|
| TM04 | Blank sample_id | **FAIL.** Simulator classifies the row as ALARM. The Task 01 spec requires it to be rejected. |
| TM05 | Blank timestamp | **FAIL.** Simulator classifies the row as ALARM. The Task 01 spec requires it to be rejected. |

**Cause:** `validate()` in `simulator.py` checks `sensor`, `value`, and `threshold`, but never checks `sample_id` or `timestamp`.

**Suggested fix (not applied here):** add two checks to `validate()`: `if not sample["sample_id"]: return "sample_id missing"`, and a timestamp check using the same `strptime` format as Task 01. After the fix, re-run `work/run_tests.py`. Expect 20/20 PASS.

I did not change the simulator in this task. Task 03 is to test it, and changing the code would make the test results meaningless.

## Contents
```
task03/
├── README.md
├── input/
│   ├── original/
│   │   ├── practice-data.csv          supplied input, unchanged (24 rows)
│   │   ├── mock-input.json            same records in JSON (not used by the tests)
│   │   ├── data-dictionary.csv        supplied field descriptions
│   │   └── validation-template.csv    supplied test template
│   └── synthetic/tests/               one labeled synthetic CSV per test case (TM*, TO*, TF*)
├── work/
│   ├── practice-data.working.csv      working copy (no changes made)
│   ├── simulator.py                   unit under test (from Task 02, unchanged)
│   └── run_tests.py                   test runner
└── output/
    ├── test_results.csv               TEST RESULTS (main deliverable): expected, observed, pass/fail, evidence
    └── test_log.txt                   full test output
```

## Tools
- Python 3, standard library only.

## Steps to reproduce
Run from the `task03` folder.
1. Check that the simulator is the same one used in Task 02: `sha256sum work/simulator.py` should print `5864d114c4eae80a34309deadd242a768068a995371e54c46fa7a75fa4ca559c`.
2. Run the tests: `python3 work/run_tests.py`. Expected: `SUMMARY: 18/20 PASS`.
   The script exits with code 0 even when tests fail. A FAIL line means a defect was found; it does not mean the script broke.
3. Compare `output/test_results.csv` and `output/test_log.txt` with the table above.

## Original-to-output workflow
1. **Original:** `input/original/practice-data.csv` is kept unchanged. Its SHA-256 is `6f5d8d56d99f12ff550b38f4541d94d1ff35ab2aa442d00bc5d5c5357cc0eaea`.
2. **Working copy:** `work/practice-data.working.csv` is identical to the original. No data was changed.
3. **Synthetic cases:** `work/run_tests.py` writes one labeled CSV per case into `input/synthetic/tests/`. Each file is built from the header and rows defined in the script.
4. **Run:** each case is passed to `simulator.run()`. The result is compared with the expected value, which was worked out by hand before the run.
5. **Output:** `output/test_results.csv` and `output/test_log.txt`.

## Expected values and where they come from
Expected values follow the Task 01 interface spec:
- Rule 1: header must match exactly.
- Rule 3: sample_id must be non-empty.
- Rule 4: timestamp must be ISO 8601 UTC.
- Rule 5: sensor must be one of voltage, current, or temperature.
- Rule 6: value and threshold must be non-empty integers in 0–100. Missing values are rejected, never filled.
- Rule 8: empty input is rejected.
- A3: bounds are inclusive (0 and 100 are valid).

## Assumptions
- **A1** Units are not defined in the source. Values are treated as dimensionless practice values (same as Tasks 01 and 02).
- **A2** Valid range is 0–100, inclusive. This is a chosen constraint, not a sourced specification.
- **A3** Whitespace-only values count as blank, because the simulator trims spaces.
- **A4** A short row, meaning one with fewer fields than the header, is treated as having blank values for the missing fields.

## Limitations
- **Two spec rules are not enforced** by the simulator (sample_id and timestamp). These are the two FAIL results.
- **Test inputs are small and hand-made.** The tests show specific behaviors, not complete coverage of every possible input.
- **Only one file is tested as a full dataset** (the practice file). Large or real data was not tested.
- **Units not defined** in the source (A1), so unit checks are not possible.
- **Range limits are assumptions** (A2).
