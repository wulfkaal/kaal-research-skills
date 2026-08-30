# Evidence policy

Use both axes for every material claim. Values are closed; unknown values fail closed.

`contentAuthority`: `published_scholarly_claim`, `wulf_approved_public_architecture`,
`tagged_public_reference_implementation`, `model_advisory_review`, or `no_public_evidence`.

`sourceClass` is separate from authority and may include `unpublished_manuscript_derived`. It never
upgrades either evidence axis.

`operationalMaturity`: `candidate_engineering`, `public_prelaunch_observation`, `accepted_release`,
`authority_valid_production`, `independently_verified_external_adoption`, or `no_public_evidence`.

The axes are non-substitutable. Report all applicable content classes and the lowest applicable
operational maturity. A model review is advisory, not scholarship or Wulf's position. An
unpublished-manuscript-derived record is never version-of-record scholarship. Unknown, conflicting,
or lossy mappings return `no_public_evidence`.

`authority_valid_production` is minted only from live verifier output. This timeless release has no
live verifier, so the value is unmintable here and `scripts/assess_evidence.py` rejects it with
`authority_valid_production_requires_live_verifier_absent_in_timeless_release`. The enumeration
itself is unchanged, so historical records that carry the value remain readable.
