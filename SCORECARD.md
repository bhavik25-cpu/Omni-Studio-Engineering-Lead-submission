# Self-score (provisional, evidence-based)

| Criterion | Weight | Score (1–4) | Evidence and reason |
|---|---:|---:|---|
| Architecture/domain | 20% | 2 | [Architecture](1-architecture/ARCHITECTURE.md), Appendix A/B fixtures; domain boundaries documented, but demo persistence is in-memory |
| Parallel-agent planning | 20% | 2 | [Workplan](2-plan/WORKPLAN.md), [DAG](2-plan/DAG.md), [Scaling](2-plan/SCALING.md); planning exists, required concurrent sessions not executed |
| Agent briefs/specs | 15% | 2 | [Three briefs](2-plan/briefs/); contracts exist, no actual agent handoff logs |
| Codebase structure | 10% | 2 | [Repo structure](1-architecture/REPO-STRUCTURE.md), [API](app/main.py); runnable thin slice, not production modularity |
| Verification/QA | 15% | 1 | [Evidence](3-build/EVIDENCE.md); tests authored, execution and independent QA not yet verified |
| Judgment under ambiguity | 10% | 2 | [Decision log](5-decisions/DECISIONS.md); DST and shared-overview assumptions documented |
| Review/leadership | 10% | 3 | [Review](4-review/REVIEW.md); supplied Appendix C diff reviewed with ranked findings, merge decision, fix brief and teaching note; exercise tests not independently reproduced |

Scores are intentionally conservative. Raise only when corresponding artifacts, executed commands, and genuine logs exist.
