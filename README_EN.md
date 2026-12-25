<div align="center">
  <img src=".github/assets/banner.svg" alt="scc-SKILLS banner" width="100%"/>

  <h3>Battle-tested Agent Skills — every one of them ships with evaluation evidence</h3>

  [![CI](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml/badge.svg)](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml)
  [![Skill Evals](https://github.com/scchy/scc-SKILLS/actions/workflows/eval.yml/badge.svg)](https://github.com/scchy/scc-SKILLS/actions/workflows/eval.yml)
  [![Skills](https://img.shields.io/badge/skills-12-blueviolet.svg)](#-skills-index)
  [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
  [![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](#-local-commands)
  [![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
  [![Stars](https://img.shields.io/github/stars/scchy/scc-SKILLS.svg)](https://github.com/scchy/scc-SKILLS/stargazers)

  [中文](README.md) | **English** · [⚡ 30-Second Start](#-30-second-start) · [🧰 Skills Index](#-skills-index) · [📚 Docs](docs/README.md) · [🤝 Contributing](CONTRIBUTING.md)
</div>

---

Other skill repos tell you what their skills *can do*; this one also proves *how well they do it* — **every skill ships with evaluation cases, guarded by three quality gates: deterministic CI, AI-assisted static review, and A/B testing**. Covering AutoML, PyTorch training acceleration, code cleanup/refactoring, study-material processing and daily learning, periodic domain research, and terminology-lever prompt optimization. Copy a directory and go — no plugin marketplace required.

> Skill bodies are written in Chinese; each `description` declares its trigger scope and negative boundaries in the user's language.

## ⚡ 30-Second Start

**Option 1: one-line install** (no clone needed; run with no arguments for an interactive picker — see `--help`):

```bash
curl -fsSL https://raw.githubusercontent.com/scchy/scc-SKILLS/main/scripts/install_skills.sh | bash -s -- fast-dl-training
```

**Option 2: manual copy**:

```bash
git clone https://github.com/scchy/scc-SKILLS.git
cp -R scc-SKILLS/automl/fast-dl-training ~/.agents/skills/   # user level: works across all projects on this machine
```

Then say one sentence in your agent session:

```text
Diagnose why my PyTorch epochs are so slow — measure a baseline first, don't jump straight to CUDA Graphs.
```

That's it: the skill loads automatically, and the agent goes from "guessing" to "diagnosing step by step against a measurement checklist". Use the installer's `--project` flag for a project-level install (or `.agents/skills/` manually); `--all` installs everything, `--remove` uninstalls, `--force` overwrites; symlinks (`ln -s`) also work and avoid stale copies. After installing, reload or start a new session in your host client so it rediscovers skills.

## 💡 Why Skills

| Without Skills | With Skills |
|---|---|
| Paste context, rules, and preferences every time | One trigger phrase loads a stable workflow |
| Agent improvises; quality is a lottery | Fixed decision points, graceful degradation, and completion checks |
| No way to measure effectiveness | `evals/cases.md` + three quality gates — evidence, not vibes |

**Example** — ask `fast-dl-training` to diagnose slow training and instead of generic advice like "try a bigger batch size", you get a full "measure → locate → prescribe → verify" loop (demo in Chinese):

<div align="center">
  <img src=".github/assets/demo-fast-dl-training.gif" alt="fast-dl-training demo: from baseline measurement to a 3.2x speedup" width="760"/>
</div>

## 🧰 Skills Index

### `automl/` — AutoML & Deep Learning Training

| Skill | Purpose | Typical triggers |
|---|---|---|
| [eda-feature-scan](automl/eda-feature-scan/) | Two-stage tabular EDA scan producing encoding, imputation, and scaling configs | EDA, feature distribution, feature scan |
| [feature-engineer](automl/feature-engineer/) | Leakage-safe baseline feature engineering: imputation, row stats, datetime parts, categorical encoding | feature engineering, missing values |
| [fast-dl-training](automl/fast-dl-training/) | Performance design for new PyTorch training code; measurement, bottleneck diagnosis, and equivalent speedups for slow training | training speedup, slow epochs, low GPU utilization, DataLoader, torch.compile |
| [review-experiment](automl/review-experiment/) | JSONL experiment logs isolated by dataset fingerprint, with structured submission and history retrieval | log experiment, experiment review, query history |

`eda-feature-scan`, `feature-engineer`, and `review-experiment` are script-based skills supporting both local and ADK sandbox execution; `fast-dl-training` is a methodology skill with no scripts.

### `code-cleanup/` — Code Cleanup & Refactoring

| Skill | Purpose | Typical triggers |
|---|---|---|
| [remove-deadcode](code-cleanup/remove-deadcode/) | Batch dead-code deletion after scanning and LSP reference verification, protecting dynamic entry points | delete dead code, unused functions/exports/files |
| [cleanup-sprint](code-cleanup/cleanup-sprint/) | Repo-wide hygiene sweep across code, dependencies, docs, and tests, with baseline protection | repo cleanup, tech-debt sprint, code hygiene |
| [code-simplification](code-cleanup/code-simplification/) | Local, behavior-preserving readability simplification and de-over-engineering | simplify this code, reduce nesting, remove AI clutter |
| [code-refactor-simplifier](code-cleanup/code-refactor-simplifier/) | Cross-module structural/framework refactoring: architectural decoupling, dual-track migration, wrapper redundancy | architecture refactor, framework migration, God class |

### `study/` — Study Materials & Daily Learning

| Skill | Purpose | Typical triggers |
|---|---|---|
| [process-study-materials](study/process-study-materials/) | Papers/articles/repos → Chinese translation, repo cloning, offline explainer pages, and relation maps; optional Lark push | organize study materials, translate papers, explainer pages |
| [zpd-daily-article](study/zpd-daily-article/) | Write a daily learning article in the zone of proximal development, adjust difficulty from prior records, cite verified sources, and ask three check questions | today's learning article, daily article that expands cognition, ZPD daily article |

`zpd-daily-article` is primarily a methodology skill (host-native search/fetch tools come first), with a stdlib-only fallback script `scripts/websearch.py` for environments without native web tools or for ADK sandboxes (web / `--site` domain-restricted search, Crossref/arXiv paper search, page extraction; optionally enhanced by `ddgs`).

### `research/` — Periodic Research

| Skill | Purpose | Typical triggers |
|---|---|---|
| [domain-research-weekly](research/domain-research-weekly/) | Multi-source retrieval by domain profile, dedup and incremental updates, illustrated weekly reports; optional Lark publishing | domain weekly report, weekly research, track latest progress |

### `prompt/` — Prompt Optimization

| Skill | Purpose | Typical triggers |
|---|---|---|
| [term-prompt-optimizer](prompt/term-prompt-optimizer/) | Diagnose a vague request, teach 3–5 high-leverage domain terms, and rewrite it into a copy-ready upgraded prompt | optimize this prompt, rewrite with domain terms, learn new words, close but not what I wanted |

`term-prompt-optimizer` is a methodology skill with no scripts.

More trigger styles: just say "organize my study materials", "write today's learning article", "clean up dead code", "generate this week's domain research", "upgrade this prompt with domain terms", etc.; each skill's `description` declares its exact trigger and negative boundaries. The `evals/` directories are for evaluation only, not runtime dependencies.

## 🛡 Quality Gates: Every Skill Has Evidence

| Layer | What it does |
|---|---|
| [Deterministic CI](.github/workflows/ci.yml) | On push/PR: structural lint, internal-link and script-syntax checks (Python 3.8/3.12); external links checked separately, full-repo recheck weekly |
| [AI-assisted static review](.github/workflows/eval.yml) | Manual + weekly; scores writing quality on a 5-dimension rubric; average ≥3.5 and each dimension ≥2.0; unchanged skills are incrementally skipped |
| [A/B testing](docs/evaluation.md) | Same case with/without the skill, comparing accuracy, tokens, and latency; results recorded in `evals/RESULTS.md`; static review never substitutes for A/B |
| Semantic audit | Trigger probes and overlap analysis provide leads only; merging, splitting, or retiring skills is decided by the owner with human review |

AI review configuration: `GLM_API_KEY` is required; `GLM_BASE_URL` and `GLM_MODEL` can be overridden via environment variables or GitHub Variables. See the [Evaluation Framework](docs/evaluation.md) for endpoints, billing pools, and incremental rules.

## 🏗 Skill Anatomy

Each `<category>/<skill-name>/` directory is one self-contained skill:

- `SKILL.md` holds trigger metadata, the main workflow, and decision points; detailed docs go in `references/`, templates in `assets/`, and troubleshooting notes in `references/gotchas.md` (linked from the body).
- Workflow skills carry no scripts; script-based skills document both local execution and ADK sandbox invocation, with data I/O on absolute paths under `/work`.
- `evals/cases.md` is required for merging; `evals/RESULTS.md` keeps static-review or A/B test history.
- `CHANGELOG.md` is optional and records only user-visible behavior, trigger, compatibility, and migration changes; when present it must stay in sync with `metadata.version`.
- Full directory, frontmatter, config-externalization, script-output, and side-effect rules live in the [Authoring Conventions](docs/CONVENTIONS.md) (Chinese).

## 📋 Project-level AGENTS.md Templates

`agents-md-templates/` holds standing-rule templates you can copy into other projects (these are not skills):

| Template | Contents | Best for |
|---|---|---|
| [BASE_AGENTS.md](agents-md-templates/BASE_AGENTS.md) | Project constitution: core engineering principles, anti-Frankenstein laws, directory hygiene, commit conventions, task routing | Root `AGENTS.md` of any coding project |
| [ANA_AGENTS.md](agents-md-templates/ANA_AGENTS.md) | Data & business analysis rules: ANA Struct five-chapter report skeleton, data gates, execution workflow | Data analysis / experiment attribution projects |
| [WRITE_AGENTS.md](agents-md-templates/WRITE_AGENTS.md) | High-quality writing rules (Chinese): four-stage writing pipeline, four-layer de-AI-slop review, CJK typography, pre-publish gate | Tech blog / long-form article / retrospective writing projects |

Usage: copy a template to your project root, rename it `AGENTS.md`, and adapt the task routing table and directory conventions to your project.

## 🔧 Development & Governance

Want to add or modify a skill? Read [AGENTS.md](AGENTS.md), the [Authoring Conventions](docs/CONVENTIONS.md), and the [Evaluation Framework](docs/evaluation.md) first (note: the authoring docs are written in Chinese):

1. Read the target `SKILL.md`, `evals/cases.md`, and neighboring skills first; bump the version when behavior or trigger boundaries change.
2. New skills must declare `name`, `description`, and `metadata.owner` (semantic `metadata.version` recommended); the description states what it does, when it triggers, and the necessary negative boundaries.
3. Add at least 3 real evaluation cases with a judgeable rubric; update this README index when adding, removing, or re-categorizing skills.
4. Run deterministic checks first, then the targeted AI-assisted static review for new skills or behavior changes. Checks that were not run must never be reported as passed.

### 🔨 Local Commands

```bash
# Required before every commit; add --strict to fail on warnings too
python scripts/validate_skills.py
python -m compileall -q automl/ study/ code-cleanup/ research/ prompt/ scripts/

# Add when external links changed
python scripts/validate_skills.py --check-links

# New skill / behavior change; requires GLM_API_KEY
python scripts/run_evals.py --only <skill>
```

## 🏆 Local Contest Archive

`competition/` is excluded via `.gitignore` and holds contest prompts, agent configs, experiment records, and reports; structural and link checks skip it, and it **must never be committed**.

## 🤝 Community

- Contribution flow and checklists: [CONTRIBUTING.md](CONTRIBUTING.md) (Chinese) — PRs welcome!
- Please follow the [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) in all discussions and collaboration.
- Report security issues privately per [SECURITY.md](SECURITY.md); do not disclose them publicly.

## ⭐ Star History

If this project helps you, a star is the best support!

[![Star History Chart](https://api.star-history.com/svg?repos=scchy/scc-SKILLS&type=Date)](https://star-history.com/#scchy/scc-SKILLS&Date)

## 📄 Credits & License

- Sources of community-adopted skills are noted in each `SKILL.md`; the code-cleanup research notes live in [references/code_cleanup_skills_research.md](references/code_cleanup_skills_research.md).
- Engineering practices reference [Google Agent Skills](https://cloud.google.com/blog/topics/developers-practitioners/behind-the-scenes-how-we-build-test-and-scale-google-agent-skills) and the [Agent Skills open specification](https://agentskills.io/specification).
- License: [MIT](LICENSE).
