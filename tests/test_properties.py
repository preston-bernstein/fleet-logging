"""Property tests: redaction and the canonical log line hold for any input."""

from __future__ import annotations

import io
import json

from hypothesis import given
from hypothesis import strategies as st

from fleet_logging.formatter import log_event
from fleet_logging.redact import REDACT_KEYS, redact_fields

_PLAIN_KEYS = st.text(alphabet="abcdefghijklmnopqrstuvwxyz_", min_size=1, max_size=12).filter(
    lambda key: key not in REDACT_KEYS
)
_PLAIN_VALUES = st.one_of(
    st.integers(),
    st.booleans(),
    st.none(),
    st.text(alphabet="abcdefghijklmnopqrstuvwxyz 0123456789", max_size=20),
)
_HOSTS = st.from_regex(r"[a-z]{1,10}\.[a-z]{2,4}", fullmatch=True)


def _any_case(key: str, flips: list[bool]) -> str:
    return "".join(c.upper() if flip else c for c, flip in zip(key, flips, strict=False))


@given(
    key=st.sampled_from(sorted(REDACT_KEYS)),
    flips=st.lists(st.booleans(), min_size=16, max_size=16),
    value=_PLAIN_VALUES,
)
def test_a_deny_listed_key_is_redacted_in_any_letter_case(
    key: str, flips: list[bool], value: object
) -> None:
    spelled = _any_case(key, flips)
    assert redact_fields({spelled: value}) == {spelled: "[REDACTED]"}


@given(fields=st.dictionaries(_PLAIN_KEYS, _PLAIN_VALUES, max_size=6))
def test_other_fields_pass_through_unchanged(fields: dict[str, object]) -> None:
    assert redact_fields(fields) == fields


@given(
    host=_HOSTS,
    path=st.from_regex(r"(/[a-z0-9]{1,8}){0,3}", fullmatch=True),
    query=st.text(alphabet="abcdef=&0123456789", min_size=1, max_size=20),
)
def test_a_url_loses_its_query_string_and_keeps_the_rest(host: str, path: str, query: str) -> None:
    result = redact_fields({"url": f"https://{host}{path}?{query}"})["url"]
    assert result == f"https://{host}{path}"


@given(
    fields=st.dictionaries(_PLAIN_KEYS, _PLAIN_VALUES, max_size=5),
    event=st.from_regex(r"[a-z]{1,8}(\.[a-z]{1,8}){0,2}", fullmatch=True),
)
def test_log_event_writes_one_json_line_with_the_canonical_fields(
    fields: dict[str, object], event: str
) -> None:
    reserved = {"schema_version", "ts", "level", "service", "event", "msg", "stream"}
    extra = {k: v for k, v in fields.items() if k not in reserved}
    buffer = io.StringIO()
    log_event("info", event, service="svc", stream=buffer, **{"cookie": "x"}, **extra)
    text = buffer.getvalue()
    assert text.endswith("\n")
    assert text.count("\n") == 1
    line = json.loads(text)
    assert (line["schema_version"], line["service"], line["event"]) == (1, "svc", event)
    assert line["msg"] == event
    assert line["cookie"] == "[REDACTED]"
    assert {k: line[k] for k in extra} == extra
