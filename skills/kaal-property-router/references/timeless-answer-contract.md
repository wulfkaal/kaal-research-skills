# Timeless answer contract

Every response this candidate emits is an instance of `TimelessAnswerEnvelope/v1`. The contract is
normative and is validated offline by `scripts/check_answer_envelope.py`.

## Mandatory on every response, including refusals

- `property`: the routed property or `none`.
- `disposition`: one of `answered_from_frozen_record`, `source_unavailable`, `refused`, `no_fit`.
- `asOf`: the as-of instant of the frozen record set the answer was drawn from. It is never the
  current time and never a statement about the present.
- `sourceSnapshotDate`: the snapshot date of the cited source, `2026-08-29` for this candidate.
- `frozenRecordIds`: the exact frozen records relied on; non-empty for a substantive answer.
- `contentAuthority` and `operationalMaturity`: closed enumerations, non-substitutable.
- `liveStateAsserted`: always `false`.
- `candidateNotice`: the exact private-unapproved timeless notice.

## Prohibited response keys

These keys must never appear in a response, in any casing or nesting:

- `active`
- `adoption`
- `availability`
- `callability`
- `callable`
- `currentCapabilities`
- `currentPhase`
- `currentStanding`
- `currentStatus`
- `customers`
- `installations`
- `invocations`
- `latest`
- `liveStatus`
- `production`
- `registered`
- `registrationStatus`
- `uptime`
- `users`

Their absence is checked mechanically. A response that carries any of them is rejected before it is
returned, regardless of the value.

## Refusal

A refusal is a complete, correct answer. It carries `disposition: refused` and a closed
`refusalReason`. It does not apologise for the absence of live data, does not speculate, and does not
offer to retrieve anything.

`source_unavailable` is used when a frozen record would have been the right source but is absent.
`refused` is used when the question asks about live or current state, which this release does not
answer at all.

## Unmintable value

`operationalMaturity: authority_valid_production` requires live verifier output. This release has no
live verifier, so the value cannot be minted here and the envelope validator rejects it.

## Additive correction

Corrections and revocations are additive records under `AdditiveWithdrawalRecord/v1`. Each new record
binds the prior record's SHA-256. Nothing is deleted, no record is edited in place, and a `latest`
projection is computed from the append-only chain rather than substituted for it.
