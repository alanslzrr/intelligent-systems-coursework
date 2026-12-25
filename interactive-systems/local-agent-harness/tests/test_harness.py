import pytest

from harness import Agent, NoteStore, note_tools
from harness.agent import CANCELLED, MAX_STEPS
from harness.client import Completion
from harness.parser import MalformedCall, parse_call
from harness.prompt import render, render_call
from harness.tools import ToolError


class Script:
    """Stands in for the model: gives the prepared outputs in order and keeps the prompts."""

    def __init__(self, *outputs):
        self.outputs, self.prompts = list(outputs), []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        output = self.outputs.pop(0)
        if isinstance(output, Exception):
            raise output
        return Completion(output, 1, 0.0)


@pytest.fixture
def store(tmp_path):
    store = NoteStore(tmp_path / "notes")
    store.write("travel", "Lisbon")
    return store


def agent(store, model, approve=lambda _: True):
    return Agent(model, note_tools(store), approve)


def test_answer_without_tools(store):
    turn = agent(store, Script("Lisbon.")).run("Capital of Portugal?")
    assert (turn.answer, turn.stop, len(turn.steps)) == ("Lisbon.", "answer", 1)


def test_result_goes_back_to_the_model(store):
    model = Script(render_call("read_note", {"title": "travel"}), "It says Lisbon.")
    agent(store, model).run("Read travel")
    assert "<tool_response>\nLisbon\n</tool_response>" in model.prompts[1]


@pytest.mark.parametrize("call", [("delete_note", {"title": "travel"}), ("write_note", {"title": "travel", "text": "x"})])
def test_destructive_calls_need_approval(store, call):
    questions = []
    turn = agent(store, Script(render_call(*call), "Cancelled."), lambda q: questions.append(q)).run("Do it")
    assert len(questions) == 1
    assert turn.steps[0].result == CANCELLED
    assert store.read("travel") == "Lisbon"


def test_new_note_and_append_need_no_approval(store):
    def approve(_):
        raise AssertionError("not needed")

    model = Script(
        render_call("write_note", {"title": "tasks", "text": "one"}),
        render_call("append_to_note", {"title": "tasks", "text": "two"}), "Done.",
    )
    agent(store, model, approve).run("Create tasks")
    assert store.read("tasks") == "one\ntwo\n"


def test_repeated_call_stops_the_turn(store):
    call = render_call("read_note", {"title": "travel"})
    assert agent(store, Script(call, call)).run("Read").stop == "repeated_call"


def test_reading_again_after_a_change_is_allowed(store):
    read = render_call("read_note", {"title": "travel"})
    model = Script(read, render_call("append_to_note", {"title": "travel", "text": "Porto"}), read, "Done.")
    assert agent(store, model).run("Add Porto").stop == "answer"


def test_step_limit(store):
    model = Script(*(render_call("read_note", {"title": f"n{i}"}) for i in range(MAX_STEPS)))
    assert agent(store, model).run("Read").stop == "max_steps"


@pytest.mark.parametrize("output, message", [
    (render_call("send_email", {}), "no tool called"),
    (render_call("read_note", {}), "missing argument"),
    (render_call("read_note", {"title": "travel", "page": "1"}), "unknown argument"),
    (render_call("read_note", {"title": "gym"}), "no note called"),
    ("<tool_call><function=read_note>", "inside <tool_call>"),
])
def test_errors_are_explained_to_the_model(store, output, message):
    model = Script(output, "Sorry.")
    turn = agent(store, model).run("Do it")
    assert message in turn.steps[0].error
    assert f"Error: {turn.steps[0].error}" in model.prompts[1]


def test_failed_connection_leaves_the_conversation_as_it_was(store):
    subject = agent(store, Script(render_call("list_notes", {}), RuntimeError("down")))
    with pytest.raises(RuntimeError):
        subject.run("List")
    assert subject.messages == []


@pytest.mark.parametrize("title", ["../secret", "a/b", "c:\\x", ".hidden", "  "])
def test_titles_cannot_leave_the_folder(store, title):
    with pytest.raises(ToolError):
        store.write(title, "x")


def test_multiline_values_survive_the_round_trip():
    arguments = {"title": "poem", "text": "\nfirst\n\nlast\n"}
    assert parse_call(render_call("write_note", arguments)) == ("write_note", arguments)


@pytest.mark.parametrize("text", [
    "<function=read_note></function>",
    "<tool_call>read_note</tool_call>",
    "<tool_call><function=read_note><parameter=title>travel</function></tool_call>",
])
def test_malformed_calls(text):
    with pytest.raises(MalformedCall):
        parse_call(text)


def test_only_turns_after_the_last_question_keep_the_reasoning_block(store):
    messages = [
        {"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello"},
        {"role": "user", "content": "Read"}, {"role": "assistant", "call": ("read_note", {"title": "travel"})},
        {"role": "tool", "content": "Lisbon"},
    ]
    prompt = render("System", messages, note_tools(store))
    assert "<|im_start|>assistant\nHello<|im_end|>" in prompt
    assert "<|im_start|>assistant\n<think>\n\n</think>\n\n<tool_call>" in prompt
    assert prompt.endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n")
