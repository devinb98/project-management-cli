"""A single unit of work inside a project."""

VALID_STATUSES = ("todo", "done")


class Task:
    _id_counter = 0

    def __init__(self, title, status="todo", assigned_to=None, id=None):
        if id is None:
            Task._id_counter += 1
            id = Task._id_counter
        self.id = id
        self.title = title
        self.status = status  # validated by the setter
        # Contributors on the task (supports many-to-many: many users per task).
        self.assigned_to = list(assigned_to) if assigned_to else []

    @classmethod
    def reseed_ids(cls, highest_id):
        if highest_id > cls._id_counter:
            cls._id_counter = highest_id

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        # Restrict status to a known set of values.
        if value not in VALID_STATUSES:
            raise ValueError(f"Invalid status {value!r}; expected one of {VALID_STATUSES}")
        self._status = value

    def mark_complete(self):
        self.status = "done"

    @property
    def is_done(self):
        return self.status == "done"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            status=data.get("status", "todo"),
            assigned_to=data.get("assigned_to", []),
            id=data.get("id"),
        )

    def __str__(self):
        mark = "x" if self.is_done else " "
        who = f" ({', '.join(self.assigned_to)})" if self.assigned_to else ""
        return f"[{mark}] {self.title}{who}"
