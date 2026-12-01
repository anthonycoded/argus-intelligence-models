# AIC-1 embedding execution provenance v2

December 1, 2026. Additive CF-2D-P prerequisite; experimental software contract.

## Wire boundary

POST /v2/embeddings uses the unchanged closed ContentInput request: one inline
UTF-8 text or one registered source reference, exact content SHA-256, caller request
UUID/article identity, explicit processing attestation and handling basis. Arrays
and batch fields are rejected (422). No batching, caching or version negotiation
headers are supported. Unsupported endpoint versions return 404. V1 embeddings,
classification, frozen retrieval, readiness and their schemas remain unchanged.

A successful response is the closed EmbeddingV2 schema in src/inference_contracts.py,
schema_version aic-embedding-response.v2. tests/fixtures/embedding_v2.json is a
synthetic wire golden with a unit-basis vector; its token IDs are synthetic, not a
claim about real MiniLM tokenization. Core must maintain its own fixture/validator.

## Observed versus supplied identity

request_id is a caller correlation ID echoed without authority. article_id is caller
metadata and is not needed in the v2 response: a request has exactly one input and
one vector. content_sha256 is independently recomputed by the service/runtime from
the actual resolved input and compared with the request hash. input_utf8_bytes counts
that input without Unicode normalization. A registered reference is resolved under
the existing frozen-index permission checks before hashing or encoding.

encoder is the loaded runtime identity established by existing verified snapshot
revision, complete directory SHA-256 and numeric-head matching. It is never selected
from request JSON. It retains 384 dimensions, max_sequence_length 256 and normalized
true. dimension is measured from the produced vector; the closed response checks
384 finite numeric values and Euclidean norm within absolute 1e-4 of one. Malformed,
zero, non-finite or wrong-dimensional vectors produce 503, without a success receipt.

execution reuses the existing Execution contract (UUID, CPU, elapsed milliseconds).
The UUID is generated in the worker immediately before this embedding operation,
retained through response construction and returned only after validation and any
configured audit append succeed. It is independent of caller IDs. Repeating an
identical request causes a new operation and a distinct execution UUID. There is no
cache: no fresh ID is assigned to a reused vector. Failed operations return no
successful receipt, although work might have taken place before failure.

## Submitted text and actual model representation

V2 adds Runtime.embed_observed. The verified runtime Transformer tokenizer receives
the same stripped text and optional Transformer lowercase handling used by the
SentenceTransformer pipeline. No new normalization of canonical submitted text is
introduced. The model tokenizer can itself lowercase, normalize accents and split
WordPieces; full-input hashing does not claim byte-preserving model tokenization.

Implicit default encoder prompts are rejected before encode, so an unobserved
prompt cannot change the hashed model input. The untruncated token IDs, including
special tokens, must fit within 256. They must
also exactly equal encoder.tokenize's effective input IDs before encode is called.
An unsupported preprocessing layout, mismatch or overflow fails closed with existing
503 provider-state semantics; no partial vector/receipt is returned. token_count
counts these IDs. token_ids_sha256 hashes ASCII JSON integer IDs with separators
(',', ':'). preprocessing minilm-wordpiece-strip-lower.v1 identifies this reviewed
profile; truncated is always false on success. These fields distinguish original
text from transformed model representation. They do not prove that the model
semantically understood every part of the text. Tokenization happens twice for
verification; model encode occurs once. Only controlled doubles were used to test it.

## Transport, failures and recovery

Existing exact Host, loopback peer, no Origin/query, dedicated X-API-Key, JSON unique
members, 128 KiB body and 16,000-character limits apply unchanged. One worker/slot,
bounded deadline, 429 busy, 504 timeout and 503 provider/audit failures remain. A
native operation surviving timeout keeps the slot busy until it really finishes.
Input/token/vector validation failure is not a negative relevance judgment.

No provider execution database or durable receipt lookup was added. Response loss
can leave a completed execution unknown to Core. Explicit retries may execute again;
they receive distinct UUIDs. No exactly-once inference, durable reconciliation,
cross-service atomic revocation, model-quality validation or operational readiness
is claimed. Provider execution identity is provenance, never content authorization,
classification authority, routing permission or evidence of model quality.

No weights, tokenizer artifacts, indexes, classifier policy, F11 files, IDE state,
feature flags or service activation are changed. Live-model evaluation remains a
separate authorization after cached artifact/profile review and source rights.
