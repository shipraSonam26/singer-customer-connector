# Bookmark management.

import json
import os
import tempfile
from typing import Any


class StateManager:

    def __init__(self, state_file: str):
        self.state_file = state_file
        self.state = self.load_state()

    def load_state(self) -> dict:
        """Load previously persisted Singer state."""

        if not os.path.exists(self.state_file):
            return {}

        with open(self.state_file, "r") as file:
            contents = file.read().strip()

        # A newly created state file is often empty. Treat it the same as
        # missing state so the first extraction can start without a bookmark.
        if not contents:
            return {}

        state = json.loads(contents)
        if not isinstance(state, dict):
            raise ValueError(
                f"State file {self.state_file!r} must contain a JSON object"
            )
        return state

    def get_bookmark(self, stream: str) -> int | None:
        """Return the previous bookmark for a stream."""

        return (
            self.state
            .get("bookmarks", {})
            .get(stream, {})
            .get("created")
        )

    def update_bookmark(
        self,
        stream: str,
        created_timestamp: int
    ) -> None:
        """Advance the in-memory bookmark."""

        bookmarks = self.state.setdefault(
            "bookmarks", {}
        )

        stream_state = bookmarks.setdefault(
            stream, {}
        )

        previous = stream_state.get("created", 0)

        stream_state["created"] = max(
            previous,
            created_timestamp
        )

    def get_state(self) -> dict:
        """Return the current Singer state."""

        return self.state

    def save_state(self) -> None:
        """Persist state atomically to local JSON."""

        directory = os.path.dirname(
            os.path.abspath(self.state_file)
        )

        fd, temp_path = tempfile.mkstemp(
            dir=directory,
            prefix=".state_",
            suffix=".tmp"
        )

        try:
            with os.fdopen(fd, "w") as file:
                json.dump(self.state, file, indent=4)
                file.flush()
                os.fsync(file.fileno())

            os.replace(temp_path, self.state_file)

        except Exception:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise
