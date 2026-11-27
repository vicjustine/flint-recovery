# Flint Recovery

Synthetic depot settlements used to rehearse a handoff after an intermittent
publish failure. Each workflow attempt produces or reuses a checksummed
checkpoint. The publication in this sandbox is an Actions artifact.

The invariant is 36 rows and a total of 41,724 cents. A transient publish
failure is retryable. A checkpoint integrity failure remains a rejection
on every retry.
