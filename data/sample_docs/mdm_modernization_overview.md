---
title: MDM Modernization Overview
domain: MDM
owner: Data Engineering - MDM
last_updated: 2026-07-01
---

## Background
Legacy Master Data Management ran as 20+ SQL stored procedures on a sequential,
row-oriented engine. The modernization rewrote those procedures as modular PySpark
applications on Amazon EMR and Databricks.

## Scale
- Daily volume: 500+ GB
- Runtime improvement: approximately 3 hours reduction vs legacy
- Domains in scope: Property, Party (Account/Contact), Loan reference

## Architecture
1. Extract legacy procedure logic into documented transformation specs
2. Implement equivalent PySpark jobs (partitioned, parallel joins/aggregations)
3. Run dual-write / dual-run period
4. Reconcile legacy vs modernized outputs (see reconciliation runbook)
5. Cut over consumers; decommission legacy jobs

## Key Spark jobs
| Job | Replaces | Notes |
|---|---|---|
| `mdm_party_match` | `usp_PartyMatch`, `usp_PartyMerge` | Fuzzy + exact matching |
| `mdm_property_rollup` | `usp_PropertyRollup` | Aggregations by property_bk |
| `mdm_loan_ref_sync` | `usp_LoanRefSync` | Incremental CDC-style sync |

## Tooling used during modernization
- Databricks notebooks for profiling and Spark UI bottleneck analysis
- Python/PySpark/SQL reconciliation framework
- SNS alerts on job failure
- LLM assistants (Cursor) to accelerate SQL → PySpark conversion drafts (human-validated)

## Outcomes
- Legacy procedures decommissioned after parity sign-off
- Recognised with Berkadia Leaf Award for the programme
