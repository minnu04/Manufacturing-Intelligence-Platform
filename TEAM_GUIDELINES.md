# Team Guidelines

This document outlines the core rules and workflows that all members of the development team must follow when contributing to the **Manufacturing Intelligence Platform (MIP)** repository.

---

## Core Rules

*   **Never commit directly to `main`**: All commits must go through branch-based integration. The `main` branch is reserved strictly for stable, production-ready releases.
*   **Use Feature Branches**: Every new feature, correction, or document expansion must be developed within its own branch (e.g., `feature/...`, `fix/...`, or `docs/...`).
*   **Track Work with GitHub Issues**: Every task, bug fix, or documentation piece must start with a corresponding GitHub Issue to establish a clear audit log and assignee responsibility.
*   **Open Pull Requests before Merging**: All integrations into `main` require a Pull Request (PR) describing the changes and requesting peer review.
*   **Follow Conventional Commits**: Every commit message must adhere to the `[type]: description` structure (e.g., `feat: ...`, `fix: ...`, `docs: ...`) to enable clean version history.
*   **Delete Branches after Merging**: Once a Pull Request is approved and merged into `main`, immediately delete the feature branch to keep the remote and local repositories clean.
