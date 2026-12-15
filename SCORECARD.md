# Self-score (provisional, evidence-based)

| Criterion | Weight | Score (1–4) | Evidence and reason |
|---|---:|---:|---|
| C1 Architecture/domain | 2 | 20% | [Architecture](1-architecture/ARCHITECTURE.md), [Appendix A](fixtures/solution-architect/brief.md), [Appendix B](fixtures/solution-architect/seed.json); domain and boundaries documented, local demo remains in-memory |
| C2 Parallel-agent planning | 2 | 20% | [Workplan](2-plan/WORKPLAN.md), [DAG](2-plan/DAG.md), [Scaling](2-plan/SCALING.md); plan exists, required concurrent sessions not executed |
| C3 Agent briefs/specs | 2 | 15% | [Briefs](2-plan/briefs/); briefs exist, no real agent handoff evidence |
| C4 Codebase structure | 2 | 10% | [Repo structure](1-architecture/REPO-STRUCTURE.md), [Build](app/main.py); coherent local demo, but no durable storage |
| C5 Verification/QA | 1 | 15% | [Evidence](3-build/EVIDENCE.md); acceptance tests added but execution and independent QA evidence are still pending |
| C6 Judgment under ambiguity | 2 | 10% | [Decision log](5-decisions/DECISIONS.md); safe assumptions and open questions documented |
| C7 Review/leadership | 3 | 10% | [Review](4-review/REVIEW.md); supplied Appendix C diff reviewed with ranked findings, merge decision, fix brief, and teaching note; test execution of that exercise was not independently reproduced |

Scores are conservative and provisional. Do not raise them without matching artifacts, executed commands, and genuine logs.
