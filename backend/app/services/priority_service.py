from __future__ import annotations
from datetime import datetime, timezone
from app.models.task import Task


class PriorityService:
    # Configurable weights
    URGENCY_WEIGHT = 0.4
    IMPORTANCE_WEIGHT = 0.3
    OVERDUE_WEIGHT = 0.2
    QUICK_WIN_WEIGHT = 0.1

    def calculate_priority(self, task: Task) -> float:
        urgency = self._calc_urgency(task)
        importance = self._calc_importance(task)
        overdue = self._calc_overdue_penalty(task)
        quick_win = self._calc_quick_win(task)

        score = (
            self.URGENCY_WEIGHT * urgency
            + self.IMPORTANCE_WEIGHT * importance
            + self.OVERDUE_WEIGHT * overdue
            + self.QUICK_WIN_WEIGHT * quick_win
        )
        return round(score, 4)

    def _calc_urgency(self, task: Task) -> float:
        """urgency decays linearly over 14 days from deadline."""
        if not task.deadline:
            return 0.5  # neutral urgency for tasks without deadlines

        try:
            deadline_dt = datetime.fromisoformat(task.deadline)
            now = datetime.now(timezone.utc)
            if deadline_dt.tzinfo is None:
                deadline_dt = deadline_dt.replace(tzinfo=timezone.utc)

            days_until = (deadline_dt - now).total_seconds() / 86400
            if days_until <= 0:
                return 1.0  # already due or overdue
            return max(0.0, 1.0 - (days_until / 14.0))
        except (ValueError, TypeError):
            return 0.5

    def _calc_importance(self, task: Task) -> float:
        """Map user priority 1-5 to [0, 1]."""
        return (task.priority - 1) / 4.0

    def _calc_overdue_penalty(self, task: Task) -> float:
        """Return 0.3 if task is past deadline and not completed."""
        if not task.deadline or task.status == "completed":
            return 0.0

        try:
            deadline_dt = datetime.fromisoformat(task.deadline)
            if deadline_dt.tzinfo is None:
                deadline_dt = deadline_dt.replace(tzinfo=timezone.utc)
            now = datetime.now(timezone.utc)
            return 0.3 if now > deadline_dt else 0.0
        except (ValueError, TypeError):
            return 0.0

    def _calc_quick_win(self, task: Task) -> float:
        """Bonus for tasks that can be completed quickly."""
        return 0.1 if task.estimated_duration <= 30 else 0.0

    async def recalculate_all(self, tasks: list[Task]) -> None:
        """Recalculate priority scores for a list of tasks."""
        for task in tasks:
            task.priority_score = self.calculate_priority(task)
