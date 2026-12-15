# Repository structure

```text
app/main.py                         FastAPI API, local domain behavior
tests/test_api.py                   acceptance and regression tests
fixtures/solution-architect/        Appendix A brief and Appendix B seed
1-architecture/                     architecture, structure, agent rules
2-plan/                             work packages, DAG, scaling, agent briefs
3-build/EVIDENCE.md                 acceptance evidence and limitations
4-review/REVIEW.md                  Appendix C review findings
5-decisions/DECISIONS.md            decision log and open risks
logs/ORCHESTRATION.md               truthful agent-session disclosure
logs/ROHAN-ACCESS-REQUEST.md        tooling/evidence-route request draft
SCORECARD.md                        provisional self-assessment
.github/workflows/tests.yml         CI test workflow
requirements.txt                    Python dependencies
README.md                           setup and submission guide
```

Keep HTTP concerns in the API layer; extract reusable authorization, time parsing, repositories and notification delivery into modules as the demo grows. Production persistence should use tenant-aware repository queries and a transactional outbox.
