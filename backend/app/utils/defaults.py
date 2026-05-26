from __future__ import annotations
import json

# Cold-start default user config values
DEFAULT_CONFIG: dict[str, str] = {
    "working_hours_start": json.dumps("09:00"),
    "working_hours_end": json.dumps("18:00"),
    "break_time_minutes": json.dumps(30),
    "preferred_working_days": json.dumps([0, 1, 2, 3, 4]),  # Mon-Fri
    "elastic_time_ratio": json.dumps(0.15),
}

DEFAULT_PRIORITY = 3
DEFAULT_ESTIMATED_DURATION = 60  # minutes
DECOMPOSITION_THRESHOLD_MINUTES = 120
MAX_SUBTASK_DURATION = 120
MIN_SUBTASK_DURATION = 30
SCHEDULE_LOOKAHEAD_DAYS = 7
