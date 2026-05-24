# Ethics, privacy, and authorization

This system handles data about children at extreme risk. The cost of an unauthorized leak, biased decision, or unsupervised AI action is enormous. These rules are non-negotiable.

## Hard rules

1. **No unauthorized access.** Every endpoint requires a verified responder identity. No public read endpoints exist for case data — only for the tip-submission portal.
2. **No autonomous escalation.** AI ranks; humans act. Every escalation passes through the Human Escalation queue.
3. **No facial recognition by default.** CCTV analysis prioritizes clothing, gait, companions, vehicle context. Face-match is reserved for explicit law-enforcement contexts with audit.
4. **No cross-case learning** without de-identification and explicit research approval.
5. **No public doxxing.** Social Signal Agent classifies and counts; it does not identify or surface named individuals to non-responders.
6. **Audit everything.** Every agent invocation, every data read, every escalation writes an immutable audit row.
7. **Minimize data.** Pull what the *active* case requires. Expire 30 days after case close.

## Bias hazards we know about

- **Risk scoring** can under-weight risk for certain demographics if trained on biased priors. MVP uses rule-based scoring with a hard floor by age + time elapsed; LLM only produces the recommendation text, not the score.
- **Tip triage** can over-classify tips from certain neighborhoods as "low credibility." We log raw classifications + reviewer overrides so reviewers can audit drift.
- **CCTV clothing match** is sensitive to skin tone in some vision models. Any vendor used must publish per-demographic accuracy.

## Misuse vectors to guard against

- Custodial-dispute weaponization — a parent reports a child "missing" to track the other parent's location. Identity Verification Agent must check for active custody disputes and route ambiguous cases to human review.
- Stalker-by-proxy — a bad actor poses as a guardian to extract a child's last-known location. Multi-factor consent for guardian reports is required.
- Vigilante mobilization — public tips portal must not echo case details that would enable mob action.

## What gets logged

For every agent invocation:
- agent name + version
- input hash (not raw input)
- output hash + confidence
- caller identity
- timestamp
- whether a stub was used

For every data access:
- table + row + columns read
- caller identity
- justification (linked case ID)

The audit log is append-only at the DB level and replicated to cold storage before case-close redaction.
