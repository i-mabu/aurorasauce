# Contributing

[English](CONTRIBUTING.md) | [日本語](CONTRIBUTING.ja.md)

This project follows the unified development workflow shared across the
maintainer's repositories (the standard set by aegis-app/aegis-bot).

## Development workflow

1. **Open an issue first.** Every change starts with an issue (use the
   issue templates). State the purpose, the planned work, and the
   definition of done.
2. **Create a branch from `main`** named `<type>/<issue-number>-<slug>`,
   e.g. `feat/12-recipe-functions`, `fix/9-repeat-count`.
3. **Implement and test.** Run the project's verification locally
   (`python scripts/verify.py`, or `./build.sh` for the full one-command
   build); it must pass before opening the pull request.
4. **Open a pull request.** Fill in the PR template and link the issue
   with `Closes #<number>`.
5. **Merge with "Rebase and merge"** to keep the history of `main`
   linear, then delete the branch.

## Commit messages

Commit messages use **Conventional Commits with English subjects**:

```
feat: add recipe definitions and calls
fix: report fractional repeat counts as runtime errors
docs: document the phase 2c repeat statement
test: add golden output tests for the examples
chore: update CI actions
```

Types in use: `feat`, `fix`, `docs`, `test`, `chore`, `refactor`.

## Project rules

- Implementation and tests land in the same change. Language changes
  also update `ARCHITECTURE.md` (the language specification), the
  examples, and both READMEs (`README.md` / `README.ja.md`) in the same
  pull request.
- User-facing messages are Japanese, with meaningful emoji where the
  existing output already uses them. Runtime errors never show a
  traceback to the user.
- Never commit secrets, tokens, or real operational data.
- Tests must keep the coverage floor (90%) green.

## Dependencies

- Runtime dependencies are zero. Development and build dependencies
  are pinned exactly (direct and transitive) in
  `requirements.lock.txt`; the ranges in `pyproject.toml` stay the
  declaration of record.
- CI checks the lock against `pyproject.toml`
  (`python scripts/check_lock.py`), installs exactly the lock
  (`python -m pip install -r requirements.lock.txt`), and audits the
  installed environment with pip-audit via `scripts/verify.py`.
- Dependabot proposes weekly updates: minor/patch updates are grouped
  into one PR per ecosystem, major updates arrive as separate PRs and
  are reviewed one by one. A pip PR may need the lock regenerated
  (the consistency check fails until it matches).
- To update, change the range in `pyproject.toml` if needed, then
  regenerate the lock in a clean virtual environment:

  ```bash
  python -m venv .venv-lock
  .venv-lock/bin/pip install --upgrade pip "setuptools>=83,<100"
  .venv-lock/bin/pip install -e ".[dev]"
  .venv-lock/bin/pip freeze --exclude-editable
  ```

  Write the freeze output (plus the `pip==...` line for the pip used)
  into `requirements.lock.txt`, run `python scripts/check_lock.py`
  and `python scripts/verify.py`, and commit `pyproject.toml` and
  `requirements.lock.txt` together.
- To roll back a dependency update, revert the update commit (both
  `pyproject.toml` and `requirements.lock.txt`) and reinstall from
  the lock.

## Releases

Releases are cut from `main`: bump the version in `pyproject.toml`,
tag `vX.Y.Z`, and publish a GitHub Release with the built wheel and
sdist attached.
