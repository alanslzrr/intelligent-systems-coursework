"""Reads the answer of the model: a tool call or text for the user."""

from __future__ import annotations

import re

THINKING = re.compile(r"<think>.*?</think>", re.DOTALL)
CALL = re.compile(r"<tool_call>(.*?)</tool_call>", re.DOTALL)
FUNCTION = re.compile(r"<function=([^>\n]*)>(.*?)</function>", re.DOTALL)
# The template adds one line break on each side of a value. The others belong to the value.
PARAMETER = re.compile(r"<parameter=([^>\n]+)>\r?\n?(.*?)\r?\n?</parameter>", re.DOTALL)


class MalformedCall(ValueError):
    """The text starts a tool call but does not follow the format."""


def visible_text(output: str) -> str:
    return THINKING.sub("", output).strip()


def parse_call(output: str) -> tuple[str, dict[str, str]] | None:
    """Name and arguments of the call, or None when the text is an answer."""
    text = visible_text(output)
    if "<tool_call>" not in text and "<function=" not in text:
        return None
    call = CALL.search(text)
    if call is None:
        raise MalformedCall("the call must be inside <tool_call> and </tool_call>")
    function = FUNCTION.search(call[1])
    if function is None or not function[1].strip():
        raise MalformedCall("the call needs one <function=name> block closed with </function>")
    parameters = PARAMETER.findall(function[2])
    if function[2].count("<parameter=") != len(parameters):
        raise MalformedCall("every <parameter=name> must be closed with </parameter>")
    return function[1].strip(), {name.strip(): value for name, value in parameters}
