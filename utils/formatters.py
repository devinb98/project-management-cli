"""Presentation helpers built on rich; keeps display code out of models/services."""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def print_message(text):
    console.print(text)


def print_users(users):
    if not users:
        console.print("[yellow]No users yet.[/yellow]")
        return
    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Email")
    table.add_column("Projects", justify="right")
    for user in users:
        table.add_row(str(user.id), user.name, user.email, str(len(user.projects)))
    console.print(table)


def print_projects(user):
    if not user.projects:
        console.print(f"[yellow]{user.name} has no projects yet.[/yellow]")
        return
    table = Table(title=f"Projects for {user.name}")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Due date")
    table.add_column("Progress", justify="right")
    table.add_column("Tasks", justify="right")
    for project in user.projects:
        table.add_row(
            str(project.id),
            project.title,
            project.due_date or "-",
            f"{project.progress()}%",
            str(len(project.tasks)),
        )
    console.print(table)


def print_tasks(project):
    if not project.tasks:
        console.print(f"[yellow]'{project.title}' has no tasks yet.[/yellow]")
        return
    table = Table(title=f"Tasks in {project.title}")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Status")
    table.add_column("Contributors")
    for task in project.tasks:
        status = "[green]done[/green]" if task.is_done else "[cyan]todo[/cyan]"
        who = ", ".join(task.assigned_to) if task.assigned_to else "-"
        table.add_row(str(task.id), task.title, status, who)
    console.print(table)


def print_summary(project_title, text):
    console.print(Panel(text, title=f"Summary: {project_title}", expand=False))
