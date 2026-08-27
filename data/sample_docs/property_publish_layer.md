# Sample data-engineering knowledge base for the RAG demo.
# Fictional / anonymized — safe to put on GitHub.

---
title: Platinum Property Publish Layer
domain: Property
layer: Publish (Gold)
owner: Data Engineering - Platinum
last_updated: 2026-06-15
---

## Purpose
The Property Publish layer delivers curated, de-duplicated property master records
for analytics and downstream applications (Power BI, CRM enrichment, loan systems).

## Pipeline
- Source systems: CRM, listing feed, valuation vendor, tax assessor files (4 of 14+ Platinum sources)
- Processing: Stage → Map → Identify → Collate → Publish (medallion-style lakehouse)
- Runtime: PySpark on AWS EMR and Databricks Workflows
- Storage: Delta Lake tables on S3, registered in Glue Data Catalog

## Key tables
| Table | Description |
|---|---|
| `publish.property_master` | Golden property record (SCD Type 2) |
| `publish.property_address` | Normalized address attributes |
| `collate.property_match_keys` | Matching keys used for entity resolution |

## Schema highlights — publish.property_master
| Column | Type | Notes |
|---|---|---|
| property_sk | BIGINT | Surrogate key |
| property_bk | STRING | Business key (source-system composite) |
| property_name | STRING | Display name |
| property_type | STRING | Multifamily, Office, Retail, Industrial, Mixed |
| city | STRING | |
| state | STRING | US state code |
| effective_from | DATE | SCD2 start |
| effective_to | DATE | SCD2 end; NULL = current |
| is_current | BOOLEAN | True for active version |
| source_system | STRING | Originating system code |
| load_ts | TIMESTAMP | Pipeline load timestamp |

## Incremental processing
Publish uses Delta Lake MERGE upserts (not full refresh). ACID transactions,
schema evolution and time travel are enabled. Z-ORDER on `state`, `property_type`.

## Data quality checks
- Null check on `property_bk`, `property_type`
- Duplicate check on current `property_bk` where `is_current = true`
- Volume threshold: ±20% vs trailing 7-day average
- SNS alert on failure; Step Functions retries twice before failing the run

## Ownership & support
- Pipeline DAG / Workflow: `platinum_property_publish`
- On-call: Data Engineering Platinum channel
- Runbook: see `mdm_reconciliation_runbook.md` for cross-platform parity checks
