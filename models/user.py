"""A user of the system; owns a collection of projects (one-to-many)."""

from .person import Person
from .project import Project


class User(Person):
    def __init__(self, name, email, projects=None, id=None):
        super().__init__(name, email, id=id)
        # One-to-many: a user owns many projects.
        self.projects = list(projects) if projects else []

    def add_project(self, project):
        project.owner_name = self.name
        self.projects.append(project)

    def find_project(self, title):
        for project in self.projects:
            if project.title.lower() == title.lower():
                return project
        return None

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "projects": [p.to_dict() for p in self.projects],
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            email=data["email"],
            projects=[Project.from_dict(p) for p in data.get("projects", [])],
            id=data.get("id"),
        )

    def __str__(self):
        return f"{self.name} <{self.email}> - {len(self.projects)} project(s)"
