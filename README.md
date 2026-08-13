# Agentic CI/CD — Orchestrator

Stage-1 implementation of the *Agentic CI/CD Pipeline Automation* PRD (v2.0). This
repo is the **Orchestrator** — the human entry point — and the hub that documents
the whole system. It classifies each repository and routes it to the matching CI
worker agent, which authors a CI pipeline and opens a pull request.

## The system (standalone repos)

| Repo | Role |
|------|------|
| [agent-core](https://github.com/Komali612/agent-core) `@v0.2.0` | shared framework (HTTP service, config, LLM tool-loop) — every agent installs it |
| [agent-contracts](https://github.com/Komali612/agent-contracts) `@v0.1.0` | shared pydantic models + `AgentClient` (the inter-agent comms) |
| [ci-authoring](https://github.com/Komali612/ci-authoring) `@v0.1.1` | the deterministic Discover→Generate→Validate→Deploy engine, shared by both CI workers |
| [netcore-ci-agent](https://github.com/Komali612/netcore-ci-agent) | .NET Core 6/7/8 CI worker (Linux / .NET CLI) |
| [netlegacy-ci-agent](https://github.com/Komali612/netlegacy-ci-agent) | .NET FX 4.8 CI worker (Windows / MSBuild) |
| **orchestrator-agent** (this repo) | classify → route → exception list; serves the repo-URL UI |

```
   repo / list / org ──▶  orchestrator  ──classify──▶ dotnet_core ──▶ netcore-ci-agent ─┐
   (UI at GET / or                       └─────────▶ dotnet_framework ▶ netlegacy-ci  ─┤ ci-authoring
    POST /run)                           └─ unknown ─▶ exception list                  ─┘  engine
                                                                          └─▶ opens a PR (never merges)
```

## Run it

The orchestrator is the single entry point — you never pick a stack.

```bash
uv sync
cp .env.example .env          # set GITHUB_TOKEN; optional AGENT_MODEL + ANTHROPIC_API_KEY for LLM classify
uv run agent                  # http://localhost:8080  — open it in a browser for the UI
```

Or via API: `POST /run` with `{"input": {"repo_url": "https://github.com/owner/repo"}}`
(also accepts `{"repos": [...]}` or `{"org": "..."}`). Returns an `OrchestrationReport`.

`samples/` holds a `.NET Core` and a `.NET Framework` app with no CI — point the
orchestrator at copies of these to see the workers author a pipeline.

## What the pipelines contain (Stage 1)

Deterministic, template-generated, opened as a PR for human review (never merged):
build → unit tests → **SonarQube** (Fortify SAST substitute) → **Trivy** filesystem
scan (free Sonatype/Wiz substitute; fails on a CRITICAL finding). NetCore runs on
Linux/.NET CLI; NetLegacy on Windows/MSBuild with no container/Helm.

## PRD coverage (Stage 1)

| Area | Implemented | Deferred (Stage 2/3) |
|------|-------------|----------------------|
| Orchestrator | FR-0.1 traverse repo/list/org · 0.2 classify+route · 0.4/0.5 exception list · 0.6 never authors | 0.3 call CD after CI (CD pending) |
| NetCoreCI | FR-N.1 discover · N.3 configurable steps · N.4 triggers · N.5 runner · N.6 build · N.7 tests+Sonar · **N.8 SCA via Trivy** · N.11 validate+3-retry · N.12 PR | N.2 in-place repair · full SAST/DAST · N.9 monitoring · N.10 Docker/SBOM/Nexus/Helm |
| NetLegacyCI | FR-L.1/L.4/L.5 Windows+MSBuild · tests+Sonar+Trivy · validate+retry · PR | in-place repair · MSBuild/VS per-app mapping · SAST/DAST · monitoring · MSI packaging |
| Cross-cutting | CR-2 configurable steps · CR-1 fail on test + critical Trivy · NFR-2 no self-merge · NFR-3 3-retry cap | CR-3 in-place repair · CR-1 SAST/DAST gates · NFR-1 async scale-out |

**Not started (pending customer input, PRD §7/§9):** the two COBOL CI agents and all four CD agents.

## Deploy (Kubernetes)

Each agent ships its own image + Helm chart. Give each worker a `GITHUB_TOKEN`
secret; give the orchestrator the worker URLs (`WORKER_NETCORE_CI_URL`,
`WORKER_NETLEGACY_CI_URL`) and, optionally, `ANTHROPIC_API_KEY` for LLM-assisted
classification.

```bash
make image && make deploy
```
