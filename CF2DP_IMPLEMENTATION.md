# CF-2D-P prerequisite implementation and verification

December 1, 2026. Scope: additive AIC-1 embedding execution provenance only.
See EMBEDDING_V2.md for the authoritative wire/execution/tokenization semantics.

## Independently inspected baseline

AIC-1: C:/Users/barbe/Desktop/projects/argus-intelligence-models, main,
HEAD/parent 5f0363500f2f8bd14b1bf8f0382138af63e76708. Initial index empty.
Initial complete worktree: modified, unstaged .idea/vcs.xml; six untracked protected
Phase 3D/F11 files listed below. No other initial changes. No AGENTS.md was found
in repository/source/test ancestors or the inspected workspace ancestors.

Core: C:/Users/barbe/Desktop/projects/argus-core, architecture/separate-global-chess,
9735b761602ba55928f3168ae6b499c26bf6e0b8, Phase CF-2C: Keyword and Metadata
Retrieval. Index empty; only three untracked CF-2D proposal documents. The reported
206 focused/1463 full Core cases are historical evidence for that checkpoint,
not new runs during this prerequisite. Argus remains clean at
0c358a0835b8b73168c14a0911fbbc4f8aee9a11.

Existing baseline suite collection independently found 579 AIC cases, including the
protected untracked F11 tests. Existing service tests use controlled doubles; the
separate wire compatibility test uses an isolated loopback server backed by a double.
Opt-in browser/Argilla tests remain disabled. No actual model runtime was created.

## Minimum compatible change

Existing /v1/embeddings echoes a caller request UUID/hash and verified runtime encoder
identity, with a vector. It has no provider execution ID. The new /v2/embeddings
reuses the exact ContentInput, EncoderIdentity and Execution contracts, adds a closed
EmbeddingV2 success DTO, independently binds resolved UTF-8 input, validates output,
and generates an execution UUID in the actual worker operation boundary. V1 remains
unchanged. Batch/cache are unsupported. Failures return no successful receipt;
response loss/retries can cause unobserved/repeated work. No provider execution
database, exactly-once guarantee or durable reconciliation was added.

V2 explicitly rejects overflow and preprocessing mismatches before model encode.
It reports original text hash/byte count separately from observed token-ID digest,
count and preprocessing profile. Existing model normalization/tokenization is not
misrepresented as byte-preserving processing. All verification used synthetic
vectors and controlled encoder/tokenizer doubles; actual artifacts, live inference,
model quality and deployed readiness remain unverified and separately authorized.

## Complete authorized changed-file inventory

- src/inference_contracts.py: additive closed EmbeddingV2 response and vector checks.
- src/inference_runtime.py: additive observed-token/overflow-safe v2 operation.
- src/inference_service.py: v2 handler, worker-generated execution UUID and binding.
- tests/test_embedding_v2.py: offline v2/compatibility/security/numeric tests.
- tests/fixtures/embedding_v2.json: versioned independent-consumer wire golden.
- EMBEDDING_V2.md: complete contract, provenance and limitations.
- CF2DP_IMPLEMENTATION.md: this baseline, inventory and verification report.

No dependency, model/tokenizer/index/artifact, classifier policy, protected work,
feature flag, activation, training/download or operational database change occurred.

## Verification

Commands executed in AIC-1, with -B and pytest cache disabled. Disposable --basetemp
paths are under the writable Core workspace; no operational stores are selected.

Initial inventory:
.\.venv\Scripts\python.exe -B -m pytest --collect-only -q -o addopts='' -p no:cacheprovider
Result: 579 collected, one pre-existing Starlette/httpx deprecation warning.

Earlier focused (before the final implicit-prompt guard):
.\.venv\Scripts\python.exe -B -m pytest -q -o addopts='' -p no:cacheprovider --basetemp=C:/Users/barbe/Desktop/projects/argus-core/.cf2dp-aic-focused-current tests/test_embedding_v2.py tests/test_inference_service.py --tb=short
Result: 50 passed, zero failures/skips, one existing warning, 3.64 seconds.

