# Analytics Workspace Setup

This directory contains the standard structure for analytics projects.

## GitHub Workflow

Our team works together using a structured collaborative workflow to maintain code quality and clean history:

*   **GitHub Issues**: Every task, bug fix, or feature is tracked using a dedicated GitHub Issue.
*   **Feature Branches**: We develop all modifications on isolated feature, fix, or docs branches (e.g., `feature/data-ingestion`, `fix/validation-logic`) rather than committing directly to `main`.
*   **Conventional Commit Messages**: All commit messages must follow the Conventional Commits format (`[type]: description`) to enable automated changelogs and readable history.
*   **Pull Requests**: Code changes are submitted via a Pull Request (PR) to merge into `main` after receiving code reviews, linking the PR to the relevant issue using `Closes #issue-number`.