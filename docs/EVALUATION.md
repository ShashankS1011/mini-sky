# Evaluation note (aggregate only)

A previous separate prototype evaluation of a single typed decision
recorded 22/24 exact proposals (20/22 remote and two local STOP controls),
22/22 remote structures valid, and one valid false action proposal on a
non-action request. No actions were executed. The requested and returned
model labels differed throughout; the model identity was not verified.
These facts are an aggregate, not an independently reproducible benchmark
in this public source release.

The earlier 9/20 result came from a different corpus and contract; no
controlled relative-improvement claim is valid. The new shape is a useful
hypothesis, not evidence of unrestricted semantic understanding.

The valid false action means the safety gate failed. It is important to
separate a structurally valid response, semantic correctness, permission,
execution and verification. Local STOP passing two cases is not a guarantee
against all unsafe requests.

No hidden evaluation input, expected labels, case-level results, digests,
real messages, keys or provider output are distributed. The 37 included
tests are authored offline validation tests, not language accuracy scores.
A future review requires a fresh blind evaluation and explicit approval
before any external provider or executable tools.
