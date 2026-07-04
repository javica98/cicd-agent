# GitHub Pull Request Checklist

## PR Description Requirements

A good PR description must include:

```markdown
## What
[What changes does this PR introduce?]

## Why
[Why are these changes needed? Link to issue/ticket]

## How
[How were the changes implemented? Any design decisions?]

## Testing
[How was this tested? Manual steps or automated?]

## Screenshots (if UI changes)
[Before / After screenshots]
```

## PR Size Guidelines

| Lines Changed | Assessment | Action |
|---------------|------------|--------|
| < 200 lines   | Ideal      | Review normally |
| 200-500 lines | Large      | Consider splitting |
| > 500 lines   | Too big    | Request split before review |

Exception: Auto-generated files, migrations, lock files.

## Branch Naming Conventions

```
feature/JIRA-123-short-description
bugfix/JIRA-456-fix-login-error
hotfix/JIRA-789-critical-security-patch
chore/update-dependencies
refactor/extract-user-service
```

## Commit Message Format (Conventional Commits)

```
<type>(<scope>): <short summary>

Types:
  feat     - New feature
  fix      - Bug fix
  docs     - Documentation only
  style    - Formatting, no logic change
  refactor - Code restructure, no behavior change
  test     - Adding or updating tests
  chore    - Build process, dependency updates
  perf     - Performance improvement
  ci       - CI/CD changes

Examples:
  feat(auth): add OAuth2 login support
  fix(users): handle null email in registration
  docs(readme): update installation instructions
  test(api): add integration tests for /users endpoint
```

## GitHub Review Labels

| Label | Meaning |
|-------|---------|
| needs-work | Changes required before merge |
| approved | Ready to merge |
| wip | Work in progress, not ready |
| blocked | Waiting on external dependency |
| needs-tests | Missing test coverage |
| security-review | Needs security team review |
| breaking-change | Introduces breaking API changes |

## Review Response Templates

### Requesting Changes
```
I've reviewed this PR and found a few things that need to be addressed:

Critical:
- [ ] [Issue description and fix suggestion]

Should fix:
- [ ] [Issue description]

Nice to have:
- [ ] [Optional suggestion]
```

### Approving
```
LGTM!

Great work on [specific positive note].
Minor note (non-blocking): [optional suggestion]
```

## Files to Always Review

Regardless of PR scope, always check:

- [ ] requirements.txt / package.json — new dependencies are justified
- [ ] .env.example — updated if new env vars added
- [ ] README.md — updated if behavior changed
- [ ] Migration files — reviewed carefully for data integrity
- [ ] CI/CD config (.github/workflows/) — no security issues

## Common GitHub Gotchas

- Force pushes to main -> should be blocked by branch protection
- Direct commits to main -> should require PR
- Secrets in commits -> check with: git log -p | grep -i 'api_key\|secret\|password'
- Large binary files -> use Git LFS
- Merge conflicts -> author must resolve, not reviewer
