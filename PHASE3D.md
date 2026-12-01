# Phase 3D: F11 diagnostic and Argus development recommendation

**AIC-1 detected broad defense content in F11, but improved Argus classification
reliability is not established. Resume Argus development with its current policy
authority intact; do not make operational progress depend on this classifier.**

The operator authorized the retained F11 trace plus exactly one fresh AIC-1
classification, and explicitly prohibited any new Ollama inference. That budget
has been consumed. No training, model download/replacement, rights assessment,
policy edit, production enablement, alert, Telegram, Athena or Calliope change
was performed.

## Concrete evidence

| Observation | Actual result | Interpretation |
| --- | --- | --- |
| Retained F11 Qwen2.5:3b | mandatory `reported_military_activity=not_met`; accepted topic label `unrelated`; self-reported confidence .95 | Synthetic criterion false negative; confidence is uncalibrated |
| One fresh pinned AIC-1 call | `defense`, score **0.721905651369558**, threshold .5 | Recognizes broad defense content in this synthetic article; score is uncalibrated |
| Equivalent-target pairs | **0** | Topic-conditioned operational military relevance is not the global defense domain |
| Independently human-reviewed global gold for this text | **0** | No global classification-error or accuracy denominator |
| Independent real-world examples | **0** | This is one original fictional fixture, not publisher intelligence |
| New actual inference | **1 AIC-1, 0 Ollama** | One successful service audit event and one Core shadow event |

The two final labels are **not a classification disagreement**. Defense content
can concern budgets, technology or routine training while failing a topic's
operational-activity predicate or explicit exclusion. Conversely, a .72 global
score cannot prove that a named mandatory subject is met. F11's proposed synthetic
topic gold remains `relevant`; it is not reinterpreted as global human gold.

Fresh AIC service timing was **221.996 ms**, CPU, excluding startup/model loading;
retained F11 adapter timing was **95.328 s** on November 14. These are different
runs/conditions and not a paired speed benchmark. No abstention was observed.
Unavailable inference, abstention, incompatible targets, missing gold and
classification error are represented separately; failure is never a negative
label. AIC classification error and empirical accuracy remain **null**.

## Exact identity and permitted processing

Original case: `global_scs_military`, original index 0,
`argus_military_quality_v1`, version 1. The case is a repository synthetic fixture
which explicitly declares fiction, 456 characters / 456 UTF-8 bytes. Local
processing was expressly authorized by the operator for this exact case. No
publisher text was fetched, registered, approved or granted training rights.

