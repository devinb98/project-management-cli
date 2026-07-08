"""Command-line entry point for the project management tool.

The CLI parses commands and delegates to the models and services. It loads data,
applies a change, saves, and renders output with the rich formatters.
"""

import argparse

from models import User, Project, Task
from services import StorageService, AIClient
from utils import formatters


def build_parser():
    parser = argparse.ArgumentParser(
        prog="project-management-cli",
        description="Manage users, projects, and tasks from the command line.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add-user --name --email
    p = subparsers.add_parser("add-user", help="Create a new user")
    p.add_argument("--name", required=True)
    p.add_argument("--email", required=True)

    # list-users
    subparsers.add_parser("list-users", help="List all users")

    # add-project --user --title --description [--due-date]
    p = subparsers.add_parser("add-project", help="Add a project to a user")
    p.add_argument("--user", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--due-date", dest="due_date", help="ISO date, e.g. 2026-08-01")

    # list-projects --user
    p = subparsers.add_parser("list-projects", help="List a user's projects")
    p.add_argument("--user", required=True)

    # add-task --project --title [--assigned-to ...]
    p = subparsers.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--assigned-to", dest="assigned_to", nargs="*", default=[],
                   help="One or more contributor names")

    # complete-task --project --task
    p = subparsers.add_parser("complete-task", help="Mark a task as done")
    p.add_argument("--project", required=True)
    p.add_argument("--task", required=True)

    # list-tasks --project
    p = subparsers.add_parser("list-tasks", help="List a project's tasks")
    p.add_argument("--project", required=True)

    # summarize-project --project
    p = subparsers.add_parser("summarize-project", help="AI summary of a project")
    p.add_argument("--project", required=True)

    return parser


# --- command handlers ---

def cmd_add_user(args, users, storage):
    if storage.find_user(users, args.name):
        formatters.print_message(f"[red]A user named '{args.name}' already exists.[/red]")
        return
    try:
        user = User(args.name, args.email)
    except ValueError as err:
        formatters.print_message(f"[red]{err}[/red]")
        return
    users.append(user)
    storage.save(users)
    formatters.print_message(f"[green]Added user:[/green] {user}")


def cmd_list_users(args, users, storage):
    formatters.print_users(users)


def cmd_add_project(args, users, storage):
    user = storage.find_user(users, args.user)
    if not user:
        formatters.print_message(f"[red]No user named '{args.user}'.[/red]")
        return
    project = Project(args.title, args.description, args.due_date)
    user.add_project(project)
    storage.save(users)
    formatters.print_message(f"[green]Added project:[/green] {project}")


def cmd_list_projects(args, users, storage):
    user = storage.find_user(users, args.user)
    if not user:
        formatters.print_message(f"[red]No user named '{args.user}'.[/red]")
        return
    formatters.print_projects(user)


def cmd_add_task(args, users, storage):
    project = storage.find_project(users, args.project)
    if not project:
        formatters.print_message(f"[red]No project named '{args.project}'.[/red]")
        return
    task = Task(args.title, assigned_to=args.assigned_to)
    project.add_task(task)
    storage.save(users)
    formatters.print_message(f"[green]Added task:[/green] {task}")


def cmd_complete_task(args, users, storage):
    project = storage.find_project(users, args.project)
    if not project:
        formatters.print_message(f"[red]No project named '{args.project}'.[/red]")
        return
    if project.complete_task(args.task):
        storage.save(users)
        formatters.print_message(f"[green]Completed task:[/green] {args.task}")
    else:
        formatters.print_message(
            f"[red]No task named '{args.task}' in '{args.project}'.[/red]"
        )


def cmd_list_tasks(args, users, storage):
    project = storage.find_project(users, args.project)
    if not project:
        formatters.print_message(f"[red]No project named '{args.project}'.[/red]")
        return
    formatters.print_tasks(project)


def cmd_summarize_project(args, users, storage):
    project = storage.find_project(users, args.project)
    if not project:
        formatters.print_message(f"[red]No project named '{args.project}'.[/red]")
        return
    client = AIClient()
    summary = client.summarize_project(project)
    formatters.print_summary(project.title, summary)


HANDLERS = {
    "add-user": cmd_add_user,
    "list-users": cmd_list_users,
    "add-project": cmd_add_project,
    "list-projects": cmd_list_projects,
    "add-task": cmd_add_task,
    "complete-task": cmd_complete_task,
    "list-tasks": cmd_list_tasks,
    "summarize-project": cmd_summarize_project,
}


def main():
    parser = build_parser()
    args = parser.parse_args()

    storage = StorageService()
    users = storage.load()

    handler = HANDLERS[args.command]
    handler(args, users, storage)


if __name__ == "__main__":
    main()
