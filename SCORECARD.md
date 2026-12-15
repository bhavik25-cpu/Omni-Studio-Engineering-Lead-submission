# Self-score (provisional, evidence-based)

| Criterion | Weight | Score (1–4) | Evidence and reason |
|---|---:|---:|---|
| C1 Architecture/domain | 20% | 2 | [Architecture](1-architecture/ARCHITECTURE.md); high-level design exists, implementation has gaps |
| C2 Parallel-agent planning | 20% | 2 | [Workplan](2-plan/WORKPLAN.md), [DAG](2-plan/DAG.md), [Scaling](2-plan/SCALING.md); planning exists, no actual parallel sessions |
| C3 Agent briefs/specs | 15% | 2 | [Briefs](2-plan/briefs/); briefs exist but no agent execution evidence |
| C4 Codebase structure | 10% | 2 | [Repo structure](1-architecture/REPO-STRUCTURE.md); runnable demo exists but required build packaging is partial |
| C5 Verification/QA | 15% | 1 | [Build evidence](3-build/EVIDENCE.md); tests incomplete, no independent QA, retry missing |
| C6 Judgment under ambiguity | 10% | 2 | [Decisions](5-decisions/DECISIONS.md); safe assumptions documented |
| C7 Review/leadership | 10% | 1 | [Review](4-review/REVIEW.md); original Appendix C PR diff not available in this workspace, so this is not a valid source-PR review |

Scores are intentionally conservative. Raise only when matching artifacts, commands and genuine logs exist.
