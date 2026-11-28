# Evidence classification

- `directly_supports`: the located observation or stated method/result establishes the narrow claim.
- `partially_supports`: supports only a qualified component.
- `contradicts`: source conflicts with claim.
- `contextualizes`: background, rationale, or related context only.
- `does_not_establish`: relevant source cannot justify the claim.

Confidence describes anchoring/interpretation confidence, not study quality. Keep direct findings, author interpretation, and independent transfer ideas in distinct fields.

## Claim categories (optional, backward compatible)

`claim_category` is independent of `evidence_relation`: the former describes the kind of statement, while the latter describes how the cited source bears on it.

- `Directly reported`: a source-reported observation, design fact or explicitly stated limitation; no implication of independent replication.
- `Reasonable interpretation`: the reader's qualified inference from observations. Attribute it to the reader and state its boundary.
- `Author interpretation`: an explanation or attribution the authors assert. Strong wording does not turn an interpretation into direct experimental proof.
- `Author speculation`: a tentative proposed explanation or future possibility, often signaled by may/could/might.
- `Not reported`: a defined item was not found in the inspected source scope. State that scope; inaccessible images do not justify this category.
- `Unable to determine`: the supplied/extracted evidence cannot settle the question, including image-only values awaiting visual review.

Older records without `claim_category` remain valid. New notes should include a `| Evidence ID | claim_category | Claim |` table; `note_validator.py` checks its values against JSON. This checks consistency only, not whether the classification is scientifically justified.
