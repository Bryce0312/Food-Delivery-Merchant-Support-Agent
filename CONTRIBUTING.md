# Contributing

## Setup

1. Use Python 3.10+.
2. Run tests before proposing changes:

```powershell
python -m unittest discover -s tests
```

## Scope

- Keep offline path reproducible.
- Do not commit runtime traces or secrets.
- Add tests for behavior changes (policy, tools, eval, CLI).

## Pull Request Checklist

- [ ] Tests pass locally.
- [ ] README/docs updated when behavior changes.
- [ ] No sensitive data in commits.