First full offline run (before nine additional final contract cases):
.\.venv\Scripts\python.exe -B -m pytest -q -o addopts='' -p no:cacheprovider --basetemp=C:/Users/barbe/Desktop/projects/argus-core/.cf2dp-aic-full --tb=short
Result: 592 passed, nine skipped, one existing warning, 273.80 seconds.

Expanded offline run before the final implicit-prompt guard, HF_HUB_OFFLINE=1, TRANSFORMERS_OFFLINE=1,
HF_HUB_DISABLE_TELEMETRY=1:
.\.venv\Scripts\python.exe -B -m pytest -q -rs -o addopts='' -p no:cacheprovider --basetemp=C:/Users/barbe/Desktop/projects/argus-core/.cf2dp-aic-final --tb=short
Result: 601 passed, nine expected skips, one existing warning, 263.43 seconds.

Final focused after rejecting implicit default encoder prompts:
.\.venv\Scripts\python.exe -B -m pytest -q -o addopts='' -p no:cacheprovider --basetemp=C:/Users/barbe/Desktop/projects/argus-core/.cf2dp-aic-focused-accepted tests/test_embedding_v2.py tests/test_inference_service.py --tb=short
Result: 51 passed, zero failures/skips, one existing warning, 3.61 seconds.

Final complete offline run, same offline environment:
.\.venv\Scripts\python.exe -B -m pytest -q -rs -o addopts='' -p no:cacheprovider --basetemp=C:/Users/barbe/Desktop/projects/argus-core/.cf2dp-aic-accepted --tb=short
Result: 602 passed, nine expected opt-in skips, zero failures, one existing warning,
265.58 seconds. Final inventory: 611 collected = baseline 579 + 32 new cases.
Whitespace checks passed. Disposable resources were closed and task-owned temporary
directories were subsequently removed; no operational service was activated.

Expected skips: one Argilla Docker opt-in, seven Chromium persistence opt-ins and
one Chromium GUI opt-in. None was enabled or converted into a passing live test.

Contract coverage includes independent UUIDs, caller forgery, exact Unicode input,
registered references, encoder identity, dimensions, non-finite/zero/malformed vectors,
normalization, overflow and preprocessing mismatch before encode, authentication,
Host/Origin/query/resource limits, unsupported batch/version, repeated requests,
provider/audit failures and timeout slot retention. Existing classification/frozen
retrieval/shadow compatibility is exercised without live weights or provider calls.

## Protected-file preservation evidence

The following SHA-256 values were recorded before implementation and rechecked
unchanged. These paths must never enter the prerequisite commit:

.idea/vcs.xml 55768f1f84fb117f1d0fc383e180b5d0aa5e5e6584c8c4a2995c15b4237f0972
PHASE3D.md 44b8f12953e8d867f62ff534304db0448865dca216d5858a6b872ad8703e4b9a
PHASE3D_COMMIT_PROPOSAL.md 212ba0213c85347f8d335fb53f4ce6b22315941f56089802620dd67dd6b43b5d
src/f11_evaluation.py b0b827bdf41b6c7297b768db6ba2fabf909ced7cfb88b25b986aa0d18b190cb6
tests/test_f11_evaluation.py f2350ea9b6c95fd5f858d30dd755e6d5eb925ac182ee7a829fcb3ee835012ab6
tools/evaluate_f11.py 48de4aca3ee792bd426d6986b16f2911bf1ca508220ed9a090064c4336fe31d3
tools/f11_argus_probe.py 9555ceda05fd47d0288ddd6580845874f575ea56a6cf15765359eb500d990567

The existing F11 mandatory-subject diagnostic remains unresolved; broad defense
classification and semantic similarity do not prove monitored-topic satisfaction.

## Checkpoint and next boundary

After successful final verification and exact staged diff review, the authorized
separate checkpoint is feat(embeddings): add versioned provider execution provenance,
with the baseline HEAD above as parent and only the seven listed paths. Its exact
identity and post-commit index/status will be recorded in Core's CF-2D report;
this report cannot contain its own commit hash. No push/merge/rebase/branch change.
Core may continue only after that checkpoint. Its semantic workflow must reject v1
or missing execution provenance, use independent wire validation, and preserve the
authenticated HTTP boundary. No AIC Python import/shared ORM is authorized.
