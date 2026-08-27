---
title: EMR Ad-hoc Job Automation Framework
domain: Platform / Ops
owner: Data Engineering - Platform
last_updated: 2026-04-12
---

## Problem
Ad-hoc Spark jobs previously required Infra approvals, PuTTY access, manual
spark-submit and manual cluster termination — about 1 hour of overhead per run.

## Solution
AWS Step Functions state machine that:
1. Provisions an EMR cluster from a parameterised template
2. Submits one or more Spark steps sequentially
3. Monitors step status
4. Sends SNS alerts on failure
5. Always terminates the cluster (success or failure)

## Trigger
AWS Lambda execution interface — engineers start jobs from the AWS Console
(or invoke API) with JSON parameters: job name, S3 script path, instance type,
step args. No PuTTY or Infra ticket required for standard ad-hoc runs.

## Parameters (Lambda event)
```json
{
  "job_name": "adhoc_property_backfill",
  "script_s3": "s3://de-scripts/adhoc/property_backfill.py",
  "instance_type": "m5.xlarge",
  "instance_count": 3,
  "args": ["--as-of", "2026-04-01"]
}
```

## Outcomes
- Provisioning → termination: ~1 hour → a few minutes
- Safe after-hours execution
- Idle cluster cost reduced via guaranteed termination
- Berkadia HiFi Award for engineering efficiency impact

## Support
- State machine ARN: `arn:aws:states:...:AdhocEmrRunner`
- Failure SNS: `de-adhoc-alerts`
- Do not bypass termination; override only with platform lead approval
