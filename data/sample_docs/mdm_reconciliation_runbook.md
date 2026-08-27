---
title: MDM Reconciliation Runbook
domain: MDM
owner: Data Engineering - MDM
last_updated: 2026-07-10
---

## Purpose
Validate parity between legacy MDM outputs and modernized PySpark outputs before
and after cutover. Used for migration verification, audit reporting and production
monitoring.

## Framework
Language: Python + PySpark + SQL
Checks performed:
1. **Schema validation** — column names, order, nullability
2. **Datatype validation** — Spark/legacy type mapping (e.g. DECIMAL precision)
3. **Record-level validation** — hash compare on business keys
4. **Aggregate validation** — counts, sum of amount fields, distinct BK counts
5. **Data-quality validation** — null %, duplicate current keys

## How to run
```bash
spark-submit jobs/reconcile_mdm.py \
  --legacy-path s3://.../legacy/party/ \
  --modern-path s3://.../mdm/party/ \
  --domain party \
  --as-of 2026-07-01
```

## Pass / fail thresholds
| Check | Pass criteria |
|---|---|
| Schema | Exact match |
| Record count | Diff ≤ 0.1% |
| Hash mismatch rate | ≤ 0.05% of keys |
| Aggregate sums | Diff ≤ 0.01% |

## Failure handling
- Mismatches written to `audit.reconciliation_exceptions`
- SNS topic `mdm-recon-alerts` notified
- Do not decommission legacy until 5 consecutive green daily runs

## Common interview / support questions
- What does a hash mismatch mean? Same business key, different column values after normalization.
- Who owns sign-off? Domain data steward + DE lead.
- Where are exception reports? `audit.reconciliation_exceptions` + Athena view `v_recon_daily`.
