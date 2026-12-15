# Repository structure

```text
app/main.py                 FastAPI routes, validation, demo domain state
tests/test_api.py           API behavior tests
1-architecture/             Architecture and repository guidance
2-agent-planning/            Work packages, dependency graph, scaling, briefs
4-review/                    Review findings and merge recommendation
5-decisions/                 Decisions and scorecard
evidence/                    Test evidence and known limitations
README.md                    Setup, run, test, limitations
requirements.txt             Python dependencies
```

Keep HTTP transport concerns in the API layer, authorization in reusable domain/service functions, persistence behind repositories, and external notification delivery behind an adapter. Tests should exercise public API behavior and isolate state between cases.