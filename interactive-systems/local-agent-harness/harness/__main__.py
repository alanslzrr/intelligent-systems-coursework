"""Terminal chat: python -m harness [folder]"""

import json
import sys
from datetime import datetime
from pathlib import Path

from . import Agent, NoteStore, note_tools
from .client import LlamaServer, ModelUnavailable


def main() -> None:
    folder = sys.argv[1] if len(sys.argv) > 1 else "notes"
    agent = Agent(
        LlamaServer(), note_tools(NoteStore(folder)),
        approve=lambda question: input(f"  {question} [y/N] ").strip().lower() in {"y", "yes"},
        notify=lambda event: print(f"  · {event}"),
    )
    logs = Path("logs")
    logs.mkdir(exist_ok=True)
    print(f"Notes in {folder}. An empty line exits.")
    while True:
        try:
            request = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not request:
            break
        try:
            turn = agent.run(request)
        except ModelUnavailable as problem:
            print(f"  {problem}")
            continue
        print(f"\n{turn.answer}")
        name = datetime.now().strftime("%Y%m%d-%H%M%S-%f.json")
        (logs / name).write_text(json.dumps(turn.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
