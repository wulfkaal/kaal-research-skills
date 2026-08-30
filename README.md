# kaal-research-skills — 0.0.0-candidate.14

Status: **public candidate. Not Wulf ACCEPT. Not signed. Not attested. Not live.**

Parent candidate id: `kaal-research-suite:0.0.0-candidate.14`

This is a **new parent candidate** implementing `TIMELESS_READ_ONLY_RESEARCH_ONLY`.
It is not an edit of candidate.10 (`82163fdc…`) and not a mutation of private
candidate.12. Those remain immutable historical inputs.

## What this is

A minimum timeless research surface: six skills copied from private candidate.12
canonical skill bytes, plus the property router. Every skill refuses current or
live operational state and answers only from frozen records with `timestamp`
and `as-of`.

Skills:

- `kaal-property-router`
- `kaal-afmr-research`
- `kaal-agentic-substrate-research`
- `kaal-open-standing-research`
- `kaal-trustcarry-research`
- `kaal-wulf-research`

Commerce is not rebound here. ASTAR and SLAR skills are not included. There are
no live routes, live authority objects, GCP, Cloudflare fallback, Worker, KMS,
Firestore, D1, Durable Object, billing, or new Ed25519 ceremony.

## Keyless attestation (not run)

`.github/workflows/keyless-release.yml` is SHA-pinned GitHub Actions OIDC +
Sigstore Public Good, `workflow_dispatch` only, no `pull_request`, no secrets,
minimum permissions. It is **not** dispatched by this candidate. No GitHub
Release is created. No attestation is produced until a later exact-hash
authorization.

An attestation from that workflow would prove build origin and artifact
integrity only. It would not prove Wulf's substantive approval.

## Bound design (immutable inputs)

- No-billing option SHA-256 `34d2bf9d35a3cf70f3032fc20d57b1132554bb423e1937d6b8b81ca6359719c8`
- Keyless addendum SHA-256 `c5211fb16a139deea292702be750858b73c5f8c4238c2e7bfced89ed6c7c2796`
- Candidate.10 freeze SHA-256 `82163fdcafb3ba886585c5f5e93140c7875b45c5d09a1f8df20094a358d4db32`
- Candidate.10 release-set SHA-256 `98d737c012e6801c1e42abfcc82b64720538d7499a1677ca728f234bdefd07ca`
- Commerce Candidate.11 freeze SHA-256 `196d90df37c2921c317ccb61502e1f0f554f7b07dc68b1b320adab428a532dff`
- Protected corpus 5288 index SHA-256 `e57542cfd4621e616731e55fd8145e373784df790ffa891539b7f8fa2e2d068c` (read-only; not shipped)

## Refusal

Live or current operational-state questions: `source_unavailable` or `refused`.
See each skill's `references/live-state-refusal-policy.json`.
