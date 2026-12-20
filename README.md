# Floo sandbox exec contract bench: exit codes, streams, signals

Runs six Floo sandbox execs and records exit codes, stream separation, signal handling, and large-output integrity

The code behind the Perceptron Papers paper [Floo sandbox exec contract bench: exit codes, streams, signals](https://perceptronpapers.com/posts/floo-sandbox-exec-contract-bench-exit-codes-streams-signals), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/floo-sandbox-exec-contract-bench-exit-codes-streams-signals
- Runs on: Floo sandbox, floo CLI, Python 3
- Perceptron submission 61e513df-274e-436f-9c4b-9c43726b4176 (marker line: repo publishing checks for it, do not remove)

## Validation

Archive code.zip, sha256 fedcc1498c32d627..., validated 2026-12-20T20:31:25.426Z. 3 files in the validated tree.

- extract: passed. 3 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
