# Authority revalidation

[Catalogue](README.md) · Local model · [AC-001](../AC-001.md) · [tests](../ac-001/verify.py)

## Intent

Prevent a recurring task from relying on a grant that expired or was revoked during a read.

## Context and invariant

Dispatch, handoff, release and visibility are distinct decisions. The local model serialises each with grant changes.

**Invariant.** An invalid grant cannot pass the next protected boundary. A completed dispatch cannot be recalled. Follow-up needs a separate decision bound to the approved digest.

## Trade-offs and failure modes

Each check adds latency and dependence on the authority. During an outage the model refuses release. Replicated decisions could introduce a stale acceptance window.

**Alternative.** Use a bounded lease only if the residual revocation delay is acceptable. Route consequential follow-up through an independent reviewer.

## Verification

`test_T01` · `test_T02` · `test_T03` · `test_T06`

Expiry blocks dispatch. Revocation after dispatch prevents handoff. A prior release becomes invisible under the revoked grant. Distributed propagation remains unmeasured.

[AC-004](../AC-004.md#experiment) · [Target tests](../ac-004/experiment.py). `test_interleavings` compares cached and current authority. `test_incident_reinstatement` and `test_policy_restore` depend on the issuer advancing version numbers.

## References

[NIST Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final) · [RFC 7009, revocation context](https://www.rfc-editor.org/rfc/rfc7009.html)

References provide background. The case-specific design and test interpretation are original to this catalogue.
