# Clinical reports heading: reviewed successor admission

The target-role heading migration's 131 original input hashes are immutable.
The clinical director reports screen is one of those 131 files. Its historical
migration output is preserved at main commit
`a36a125253cf729c50ce7a68ad5c9de0dfaa279b` (byte-identical to the #244
integration baseline). Its SHA-256 is
`9cda82adcc4084b1422c430fd4b80bfa024c1e1b0a1af4f33fb1f6d3f2bc8352`.
Reversing the exact heading substitution recovers the original pinned source,
and the original migrator must produce this exact historical output, then
reject a second migration (idempotence).

The later #247 role-workspace correction deliberately removed simulated
readiness, unsupported active buttons, and unverifiable accessibility claims;
it also made the title responsive. #248 combined that correction. This
successor uses existing shared `PrimeStatusBadge` with muted tone and
`PrimeText` with inherited body-small typography and inverse-surface
foreground, rather than introducing new local style declarations. The final
clinical reports source is independently pinned as
`79f89d6a959185e8e6b865b6624a2a1c4814bdcee12a2c9ec86759b572c0c9c8`.

The migration test admits exactly that reviewed file and byte sequence and
requires one unchanged canonical role heading, no obsolete heading, exact
historical output, original input digest, exact migration output, idempotence
and compile-test import. The other 130 migration inputs follow the original
test path with their exact digest and output preserved. Changing the reviewed
file outside the heading, changing the heading, restoring false readiness or
active placeholder actions, using another path, or altering historical source
must fail admission. The migrator and original manifest are unchanged.

This is not a readiness, registration, grant, clinical-data or production
release claim. Full Flutter role tests and both style guards remain required.
