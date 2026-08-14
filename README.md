# Lint Your Code Like a Pro

A small Python project set up to demonstrate a full linting workflow: intentionally
messy code, the cleaned-up result, and a GitHub Actions [Super-Linter](https://github.com/super-linter/super-linter)
pipeline that checks every push and pull request.

## Project layout

| Path | Purpose |
|---|---|
| `app.py` | Demo script checked by CI on every push/PR |
| `.flake8`, `.isort.cfg` | Linter configuration |
| `requirements.txt` | Local linting tools: `pylint`, `flake8`, `black`, `isort` |
| `.github/workflows/super-linter.yml` | CI workflow that runs Super-Linter on every push/PR |

## How the lint check runs

```mermaid
flowchart TD
    A["push / pull_request"] -->|triggers| B["actions/checkout\nfetch-depth: 0"]
    B --> C

    subgraph C["Docker: super-linter/super-linter:v8.1.0"]
        direction TB
        D["detect file types"]
        D --> E["PYTHON\npylint · flake8 · black · isort"]
        D --> F["MARKDOWN\nmarkdownlint"]
        D --> G["YAML\nyamllint"]
    end

    E --> H["aggregate report\npass / fail per rule"]
    F --> H
    G --> H
    H --> I["GitHub check run"]
    I -->|all rules pass| J(["✓ merge unblocked"])
    I -->|a rule failed| K(["✗ merge blocked"])
    K -.->|fix locally, push again| A
```

**What happens, in order:**

1. **Trigger** — `on: push` and `on: pull_request` fire on every branch, no filters.
2. **Checkout** — `actions/checkout@v4.1.5` clones the repo with full history (`fetch-depth: 0`).
3. **Container start** — the runner pulls the `super-linter/super-linter:v8.1.0` image, which bundles every linter binary needed.
4. **File detection** — Super-Linter matches each file to a linter by extension (`.py` → Python linters, `.md` → markdownlint, `.yml` → yamllint).
5. **Parallel linting** — every enabled linter runs independently; a `.py` file is checked by all four Python linters at once.
6. **Aggregation** — results from every linter are collected into one report.
7. **Status check** — GitHub turns that report into a single check: green check or red X.
8. **Feedback loop** — a failed check isn't a dead end: fix the code locally, push again, and the pipeline re-runs from the top.

## What the workflow enables

| Env var | Value | Effect |
|---|---|---|
| `DEFAULT_BRANCH` | `main` | Branch Super-Linter diffs against for changed-file detection |
| `VALIDATE_ALL_CODEBASE` | `true` | Lints every file in the repo, not just what changed |
| `VALIDATE_PYTHON_PYLINT` | `true` | Style, naming, unused imports, structural warnings |
| `VALIDATE_PYTHON_FLAKE8` | `true` | PEP 8 style and simple logical errors |
| `VALIDATE_PYTHON_BLACK` | `true` | Fails if formatting differs from black's output |
| `VALIDATE_PYTHON_ISORT` | `true` | Fails if import order/grouping is off |
| `VALIDATE_MARKDOWN` | `true` | Lints `.md` files |
| `VALIDATE_YAML` | `true` | Lints the workflow file itself and any other YAML |

## Running the linters locally

The four Python linters that run inside the container are the same ones listed in
`requirements.txt`. Running them locally before pushing checks the exact same rules
the CI checks — just without the container startup time.

```bash
source .venv/bin/activate
flake8 app.py
black --check app.py
isort --check app.py
pylint app.py
```

Auto-fix formatting and import order instead of just checking:

```bash
black app.py
isort app.py
```

If any of these fail locally, they'll fail in CI too — same tools, same config files
(`.flake8`, `.isort.cfg`).
