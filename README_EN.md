# scc-SKILLS

[![CI](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml/badge.svg)](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml)
[![Skill Evals](https://github.com/scchy/scc-SKILLS/actions/workflows/eval.yml/badge.svg)](https://github.com/scchy/scc-SKILLS/actions/workflows/eval.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](#development--governance)

> A discoverable, reusable, and verifiable collection of personal Agent Skills: AutoML, PyTorch training acceleration, study-material processing, code cleanup/refactoring, and periodic domain research.

[中文](README.md) | **English**

Each skill ships with its evaluation cases, and quality is enforced through deterministic CI, AI-assisted static review, and an A/B testing framework. Skills are installed by **copying or symlinking a directory** — no plugin marketplace or extra services required. The `competition/` directory is a local-only contest archive and is never committed.

Two kinds of readers:

- **Want to use a skill**: jump to [Quick Start](#quick-start) and the [Skills Index](#skills-index).
- **Want to add or modify a skill**: read [AGENTS.md](AGENTS.md), the [Authoring Conventions](docs/CONVENTIONS.md), and the [Evaluation Framework](docs/evaluation.md) first, then see [Development & Governance](#development--governance). Note: the authoring docs are written in Chinese.

## Contents

- [Quick Start](#quick-start)
- [Skills Index](#skills-index)
- [Project-level AGENTS.md Templates](#project-level-agentsmd-templates)
- [Skill Anatomy](#skill-anatomy)
- [Development & Governance](#development--governance)
- [Local Contest Archive](#local-contest-archive)
- [Community](#community)
- [Credits & License](#credits--license)

## Quick Start

### 1. Install a skill

Run from the repository root, substituting the skill path you need:

```bash
# Project level: only affects agents in the current project
mkdir -p .agents/skills
cp -R automl/fast-dl-training .agents/skills/

# User level: affects projects across this machine
mkdir -p ~/.agents/skills
cp -R code-cleanup/code-simplification ~/.agents/skills/
```

Symlinks also work and avoid stale copies, e.g. `ln -s "$PWD/automl/fast-dl-training" ~/.agents/skills/`. After installing, reload or start a new session in your host client so it rediscovers skills.

### 2. Trigger with natural language

```text
Use fast-dl-training to diagnose why my PyTorch epochs are so slow — measure a baseline first, don't jump straight to CUDA Graphs.
Use eda-feature-scan to profile feature distributions in /work/train.csv and generate a preprocessing config.
Use code-refactor-simplifier to converge the dual-track framework migration in this module; the public API must not change.
```

Skill bodies are written in Chinese, but each `description` declares its trigger scope and negative boundaries. The `evals/` directories are for evaluation only, not runtime dependencies.

## Skills Index

### `automl/` — AutoML & Deep Learning Training

| Skill | Purpose | Typical triggers |
|---|---|---|
| [eda-feature-scan](automl/eda-feature-scan/) | Two-stage tabular EDA scan producing encoding, imputation, and scaling configs | EDA, feature distribution, feature scan |
| [feature-engineer](automl/feature-engineer/) | Leakage-safe baseline feature engineering: imputation, row stats, datetime parts, categorical encoding | feature engineering, missing values |
| [fast-dl-training](automl/fast-dl-training/) | Performance design for new PyTorch training code; measurement, bottleneck diagnosis, and equivalent speedups for slow training | training speedup, slow epochs, low GPU utilization, DataLoader, torch.compile |
| [review-experiment](automl/review-experiment/) | JSONL experiment logs isolated by dataset fingerprint, with structured submission and history retrieval | log experiment, experiment review, query history |

`eda-feature-scan`, `feature-engineer`, and `review-experiment` are script-based skills supporting both local and ADK sandbox execution; `fast-dl-training` is a methodology skill with no scripts.

### `study/` — Study Material Processing

| Skill | Purpose | Typical triggers |
|---|---|---|
| [process-study-materials](study/process-study-materials/) | Papers/articles/repos → Chinese translation, repo cloning, offline explainer pages, and relation maps; optional Lark push | organize study materials, translate papers, explainer pages |

### `code-cleanup/` — Code Cleanup & Refactoring

| Skill | Purpose | Typical triggers |
|---|---|---|
| [remove-deadcode](code-cleanup/remove-deadcode/) | Batch dead-code deletion after scanning and LSP reference verification, protecting dynamic entry points | delete dead code, unused functions/exports/files |
| [cleanup-sprint](code-cleanup/cleanup-sprint/) | Repo-wide hygiene sweep across code, dependencies, docs, and tests, with baseline protection | repo cleanup, tech-debt sprint, code hygiene |
| [code-simplification](code-cleanup/code-simplification/) | Local, behavior-preserving readability simplification and de-over-engineering | simplify this code, reduce nesting, remove AI clutter |
| [code-refactor-simplifier](code-cleanup/code-refactor-simplifier/) | Cross-module structural/framework refactoring: architectural decoupling, dual-track migration, wrapper redundancy | architecture refactor, framework migration, God class |

### `research/` — Periodic Research

| Skill | Purpose | Typical triggers |
|---|---|---|
| [domain-research-weekly](research/domain-research-weekly/) | Multi-source retrieval by domain profile, dedup and incremental updates, illustrated weekly reports; optional Lark publishing | domain weekly report, weekly research, track latest progress |

## Project-level AGENTS.md Templates

`agents-md-templates/` holds standing-rule templates you can copy into other projects (these are not skills):

| Template | Contents | Best for |
|---|---|---|
| [BASE_AGENTS.md](agents-md-templates/BASE_AGENTS.md) | Project constitution: core engineering principles, anti-Frankenstein laws, directory hygiene, commit conventions, task routing | Root `AGENTS.md` of any coding project |
| [ANA_AGENTS.md](agents-md-templates/ANA_AGENTS.md) | Data & business analysis rules: ANA Struct five-chapter report skeleton, data gates, execution workflow | Data analysis / experiment attribution projects |

Usage: copy a template to your project root, rename it `AGENTS.md`, and adapt the task routing table and directory conventions to your project.

## Skill Anatomy

Each `<category>/<skill-name>/` directory is one self-contained skill:

- `SKILL.md` holds trigger metadata, the main workflow, and decision points; detailed docs go in `references/`, templates in `assets/`, and troubleshooting notes in `references/gotchas.md` (linked from the body).
- Workflow skills carry no scripts; script-based skills document both local execution and ADK sandbox invocation, with data I/O on absolute paths under `/work`.
- `evals/cases.md` is required for merging; `evals/RESULTS.md` keeps static-review or A/B test history.
- `CHANGELOG.md` is optional and records only user-visible behavior, trigger, compatibility, and migration changes; when present it must stay in sync with `metadata.version`.
- Full directory, frontmatter, config-externalization, script-output, and side-effect rules live in the [Authoring Conventions](docs/CONVENTIONS.md).

## Development & Governance

When adding or modifying a skill:

1. Read the target `SKILL.md`, `evals/cases.md`, and neighboring skills first; bump the version when behavior or trigger boundaries change.
2. New skills must declare `name`, `description`, and `metadata.owner` (semantic `metadata.version` recommended); the description states what it does, when it triggers, and the necessary negative boundaries.
3. Add at least 3 real evaluation cases with a judgeable rubric; update this README index when adding, removing, or re-categorizing skills.
4. Run deterministic checks first, then the targeted AI-assisted static review for new skills or behavior changes. Checks that were not run must never be reported as passed.

Local commands:

```bash
# Required before every commit; add --strict to fail on warnings too
python scripts/validate_skills.py
python -m compileall -q automl/ study/ code-cleanup/ research/ scripts/

# Add when external links changed
python scripts/validate_skills.py --check-links

# New skill / behavior change; requires GLM_API_KEY
python scripts/run_evals.py --only <skill>
```

Quality gates:

| Layer | What it does |
|---|---|
| [Deterministic CI](.github/workflows/ci.yml) | On push/PR: structural lint, internal-link and script-syntax checks (Python 3.8/3.12); external links checked separately, full-repo recheck weekly |
| [AI-assisted static review](.github/workflows/eval.yml) | Manual + weekly; scores writing quality on a 5-dimension rubric; average ≥3.5 and each dimension ≥2.0; unchanged skills are incrementally skipped |
| [A/B testing](docs/evaluation.md) | Same case with/without the skill, comparing accuracy, tokens, and latency; results recorded in `evals/RESULTS.md`; static review never substitutes for A/B |
| Semantic audit | Trigger probes and overlap analysis provide leads only; merging, splitting, or retiring skills is decided by the owner with human review |

AI review configuration: `GLM_API_KEY` is required; `GLM_BASE_URL` and `GLM_MODEL` can be overridden via environment variables or GitHub Variables. See the [Evaluation Framework](docs/evaluation.md) for endpoints, billing pools, and incremental rules.

## Local Contest Archive

`competition/` is excluded via `.gitignore` and holds contest prompts, agent configs, experiment records, and reports; structural and link checks skip it, and it **must never be committed**.

## Community

- Contribution flow and checklists: [CONTRIBUTING.md](CONTRIBUTING.md) (Chinese).
- Please follow the [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) in all discussions and collaboration.
- Report security issues privately per [SECURITY.md](SECURITY.md); do not disclose them publicly.

## Credits & License

- Sources of community-adopted skills are noted in each `SKILL.md`; the code-cleanup research notes live in [references/code_cleanup_skills_research.md](references/code_cleanup_skills_research.md).
- Engineering practices reference [Google Agent Skills](https://cloud.google.com/blog/topics/developers-practitioners/behind-the-scenes-how-we-build-test-and-scale-google-agent-skills) and the [Agent Skills open specification](https://agentskills.io/specification).
- License: [MIT](LICENSE).
