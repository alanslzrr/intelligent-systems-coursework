"""Turns the conversation into the text that Qwen3.5 was trained on.

Follows the chat template published with Qwen/Qwen3.5-2B for text conversations with tools.
The reasoning block is always left empty, because on a CPU each hidden token adds waiting time.
"""

from __future__ import annotations

import json

from .tools import Tool

NO_THINKING = "<think>\n\n</think>\n\n"

TOOL_FORMAT = """

If you choose to call a function ONLY reply in the following format with NO suffix:

<tool_call>
<function=example_function_name>
<parameter=example_parameter_1>
value_1
</parameter>
<parameter=example_parameter_2>
This is the value for the second parameter
that can span
multiple lines
</parameter>
</function>
</tool_call>

<IMPORTANT>
Reminder:
- Function calls MUST follow the specified format: an inner <function=...></function> block must be nested within <tool_call></tool_call> XML tags
- Required parameters MUST be specified
- You may provide optional reasoning for your function call in natural language BEFORE the function call, but NOT after
- If there is no function call available, answer the question like normal with your current knowledge and do not tell the user about function calls
</IMPORTANT>"""


def render_call(name: str, arguments: dict) -> str:
    parameters = "".join(
        f"<parameter={key}>\n{value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}\n</parameter>\n"
        for key, value in arguments.items()
    )
    return f"<tool_call>\n<function={name}>\n{parameters}</function>\n</tool_call>"


def block(role: str, content: str) -> str:
    return f"<|im_start|>{role}\n{content}<|im_end|>\n"


def render(system: str, messages: list[dict], tools: list[Tool]) -> str:
    """Messages have a role (user, assistant or tool) and either `content` or `call`."""
    definitions = "\n".join(json.dumps(tool.schema, ensure_ascii=False) for tool in tools)
    header = f"# Tools\n\nYou have access to the following functions:\n\n<tools>\n{definitions}\n</tools>{TOOL_FORMAT}"
    text = block("system", f"{header}\n\n{system}")

    last_question = max(i for i, message in enumerate(messages) if message["role"] == "user")
    for i, message in enumerate(messages):
        if message["role"] == "user":
            text += block("user", message["content"])
        elif message["role"] == "tool":
            # The template has no tool role: results travel inside a user turn.
            text += block("user", f"<tool_response>\n{message['content']}\n</tool_response>")
        else:
            content = render_call(*message["call"]) if "call" in message else message["content"]
            # Only the turns after the last question keep the reasoning block.
            text += block("assistant", (NO_THINKING if i > last_question else "") + content)
    return text + "<|im_start|>assistant\n" + NO_THINKING
