---
title: Platinum Account & Contact Domains
domain: Account, Contact
layer: Publish (Gold)
owner: Data Engineering - Platinum
last_updated: 2026-05-20
---

## Purpose
Curated Account and Contact domains for enterprise CRM analytics and loan
origination reporting. Part of the Platinum platform covering 14+ source systems.

## Account — publish.account_master
| Column | Type | Notes |
|---|---|---|
| account_sk | BIGINT | Surrogate key |
| account_bk | STRING | Business key |
| account_name | STRING | Legal / DBA name |
| account_type | STRING | Borrower, Investor, Broker, Vendor |
| parent_account_sk | BIGINT | Hierarchy link; NULL for top-level |
| industry | STRING | |
| is_current | BOOLEAN | SCD2 current flag |
| effective_from | DATE | |
| effective_to | DATE | |

## Contact — publish.contact_master
| Column | Type | Notes |
|---|---|---|
| contact_sk | BIGINT | Surrogate key |
| contact_bk | STRING | Business key |
| account_sk | BIGINT | FK to account_master |
| first_name | STRING | |
| last_name | STRING | |
| email | STRING | Lowercased, validated |
| phone | STRING | E.164 when available |
| role_title | STRING | |
| is_current | BOOLEAN | SCD2 current flag |

## Lineage
- Stage: raw landing from Salesforce + internal CRM exports (S3)
- Map: field standardization, datatype casts
- Identify: entity resolution keys (email, phone, account_bk)
- Collate: survivorship rules (most recent non-null wins for demographics)
- Publish: Delta MERGE into gold tables; Athena + Databricks SQL exposure

## Common questions answered by this doc
- Which table holds current borrower accounts? → `publish.account_master` where `is_current = true` and `account_type = 'Borrower'`
- How are contacts linked to accounts? → `contact_master.account_sk` → `account_master.account_sk`
- Where is email validated? → Map layer; invalid emails nullified and logged
