---
name: skill-creator
description: "Use this skill whenever the user wants to create a new skill or modify an existing one."
triggers: [create skill, skill creator, new skill, skill spec, skill metadata, skill development]
---

# Creating and Optimizing Skills

## Overview

A skill is a folder containing a `SKILL.md` file (which specifies when to use the skill and how it should behave) and any required scripts or dependencies.

Skills use Markdown and a specific YAML frontmatter format for their metadata.

---

## Initializing a New Skill

1.  **Pick a name**: Use kebab-case (e.g., `technical-writing`).
2.  **Generate boilerplate**:
    ```bash
    python scripts/init_skill.py [SKILL_NAME]
    ```
    This creates the folder and a template `SKILL.md`.
3.  **Fill out `SKILL.md`**: Define the name, description, and guidelines. (See `template/SKILL.md` for the format).

---

## Writing Effective Guidelines

Guidance in `SKILL.md` should be:
- **Instructional**: Use the imperative mood ("Do X", "Never do Y").
- **Specific**: Provide concrete examples of correct/incorrect patterns.
- **Hierarchical**: Use Markdown headers to organize by task or concept.
- **Concise**: Focus on the unique logic needed for this domain. Avoid repeating general AI best practices.

---

## Optimizing Triggers

The `description` in the YAML frontmatter is the primary trigger for the skill. To ensure it fires at the right time:

1.  **Start with "Use this skill whenever..."** or **"Use when the user wants to..."**.
2.  **List specific keywords and phrases** that should trigger it (e.g., "Triggers include: mention of X, requests for Y").
3.  **Specify "Do NOT use for..."** cases to handle overlaps with other skills.
4.  **Run the optimizer**:
    ```bash
    python repos/packages/agent-os/scripts/smart_skill_matching.py --optimize skills/[SKILL_NAME]/SKILL.md
    ```
    (Note: modified to use Antigravity's optimizer)

---

## Validation and Testing

### Quick Validation
Check frontmatter and basic structure:
```bash
python repos/packages/agent-os/scripts/skill_drift_validator.py skills/[SKILL_NAME]/SKILL.md
```

### Evaluation
The gold standard for skill quality is behavioral evaluation.

1.  **Create an eval**: Add cases to `skills/[SKILL_NAME]/eval_cases.yaml`.
2.  **Run the eval**:
    ```bash
    python scripts/run_eval.py skills/[SKILL_NAME]
    ```
3.  **Analyze results**: If cases fail, refine the guidelines in `SKILL.md` and re-run.
