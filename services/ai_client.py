"""Reusable client that turns project/task data into a summary via a local Ollama model.

All external-service logic lives here so the CLI stays free of it. If Ollama is not
installed or not running, the client returns a clear message plus a deterministic
fallback summary instead of crashing.
"""


class AIClient:
    def __init__(self, model="llama3"):
        self.model = model

    def summarize_project(self, project):
        """Return a short summary / risk note / next step for a project."""
        prompt = self._build_prompt(project)
        try:
            import ollama  # imported lazily so the rest of the app runs without it
        except ImportError:
            return (
                "[AI unavailable: the 'ollama' package is not installed. "
                "Showing a local summary instead.]\n\n" + self._fallback_summary(project)
            )

        try:
            response = ollama.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
            )
            return response["message"]["content"].strip()
        except Exception as err:
            # e.g. Ollama server not running, or model not pulled.
            return (
                f"[AI unavailable: could not reach the Ollama model '{self.model}' "
                f"({err}). Showing a local summary instead.]\n\n"
                + self._fallback_summary(project)
            )

    def _build_prompt(self, project):
        """Send structured project/task info to the model."""
        lines = [
            "You are a project management assistant.",
            "Given the project below, write a brief summary, one risk note, and one",
            "suggested next step. Keep it under 120 words.",
            "",
            f"Project: {project.title}",
            f"Description: {project.description or '(none)'}",
            f"Due date: {project.due_date or '(none)'}",
            f"Progress: {project.progress()}% complete",
            "Tasks:",
        ]
        if project.tasks:
            for task in project.tasks:
                who = ", ".join(task.assigned_to) if task.assigned_to else "unassigned"
                lines.append(f"  - {task.title} [{task.status}] (contributors: {who})")
        else:
            lines.append("  (no tasks yet)")
        return "\n".join(lines)

    def _fallback_summary(self, project):
        """Deterministic, offline summary used when the AI service is unavailable."""
        total = len(project.tasks)
        done = sum(1 for t in project.tasks if t.is_done)
        remaining = total - done

        parts = [
            f"Summary: '{project.title}' has {total} task(s), {done} done "
            f"and {remaining} remaining ({project.progress()}% complete).",
        ]

        if project.is_overdue():
            parts.append(f"Risk: the project is past its due date ({project.due_date}) "
                         "with work still open.")
        elif remaining > 0:
            parts.append("Risk: work is still in progress; watch the remaining tasks.")
        else:
            parts.append("Risk: none apparent; all tasks are complete.")

        if remaining > 0:
            next_task = next(t for t in project.tasks if not t.is_done)
            parts.append(f"Next step: focus on '{next_task.title}'.")
        else:
            parts.append("Next step: review results and close out the project.")

        return "\n".join(parts)
