# Settlement recovery procedure

| Evidence | Operator action | Resume point |
| --- | --- | --- |
|  Publisher exits 75 after digest verification | Re-run failed jobs | Existing verified checkpoint |
|  Producer must be rebuilt | Re-run all jobs | New attempt-specific checkpoint |
|  Publisher exists 23 | Correct the source and dispatch clean | New workflow run |


Acceptance: 36 rows and 41,724 cents.

- Transient incident and retries: [https://github.com/vicjustine/flint-recovery/actions/runs/46085766322]
- Corrupt checkpoint refusal: [https://github.com/vicjustine/flint-recovery/actions/runs/46086720518]
- Clean recovery: [https://github.com/vicjustine/flint-recovery/actions/runs/46087216392]
