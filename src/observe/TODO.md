---
description: "Open items of observe."
tags: [todo, src, observe]
timestamp: 2026-12-10T01:59:58Z
---

# TODO: observe

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Alert on the 2 expected sources | `ops/alerts.yaml` has a rule for each alarm of [docs/runbook.md](../../docs/runbook.md) that reads a metric of the code. The daily probe (`make probe`) and the return rate of referrals emit no metric, so they have no rule. The receivers are `[Assumption]` and no Alertmanager is set up | owner |
