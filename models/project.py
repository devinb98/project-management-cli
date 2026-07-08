"""A project owned by a user; holds a collection of tasks (one-to-many)."""

from datetime import date

from .task import Task


class Project:
    _id_counter = 0

    def __init__(self, title, description="", due_date=None, owner_name=None,
                 tasks=None, id=None):
        if id is None:
            Project._id_counter += 1
            id = Project._id_counter
        self.id = id
        self.title = title
        self.description = description
        self.due_date = due_date  # ISO string like "2026-08-01", or None
        self.owner_name = owner_name
        # One-to-many: a project owns many tasks.
        self.tasks = list(tasks) if tasks else []

    @classmethod
    def reseed_ids(cls, highest_id):
        if highest_id > cls._id_counter:
            cls._id_counter = highest_id

    def add_task(self, task):
        self.tasks.append(task)

    def find_task(self, title):
        # Case-insensitive lookup by title.
        for task in self.tasks:
            if task.title.lower() == title.lower():
                return task
        return None

    def complete_task(self, title):
        task = self.find_task(title)
        if task is None:
            return False
        task.mark_complete()
        return True

    def progress(self):
        """Return percent of tasks completed (0-100)."""
        if not self.tasks:
            return 0
        done = sum(1 for t in self.tasks if t.is_done)
        return round(done / len(self.tasks) * 100)

    def is_overdue(self):
        """True if the due date has passed and work remains."""
        if not self.due_date:
            return False
        try:
            due = date.fromisoformat(self.due_date)
        except ValueError:
            return False
        return due < date.today() and self.progress() < 100

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_name": self.owner_name,
            "tasks": [t.to_dict() for t in self.tasks],
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            owner_name=data.get("owner_name"),
            tasks=[Task.from_dict(t) for t in data.get("tasks", [])],
            id=data.get("id"),
        )

    def __str__(self):
        due = f" (due {self.due_date})" if self.due_date else ""
        return f"{self.title}{due} - {self.progress()}% complete, {len(self.tasks)} task(s)"
