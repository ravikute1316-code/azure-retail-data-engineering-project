# Operations runbook

## Daily checks
- Review ADF Monitor for failed, cancelled, and long-running pipeline runs.
- Capture pipeline run ID, failed activity, error code, and timestamp.
- Confirm source file arrival, schema, delimiter, encoding, and size.
- Verify ADLS permissions and linked-service authentication.
- Review Databricks job output and cluster events.
- Compare source, Bronze, Silver, and Gold row counts.
- Run data-quality checks before publishing curated data.

## Common incidents
| Symptom | Checks | Resolution |
|---|---|---|
| ADF copy fails | Linked service, permissions, source path, firewall | Correct access/path/network configuration; rerun safely |
| File not found | File arrival and exact path | Confirm upstream delivery; follow the agreed missing-file policy |
| Databricks job fails | Notebook logs, cluster state, runtime | Fix code/configuration and retry after checking partial output |
| Duplicate records | Business key and rerun behavior | Deduplicate by key and implement idempotent writes |
| Unexpected row-count drop | Filters, nulls, schema drift, reject count | Compare stage counts and quarantine invalid records |
| SQL load fails | Schema, data types, constraints, permissions | Correct mapping/constraints and retry safely |

## Safe rerun principles
Use a stable business key, load date, and batch/run identifier. Write to a staging location and publish only after validation. Avoid blindly appending a batch twice.
