<!-- last-reviewed: 2026-12-16 -->
# Agent guide: fleet-logging

fleet-logging is a Python library: one JSON log format and one config loader for home-lab services. Code lives in `src/fleet_logging/`, tests in `tests/`. This repo is public: put no hostname, IP address, vault path or key in it. Other repos pin it by git SHA, so keep every public function, file path and package version as it is.

## Commands

- The gates: `bash scripts/gates.sh run core shell gha writing layout repo-governance logging agent-safety supply-chain`. CI runs the same list. Add `py` once the gate bundle ships its noqa check (1.3.4 omits it); the `ci` job runs ruff and pytest until then. The first run downloads the bundle pinned in `.gates-pin`.
- Install the project: `uv sync` (dev group included). Run anything with `uv run <command>`. Never `pip install` into the environment.
- Add a dependency: `uv add <pkg>` or `uv add --dev <pkg>`. Ask before you add a production dependency. Commit `uv.lock`.
- Hook: `git config core.hooksPath .githooks`. It runs the gates. Never commit with `--no-verify`.

## Rules

- Reuse before you write. Extend an existing function instead of adding a near copy.
- No boolean flag arguments. Two behaviors are two functions.
- A function does one thing. Use guard clauses. Keep it under 50 lines, under 10 branches, at most 4 parameters.
- Names say what a thing is or does. No `data`, `info`, `tmp`, `handle`, `process` as a whole name.
- Fail loudly: raise an error with context. Never swallow one. Catch the narrowest exception.
- New code is fully typed (mypy strict). Public functions have a docstring line.
- Library code logs with `logging.getLogger(__name__)`. `log_event` writes the JSON line itself, by design. No `print` anywhere.
- A secret key name that is not in `REDACT_KEYS` reaches the log. Add the name there, with a test.
- Every behavior change ships with a test that fails without it. Keep a property test for each invariant of `redact_fields` and `log_event`.
- Fix what a tool reports. Never edit a limit or a config to make a gate pass. A one-line exception is `# noqa: CODE -- reason`.
- Docs and comments are short, plain, American English. Put the point first. A comment says why.
