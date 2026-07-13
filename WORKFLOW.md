# Team Workflow Guidelines

This document establishes the repository management, branching, and collaboration workflow for the **Manufacturing Intelligence Platform (MIP)** project. Adhering to these standards ensures code quality, clear history, and smooth collaboration.

---

## 1. Branching Strategy

Our branching model guarantees that the main codebase remains stable and releasable at all times.

*   **`main` Branch**: Contains production-ready code. Commits are never made directly to `main`. It is updated only via approved and merged Pull Requests.
*   **Feature Branches (`feature/[description]`)**: Used for developing new features or analytical scripts (e.g., `feature/data-ingestion`).
*   **Fix Branches (`fix/[description]`)**: Used for bug fixes and patches (e.g., `fix/validation-logic`).
*   **Documentation Branches (`docs/[description]`)**: Used purely for documentation updates or adding dictionaries (e.g., `docs/readme-updates`).

> [!IMPORTANT]
> Branch lifecycles should be short. Once a branch is merged into `main` via a Pull Request, it must be deleted immediately from both local and remote origins.

---

## 2. Commit Message Convention

We utilize the **Conventional Commits** specification. This makes the project history readable, searchable, and compatible with automated release and changelog tools.

### Format
Each commit message consists of a header containing a type, followed by a colon and a space, and a concise description:
```text
[type]: <description>
```

### Commit Types
*   **`feat`**: A new feature or dataset integration logic.
*   **`fix`**: A bug fix or correction to data columns/models.
*   **`docs`**: Documentation changes only (e.g., updates to README or markdown guides).
*   **`refactor`**: Code changes that neither fix a bug nor add a feature, but improve code structure.
*   **`chore`**: Maintenance tasks, library updates, or configuration file changes.

### Why This Convention is Useful
1.  **Readability**: Anyone traversing the Git log can immediately understand what a commit does without looking at code diffs.
2.  **Automated Changelogs**: Automated tooling can parse the commit messages to generate formatted release notebooks and progress lists.
3.  **Surgical Rollbacks**: By separating changes clearly, rollback operations become safe and simple.

---

## 3. Pull Request Process

All code integrations must flow through a Pull Request (PR) review cycle.

1.  **Branch Isolation**: Every functional patch, notebook, or feature must be developed in its own branch.
2.  **Required Code Review**: No PR can be merged without at least one peer review and approval.
3.  **Detailed Descriptions**: PR descriptions must detail what changes were made, why they are necessary, and how they were tested.
4.  **Issue Linkage**: Connect code changes to their corresponding task by including the issue closure tag in the description:
    ```text
    Closes #issue-number
    ```

---

## 4. GitHub Issue Strategy

Issues drive our sprint planning and serve as trackable items.

*   **Issue First**: No line of code is changed without an associated GitHub Issue.
*   **Required Fields**: Every issue must have:
    *   **Title**: Professional, action-oriented (e.g., `Implement data validation for intake`).
    *   **Description**: Explaining what the issue solves and what "done" means.
    *   **Label**: Categorizing the task (`feature`, `bug`, `documentation`, `data-pipeline`).
    *   **Assignee**: A single team member responsible for completion.
*   **Automatic Closure**: When a PR containing `Closes #123` is merged, GitHub closes the issue automatically, reinforcing lifecycle accountability.
