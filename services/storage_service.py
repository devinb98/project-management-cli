"""Loads and saves the full user/project/task graph as JSON."""

import json
import os

from models import User, Project, Task

DEFAULT_PATH = os.path.join("data", "project_data.json")


class StorageService:
    def __init__(self, path=DEFAULT_PATH):
        self.path = path

    def load(self):
        """Return a list of User objects, recovering gracefully from problems."""
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except FileNotFoundError:
            # First run: no data file yet.
            return []
        except json.JSONDecodeError:
            # Corrupt/malformed file: warn but don't crash.
            print(f"Warning: {self.path} is not valid JSON; starting with empty data.")
            return []

        users = [User.from_dict(item) for item in raw]
        self._reseed_counters(users)
        return users

    def save(self, users):
        """Write all users (with nested projects and tasks) to disk."""
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump([u.to_dict() for u in users], f, indent=2)

    def _reseed_counters(self, users):
        """Advance each class's ID counter past the highest loaded ID."""
        max_user = max((u.id for u in users), default=0)
        max_project = max((p.id for u in users for p in u.projects), default=0)
        max_task = max(
            (t.id for u in users for p in u.projects for t in p.tasks), default=0
        )
        User.reseed_ids(max_user)
        Project.reseed_ids(max_project)
        Task.reseed_ids(max_task)

    # --- convenience lookups used by the CLI ---

    @staticmethod
    def find_user(users, name):
        for user in users:
            if user.name.lower() == name.lower():
                return user
        return None

    @staticmethod
    def find_project(users, title):
        for user in users:
            project = user.find_project(title)
            if project:
                return project
        return None
