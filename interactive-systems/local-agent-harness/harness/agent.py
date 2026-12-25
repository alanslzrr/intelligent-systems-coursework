"""The loop: ask the model, run the tool it chooses, give it the result, and stop in time."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass, field

from .client import Completion
from .parser import MalformedCall, parse_call, visible_text
from .prompt import render
from .tools import Tool, ToolError

MAX_STEPS = 6

SYSTEM = (
    "You are an assistant that helps the user and manages their notes with the available tools. "
    "Answer clearly and briefly. Use the tools only when the user asks to see, create, change or delete notes. "
    "For general questions, answer directly without tools. Never invent the content of a note: read it. "
    "If a note does not exist or the user cancels an action, say so and do not try again."
)

CANCELLED = "The user cancelled this action. It was not executed. Do not request it again."


@dataclass
class Step:
    output: str
    tokens: int
    seconds: float
    tool: str | None = None
    arguments: dict | None = None
    approved: bool | None = None  # None when the call needed no approval
    result: str | None = None
    error: str | None = None


@dataclass
class Turn:
    request: str
    answer: str = ""
    stop: str = "answer"  # answer, repeated_call or max_steps
    steps: list[Step] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


class Agent:
    def __init__(
        self, model: Callable[[str], Completion], tools: list[Tool],
        approve: Callable[[str], bool], notify: Callable[[str], None] = lambda _: None,
    ):
        self.model, self.approve, self.notify = model, approve, notify
        self.tools = {tool.name: tool for tool in tools}
        self.messages: list[dict] = []

    def run(self, request: str) -> Turn:
        """Resolve one request. The conversation is only updated if the turn ends without a crash."""
        turn = Turn(request)
        messages = [*self.messages, {"role": "user", "content": request}]
        seen: set[str] = set()  # calls made since the notes last changed

        while len(turn.steps) < MAX_STEPS:
            self.notify("thinking")
            completion = self.model(render(SYSTEM, messages, list(self.tools.values())))
            step = Step(completion.text, completion.tokens, round(completion.seconds, 2))
            turn.steps.append(step)

            try:
                call = parse_call(completion.text)
            except MalformedCall as problem:
                call, step.error = None, str(problem)
            if call is None and step.error is None:
                turn.answer = visible_text(completion.text)
                break

            signature = repr(call) if call else completion.text.strip()
            if signature in seen:
                turn.stop = "repeated_call"
                turn.answer = "I stopped because the model repeated the same call without progress."
                break
            seen.add(signature)

            if call is None:
                messages.append({"role": "assistant", "content": completion.text.strip()})
            else:
                step.tool, step.arguments = call
                messages.append({"role": "assistant", "call": call})
                if self._execute(step):
                    seen = {signature}  # the notes changed, so reading them again is legitimate
            messages.append({"role": "tool", "content": step.result or f"Error: {step.error}"})
        else:
            turn.stop = "max_steps"
            turn.answer = f"I stopped after {MAX_STEPS} steps without a final answer."

        self.messages = [*messages, {"role": "assistant", "content": turn.answer}]
        return turn

    def _execute(self, step: Step) -> bool:
        """Check, ask for approval and run. Returns whether the notes changed."""
        try:
            tool = self.tools.get(step.tool)
            if tool is None:
                raise ToolError(f"there is no tool called '{step.tool}'. Available: {', '.join(self.tools)}")
            tool.check(step.arguments)
            question = tool.needs_approval(**step.arguments)
            if question:
                step.approved = self.approve(question)
                if not step.approved:
                    self.notify(f"cancelled {tool.name}")
                    step.result = CANCELLED
                    return False
            self.notify(f"running {tool.name}")
            step.result = tool.run(**step.arguments)
            return tool.changes_state
        except ToolError as problem:
            step.error = str(problem)
            self.notify(f"error: {problem}")
            return False
