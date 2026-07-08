"""Base class for people in the system (demonstrates inheritance: Person -> User)."""


class Person:
    # Class attribute used as an auto-incrementing ID counter.
    _id_counter = 0

    def __init__(self, name, email, id=None):
        # Assign a fresh ID unless one was provided (e.g. when loading from disk).
        # Use type(self) so each subclass keeps its own counter consistently.
        if id is None:
            cls = type(self)
            cls._id_counter += 1
            id = cls._id_counter
        self.id = id
        self.name = name
        self.email = email  # goes through the validating setter below

    @classmethod
    def reseed_ids(cls, highest_id):
        """Keep the counter ahead of IDs loaded from disk so new IDs don't collide."""
        if highest_id > cls._id_counter:
            cls._id_counter = highest_id

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        # Simple validation: controlled access via property/setter.
        if not value or "@" not in value or "." not in value:
            raise ValueError(f"Invalid email address: {value!r}")
        self._email = value

    def __repr__(self):
        return f"{type(self).__name__}(id={self.id}, name={self.name!r})"
