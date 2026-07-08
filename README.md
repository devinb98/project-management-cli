# Project Management CLI

A command-line project tracker for a team of developers. Administrators can manage
**users**, **projects**, and **tasks**, with data persisted locally as JSON and an
optional AI-generated project summary powered by a local [Ollama](https://ollama.com)
model.

## Features

- Create and list users.
- Add projects to users and list a user's projects (one-to-many: User → Projects).
- Add tasks to projects with one or more contributors, and mark them complete
  (one-to-many: Project → Tasks; many contributors per task).
- Local JSON persistence with graceful handling of missing/corrupt files.
- `summarize-project` uses a reusable AI client that talks to a local Ollama model,
  and falls back to a deterministic local summary when Ollama isn't available.

## Project structure

```
project-management-cli/
├── main.py                     # argparse entry point + command dispatch
├── models/
│   ├── person.py               # Person base class (inheritance target)
│   ├── user.py                 # User(Person)
│   ├── project.py              # Project (owns tasks)
│   └── task.py                 # Task
├── services/
│   ├── storage_service.py      # JSON load/save
│   └── ai_client.py            # Reusable Ollama client + offline fallback
├── utils/
│   └── formatters.py           # rich tables / panels
├── data/
│   └── project_data.json       # created on first save
└── requirements.txt
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

External packages (see `requirements.txt`):

- [`rich`](https://pypi.org/project/rich/) — formatted tables and panels.
- [`ollama`](https://pypi.org/project/ollama/) — local AI model client.

The AI summary works best with Ollama installed and a model pulled
(e.g. `ollama pull llama3`). Without it, `summarize-project` still works and shows a
local rule-based summary.

## Usage

```bash
python main.py add-user --name "Alex" --email "alex@example.com"
python main.py add-project --user "Alex" --title "CLI Tool" --description "Build project tracker" --due-date 2026-08-01
python main.py add-task --project "CLI Tool" --title "Implement add-task command" --assigned-to Alex Sam
python main.py complete-task --project "CLI Tool" --task "Implement add-task command"
python main.py list-users
python main.py list-projects --user "Alex"
python main.py list-tasks --project "CLI Tool"
python main.py summarize-project --project "CLI Tool"
```

Run `python main.py --help` (or `python main.py <command> --help`) for full options.

## Data

All data lives in `data/project_data.json`. It is created automatically on the first
write and re-read on every command.
```