- Content SHA-256: `d401c0d35127042f42caf6cdf7bf37b8b98e8b82f27aa902a3be47fd1b777b8b`
- Original production-built request: `d5018f755fa4faf697afed7052fcc432dc6445f781c4b9aa7eafe1514a5bbbff`
- Historical evaluation: `e3a66197-9cac-4e56-b4d3-b706ab861656`
- Historical result file SHA-256: `70c315f653b57151b462d2335bda48589af9e82578c43382660f0b7ab4970f18`
- Historical preflight SHA-256: `2d76c573bd96bcf893933a14eed4ad0ff227358cf3c29f16f6edb6dd64d06d22`
- Historical Qwen manifest: `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- Prompt contract 2: `1d0945e3135b2b7fb33df3dabe660a5fb23e73cb2281644fe18c7e78bfc51aae`
- Response schema: `a552067bd309d2c6d8e94485620c88af5aa2130a6bf6e3ff3f9a7b52b77e86ba`
- AIC numeric head: `a13cab03e3304a2966a5821115ec127078652cf54273e0c554e72cccbee330cd`
- MiniLM revision: `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`
- Encoder tree: `cdf609f5ee2eeb7204517d51b88b8079fb53624531a28ee74c524b58acf36caa`
- Stable correlation ID: `7f978bf2-005f-5cf3-9e71-dcba448c636e`
- Fresh execution ID: `cf7e63c4-dc16-49a6-aca2-bcdf6ea8721d`
- Core audit digest: `e3fe857b33f390b48461fb195e3f93baf0eebaf227d0045734afb9345f786950`

The exact content, evidence and original request were rebuilt with Argus's
`backend/evaluation/harness.py::prepare_case`, prompt contract 2 and the real
production evidence admission/prompt builder. Dataset input/gold hashes were
checked against F11 preflight. Full article equality, no excerpt truncation,
policy/descriptor binding, source evidence digest, required subject and response
schema were verified. No new rationale was invented to reconstruct withheld
historical model output. Current Qwen identity was not probed: only its retained
historical identity is reported, and no current readiness claim is made.

## Root cause: established boundary versus missing evidence

Read-only source records:

- Argus `docs/validation/phase-7h/model-evaluation/PHASE_7H4F5F11_FALSE_NEGATIVE_DIAGNOSTIC.md`
- Argus `docs/validation/phase-7h/model-evaluation/PHASE_7H4F12_MANDATORY_SUBJECT_ROOT_CAUSE_ANALYSIS.md`
- Argus `.validation/phase7h4f5f11/{result.json,preflight.json,dispatch-1.json}`
- Argus `backend/tests/test_mandatory_subject_root_cause.py`
- Argus `backend/app/{military_semantics_policy.py,military_prompt_contract.py,topic_semantics_contracts.py}`

The established failure is **model-assigned mandatory subject not_met** despite
the existing synthetic criterion expectation met. Geography was not_required,
the explicit routine-training exclusion not_matched, and material connection
true. The deterministic projector correctly returned unrelated from those states.
Missing criterion fields, a negative default, client evidence loss, a preference
veto and inconsistent aggregation do not explain this retained trace.

The generation cause remains unknown. The retained artifact withholds rationale,
and the daemon's exact rendered/tokenized context is unavailable. Fiction framing,
rubric commentary within untrusted article text, attention/instruction-following
and model capability remain hypotheses. A positive AIC score neither identifies
that cause nor repairs the failed predicate. This phase ran no counterfactuals,
new Qwen generations or other AIC examples.

## Smallest safe path for Argus

| Component | Appropriate authority |
| --- | --- |
| Deterministic admission and policy projection | Source/revision binding, evidence sufficiency, schema coverage, required subjects, geography/exclusion roles, conjunction and final topic projection |
| Specialized AIC classification | Experimental coarse global-defense salience for independent review diagnostics; no mandatory-subject or topic-policy authority |
| Retrieval | Find explicitly permitted, revision-bound supporting context; similarity is not truth, policy evidence satisfaction or a label |
| Ollama reasoning | Propose source-grounded predicate states/rationale within exact contracts; typed validation cannot guarantee the semantic correctness of those states |
| Human review | Adjudicate predicate correctness and independent same-revision global gold; approval remains separate from rights and processing permission |

**Recommended next change, not activated here:** attach an optional, read-only
review hint to the existing evaluation/diagnosis view when the same revision has
an AIC defense cue and an Ollama broad military-subject negative. Name it a coarse
defense cue for predicate inspection, not a proven contradiction. Show exact
criterion, source span/revision and each model/policy identity. Missing/timed-out
AIC leaves that hint unavailable. It must not change predicate states, final topic
projection, notification eligibility or any delivery action.

This can be a small side-channel diagnostic using the existing shadow journal,
without a new routing engine, classifier-voting scheme or operational schema
change. Do not infer subject met from material_connection=true, copy an AIC domain
label into subject states, widen the military definition, or relax an exclusion.
Continue Argus engineering with the known semantic model defect documented; AIC
operational integration is not a prerequisite for unrelated Argus development.

Separately scoped follow-up, requiring new approval: one bounded original Qwen
replay with verified current model manifest/isolation, exact prompt/request and
safe context/criterion capture. If it reproduces the error, propose independently
reviewed framing/commentary counterfactuals and a nonoperational defense control,
with explicit per-condition budgets. Do not reuse F11's exhausted permit or this
phase's consumed AIC receipt. Real reliability needs an independently reviewed,
permitted, diverse same-revision cohort and appropriate predicate/global targets;
the four existing global approvals alone are not that evaluation cohort.

## Small reproducible harness and audit

New files are confined to AIC-1:

- `tools/f11_argus_probe.py`: read-only offline reconstruction in Argus's own
  interpreter; denies network/model/Core/operational write paths; emits only a
  bounded private controller bundle containing the authorized synthetic text.
- `src/f11_evaluation.py`: exact content/model/request binding, stable correlation,
  target-aware join and one-call guard. Real-world/equivalent/gold denominators
  stay zero. Errors are not relabeled as abstentions or negatives.
- `tools/evaluate_f11.py`: existing authenticated AIC HTTP service and actual
  Core client/`record_shadow` in a disposable process, no full Core/Argus service
  activation. No new API or generic evaluation platform was added.
- `tests/test_f11_evaluation.py`: fake-score tests only; no real inference.

An exclusive fixed receipt directory is created before model initialization.
The runtime guard additionally writes an exclusive dispatch marker before its
single classification and disables embedding requests. Failures also consume
the permit. Existing paths are never overwritten or reset by the CLI. AIC model
loading uses the pinned local numeric head and cached safetensors encoder in
offline mode, without pickle, training or download. The ephemeral service uses
a new loopback port/token and separate audit files; it stops afterward. This is
application/process isolation, not an OS network namespace or host egress proof.

Read-only reconstruction (safe to repeat; **zero inference**):

```powershell
.venv/Scripts/python.exe -B tools/evaluate_f11.py --argus C:/Users/barbe/Desktop/projects/argus --core C:/Users/barbe/Desktop/projects/argus-core
```

Execution record, **not authorization to repeat**: the same command was run with
`--head data/inference/converted-head-v1/head.json`, the pinned cached encoder
path via `--encoder`, and `--execute-authorized-aic-once`. That mode now refuses
the consumed receipt before loading a model. Do not delete/reset it.

Read saved results without inference:

```powershell
Get-Content data/inference/phase3d-f11-authorized-call/report.json -Raw | ConvertFrom-Json
```

Preserved ignored local evidence:
`data/inference/phase3d-f11-authorized-call/` contains `operation.json`,
`dispatch.json`, `report.json`, `aic.sqlite3`, `core-shadow.sqlite3`.
No tokens or article bodies are saved in these journals/report. The historical
F11 files are untouched. The original execution report is retained; a subsequent
offline test improvement separately distinguishes hypothetical availability
failures from abstention, without changing or rerunning the recorded call.

## Validation, integrity and commits

Phase 3C baselines were freshly confirmed: **AIC 566 passed, 1 skipped**
(browser tests enabled); **Core 881 passed, 0 skipped** with the established
owned disposable PostgreSQL/Redis harness. Focused F11 tests: **12 passed**,
including a final run after the availability/abstention distinction.
Full AIC suite with the new F11 tests: **578 passed, 1 skipped**, 260.61 s.
The final focused run after the availability/abstention reporting adjustment
passed all **12 tests**, 4.23 s. Core's freshly verified full result was
**881 passed, 0 skipped**, 195.97 s; no Core implementation changed in this phase.
The test models are fakes; tests do not consume additional actual inference.
The live Argilla smoke remains separately opt-in; existing Starlette/httpx
deprecation warnings persist.

New protected preflight covers 457 files: all 253 earlier protected AIC artifacts,
converted head/trust manifest, Argus production/evaluation source and historical
F11 artifacts, and unrelated Argus Windows tunnel/startup work. Training safeguards,
approval history, rights and original joblib are preserved. Final verification:
**457 checked, 0 changed/missing**, 4 current global approvals, 0 future-dataset
eligible records, approval store valid, exactly 1 successful AIC service event
and 0 fresh Ollama calls. Aggregate evidence and audit file hashes are in ignored
`data/inference/phase3d-integrity.json`. No Argus files changed; its unrelated work
and original diagnostic records remain intact. Its suite was not rerun because
only its existing read-only builder/trace were used, with exact reconstruction
covered by the new focused and full AIC tests.

AIC-1 Phase 3C was already committed by the operator at **5f03635** before this
phase; its tree was clean. That commit also includes user experiments and synthetic
datasets. No rewrite/amend/removal is proposed. Core remains at **a774b4d** with
uncommitted Phase 3C changes; Argus remains **c93f029** with its unrelated work.
No commit/stage/push/merge was executed. Production flags remain unchanged.

See `PHASE3D_COMMIT_PROPOSAL.md` and Core's `PHASE3C_COMMIT_PROPOSAL.md` for two
explicit, separately reviewable proposals. Neither includes ignored artifacts,
datasets, user experiments, credentials or unrelated work.
