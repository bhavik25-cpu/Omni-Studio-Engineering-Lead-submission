# Scaling from 3 to 100 agents

- **3 agents:** one owns API/domain, one owns authorization/time, one owns notification/tests; one separate QA session validates acceptance criteria. Human lead freezes contracts and resolves integration.
- **10 agents:** split each bounded package into implementation and tests; add an integration coordinator; cap concurrent writers to shared modules.
- **25 agents:** package registry, explicit dependency DAG, branch-per-package, contract CI, automated ownership checks and merge queue.
- **50 agents:** domain-aligned squads with squad leads; independent test environments; schema/API compatibility gates; staged integration.
- **100 agents:** 10 domain pods of 8–10 agents, each with a human owner; central architecture/security/release council; agent concurrency limited by dependency graph rather than raw headcount.

At every scale: immutable task briefs, explicit input/output contracts, small commits, deterministic tests, secret redaction, provenance logs, no direct writes to protected branches. Two independent AI QA passes plus human gate are required by the proposed operating model; no such runs are claimed for this submission.
