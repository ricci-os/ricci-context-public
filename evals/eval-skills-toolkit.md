# Eval skills for coding agents (toolkit entry)

> **Editorial scaffolding:** everything below the verbatim section is a usage note written for an agent or
> collaborator on any machine where Matt works. It is not Matt-authored doctrine. The skills themselves are
> third-party work, linked and attributed, not reproduced here.

## Verbatim (Matt Ricci)

> *"I know evals are the future, it should be in my toolkit."*

**Provenance:** Matt Ricci, Grok Bot chat, 2026-12-31.

---

## What it is

[ai-evals-course/evals-skills](https://github.com/ai-evals-course/evals-skills) is a set of agent skills from
Hamel Husain and Shreya Shankar's [AI Evals course](https://maven.com/parlance-labs/evals). They guide a coding agent
(Claude Code, Codex and others) through building *product-specific* evals, not foundation-model benchmarks, and guard
against common eval mistakes. Background: [hamel.dev on product-specific evals](https://hamel.dev/notes/llm/evals/).

## The three skills in Matt's toolkit

| Skill | Use it when |
|---|---|
| `error-discovery` | You have a file of real outputs or traces (JSONL, CSV, JSON) and haven't analyzed them yet. It builds a small local review app, picks a diverse sample, and sorts your free-text notes into failure modes. Do this **before** writing any eval. |
| `write-judge-prompt` | A failure mode is subjective (tone, helpfulness, faithfulness) and needs an LLM-as-judge evaluator. |
| `validate-evaluator` | You have a judge and need to know whether to trust it: calibrate it against human labels (train/dev/test splits, TPR/TNR, bias correction). |

Not installed by default: `evals-start` (router), `eval-audit`, `generate-synthetic-data`, `write-code-eval`,
`evaluate-rag`, `build-review-interface`. Add them when a real project needs them.

## Install (any machine)

```bash
# all three, user-level, for Claude Code
npx skills add https://github.com/ai-evals-course/evals-skills -g -a claude-code \
  -s error-discovery -s write-judge-prompt -s validate-evaluator -y

# keep current
npx skills check
npx skills update -g
```

Skills land in `~/.claude/skills/`. Review a skill before first use; skills run with the agent's full permissions.

## How to start

Point the agent at a dataset of outputs:

```
Can you help me do error analysis on traces.jsonl?
```

Then: name the failure modes → write a code check for objective ones or a judge prompt for subjective ones →
validate the judge against your own labels → only then track scores over time.

## How it fits the rest of this repo

- The [model-drop ledger](model-drop-ledger.md) says *what* gets re-tested on every new model. These skills are *how*
  to build trustworthy checks for the items in it, especially when comparing models for a specific use case.
- Applies equally to personal and work AI products; the skills hold no data, so nothing private travels with them.
