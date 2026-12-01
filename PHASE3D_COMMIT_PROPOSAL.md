# Proposed AIC-1 commit — not staged or executed

Title: **Add bounded F11 shadow diagnostic using retained Argus evidence**

Base: `main`, `5f03635`. Phase 3C is already committed. Its historical commit
includes experiments and synthetic datasets; do not amend/rewrite it or include
those paths in a new blanket add. This proposal preserves Phase 3C and adds only
the one-case diagnostic authorized for Phase 3D.

Exact proposed files:

1. `src/f11_evaluation.py`
2. `tools/f11_argus_probe.py`
3. `tools/evaluate_f11.py`
4. `tests/test_f11_evaluation.py`
5. `PHASE3D.md`
6. `PHASE3D_COMMIT_PROPOSAL.md`

Behavior: rebuild the original synthetic request with Argus's actual production
builder; verify retained trace/content/policy pins; join exactly one authorized
AIC HTTP result using the actual Core shadow client; refuse repeat real inference
with persistent authorization/dispatch receipts; report incompatible targets and
zero real-world/global-gold denominators. No generic model-evaluation framework,
operational policy, training, rights decision, provider replay or routing change.

Validation: baseline 566 passed/1 skipped; full suite 578 passed/1 skipped;
12 new focused tests passed, including the final reporting adjustment. See
PHASE3D.md for the one-call result. Tests use fake
scores and read-only exact request reconstruction; no additional real inference.

Exclude all `data/`, `models/`, caches, `experiments/`, `aic1_synthetic_v2/`,
conversion wheels/build inputs, SQLite journals, credentials and private files.
The saved authorization/dispatch receipts are important local audit records:
preserve them even though they are excluded from Git. Do not delete them to rerun.

No Git mutation command has been run. Stage/review only the six named files if
the operator later authorizes this proposal. Keep the Core proposal separate.
