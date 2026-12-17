---
reviewed: 2026-12-16
---
# Threat model

This covers the `fleet_logging` library. It formats log lines as JSON and loads config from a yaml file and the environment. This repo is public.

## Assets
- Secrets that a service holds, such as tokens and API keys. They can reach a log line by mistake.
- The log stream: a log pipeline and its readers trust the shape of each line.

## Entry points / trust boundaries
- E1 The fields a caller passes to `log_event` or in `extra`. They can hold a secret.
- E2 The config yaml file, a `.env` file and environment variables that `load_config` reads.
- E3 Message text and field values, which can contain newlines or quotes.

## Threats
- T1 (E1, information disclosure) A secret in a log field reaches stdout and the log store.
- T2 (E1, information disclosure) A URL value carries a key in its query string.
- T3 (E2, tampering) A crafted yaml file runs code when it is loaded.
- T4 (E2, information disclosure) A secret stored in the checked-in yaml file instead of the environment.
- T5 (E3, tampering) A value with a line break forges a second log line.

## Mitigations
- T1 accepted risk: `src/fleet_logging/redact.py` replaces the value of each key in `REDACT_KEYS`. A secret under any other key name still reaches the log. The log pipeline must redact too.
- T2 mitigated: `src/fleet_logging/redact.py` removes the query string from any URL-shaped string value. It is best effort and only reads values that parse as a URL.
- T3 mitigated: `src/fleet_logging/config.py` loads yaml with `safe_load`, which builds only plain data.
- T4 accepted risk: the README tells callers to keep secrets in `.env` or the environment. The library cannot stop a caller from writing one into yaml.
- T5 mitigated: `src/fleet_logging/formatter.py` writes each line with `json.dumps`, which escapes newlines, so one event is one line.
