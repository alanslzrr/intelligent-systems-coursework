"""The application that the agent operates: text notes in a folder."""

from __future__ import annotations

from pathlib import Path

from .tools import Tool, ToolError

FORBIDDEN = set('/\\:')


class NoteStore:
    def __init__(self, folder: str | Path):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    def path(self, title: str) -> Path:
        """File of a note. A title can never point outside the folder."""
        name = title.strip().lower()
        if not name or name.startswith(".") or FORBIDDEN & set(name):
            raise ToolError(f"invalid title '{title}': it cannot be empty, start with a dot or contain / \\ :")
        return self.folder / f"{name}.txt"

    def existing(self, title: str) -> Path:
        path = self.path(title)
        if not path.exists():
            raise ToolError(f"there is no note called '{title}'")
        return path

    def titles(self) -> list[str]:
        return sorted(path.stem for path in self.folder.glob("*.txt"))

    def list(self) -> str:
        return ", ".join(self.titles()) or "There are no notes."

    def read(self, title: str) -> str:
        return self.existing(title).read_text(encoding="utf-8")

    def write(self, title: str, text: str) -> str:
        path = self.path(title)
        replaced = path.exists()
        path.write_text(text, encoding="utf-8")
        return f"Note '{path.stem}' {'replaced' if replaced else 'created'}."

    def append(self, title: str, text: str) -> str:
        if not self.exists(title):
            # Naming the tool that does work lets the model recover by itself.
            raise ToolError(f"there is no note called '{title}'. Use write_note to create it")
        path = self.existing(title)
        content = path.read_text(encoding="utf-8")
        break_ = "" if not content or content.endswith("\n") else "\n"
        path.write_text(f"{content}{break_}{text}\n", encoding="utf-8")
        return f"Text added to the note '{path.stem}'."

    def delete(self, title: str) -> str:
        path = self.existing(title)
        path.unlink()
        return f"Note '{path.stem}' deleted."

    def exists(self, title: str) -> bool:
        try:
            return self.path(title).exists()
        except ToolError:
            return False


def note_tools(store: NoteStore) -> list[Tool]:
    title = {"title": {"type": "string", "description": "Title of the note, usually one or two words."}}

    def text(description: str) -> dict:
        return {"text": {"type": "string", "description": description}}

    return [
        Tool("list_notes", "Lists the titles of all the saved notes.", store.list),
        Tool("read_note", "Returns the content of a note.", store.read, title),
        Tool(
            "write_note", "Creates a note, or replaces the whole content of an existing one in a single call.",
            store.write, title | text("Complete content of the note."), changes_state=True,
            needs_approval=lambda title, **_: f"Replace the content of '{title}'?" if store.exists(title) else None,
        ),
        Tool(
            "append_to_note", "Adds text at the end of an existing note and keeps what it already had.",
            store.append, title | text("Text to add at the end."), changes_state=True,
        ),
        Tool(
            "delete_note", "Removes a note completely. To change what it says, use write_note.", store.delete, title, changes_state=True,
            needs_approval=lambda title: f"Delete the note '{title}'?" if store.exists(title) else None,
        ),
    ]
