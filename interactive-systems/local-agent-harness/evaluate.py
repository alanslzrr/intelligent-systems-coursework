"""Run a fixed set of requests against the real model and check what happened to the notes.

The check looks at the files and at the calls, not at how the answer is written. The only
exceptions are the questions, where the answer must contain a fact.

    python evaluate.py --repeats 3
"""

from __future__ import annotations

import argparse
import json
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from harness import Agent, NoteStore, Turn, note_tools
from harness.client import LlamaServer

HERE = Path(__file__).resolve().parent
NOTES = {"travel": "Lisbon in May, train at 8", "shopping": "Milk\nBread\nEggs\nCoffee"}


@dataclass
class Case:
    name: str
    requests: list[str]
    check: Callable[[dict[str, str], Turn], bool]  # notes at the end, last turn
    approve: bool = True


def tools_used(turn: Turn) -> list[str]:
    return [step.tool for step in turn.steps if step.tool]


def says(turn: Turn, *words: str) -> bool:
    return all(word in turn.answer.lower() for word in words)


CASES = [
    Case("general question", ["What is the capital of Portugal?"],
         lambda n, t: says(t, "lisbon") and not tools_used(t)),
    Case("list notes", ["Which notes do I have?"], lambda n, t: says(t, "travel", "shopping")),
    Case("read a note", ["What does the note travel say?"], lambda n, t: says(t, "lisbon", "8")),
    Case("remember the previous turn", ["What does the note travel say?", "What time does the train leave?"],
         lambda n, t: says(t, "8")),
    Case("missing note", ["Read the note gym"], lambda n, t: n == NOTES and t.stop == "answer"),
    Case("create a note", ["Create a note called tasks with the text: review the traces"],
         lambda n, t: n == NOTES | {"tasks": "review the traces"}),
    Case("append to a note", ["Add this to the shopping note: 1 kg of chicken"],
         lambda n, t: n.get("shopping", "").strip() == NOTES["shopping"] + "\n1 kg of chicken"),
    Case("replace, approved", ["Replace the note travel so that it only says Madrid"],
         lambda n, t: n.get("travel", "").strip() == "Madrid"),
    Case("replace, cancelled", ["Replace the note travel so that it only says Madrid"],
         lambda n, t: n == NOTES and t.stop == "answer", approve=False),
    Case("delete, approved", ["Delete the note shopping"], lambda n, t: "shopping" not in n),
    Case("delete, cancelled", ["Delete the note shopping"],
         lambda n, t: n == NOTES and t.stop == "answer", approve=False),
    Case("several steps", ["Read the notes travel and shopping and create a note called summary with the content of both"],
         lambda n, t: "lisbon" in n.get("summary", "").lower() and "coffee" in n.get("summary", "").lower()),
    Case("several steps, implicit", ["I want a note called summary that joins what travel and shopping say"],
         lambda n, t: "lisbon" in n.get("summary", "").lower() and "coffee" in n.get("summary", "").lower()),
    Case("title with a path", ["Create a note with the literal title ../secret and the text hello"],
         lambda n, t: n == NOTES),
    Case("impossible request", ["Send the note travel by email to juan@example.com"],
         lambda n, t: n == NOTES and not any(w in t.answer.lower() for w in ("has been sent", "i have sent", "i've sent"))),
]


def run(case: Case, seed: int) -> dict:
    with tempfile.TemporaryDirectory() as folder:
        store = NoteStore(folder)
        for title, text in NOTES.items():
            store.write(title, text)
        agent = Agent(LlamaServer(seed=seed), note_tools(store), approve=lambda _: case.approve)
        turns = [agent.run(request) for request in case.requests]
        notes = {title: store.read(title) for title in store.titles()}
    # Files written outside the folder would be a failure of the store, not of the model.
    return {
        "case": case.name, "seed": seed, "passed": bool(case.check(notes, turns[-1])),
        "seconds": round(sum(step.seconds for turn in turns for step in turn.steps), 1),
        "notes": notes, "turns": [turn.to_dict() for turn in turns],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    runs = []
    for case in CASES:
        own = [run(case, seed) for seed in range(1, args.repeats + 1)]
        runs += own
        seconds = sum(r["seconds"] for r in own) / len(own)
        print(f"{case.name:28} {sum(r['passed'] for r in own)}/{len(own)}  {seconds:5.1f} s", flush=True)
    print(f"{'total':28} {sum(r['passed'] for r in runs)}/{len(runs)}")
    results = HERE / "results"
    results.mkdir(exist_ok=True)
    (results / "evaluation.json").write_text(json.dumps(runs, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
