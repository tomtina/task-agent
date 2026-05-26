from __future__ import annotations
from datetime import datetime, date, time, timedelta
import json

from app.models.task import Task
from app.models.schedule import Schedule


def parse_time(time_str: str) -> time:
    return datetime.strptime(time_str.strip('"'), "%H:%M").time()


def parse_working_days(config_days: str) -> list[int]:
    return json.loads(config_days)


def get_working_hours(config: dict[str, str]) -> tuple[time, time]:
    start = parse_time(config.get("working_hours_start", '"09:00"'))
    end = parse_time(config.get("working_hours_end", '"18:00"'))
    return start, end


def get_break_minutes(config: dict[str, str]) -> int:
    return json.loads(config.get("break_time_minutes", "30"))


def get_working_days(config: dict[str, str]) -> list[int]:
    return parse_working_days(config.get("preferred_working_days", "[0,1,2,3,4]"))


def next_working_day(d: date, working_days: list[int]) -> date:
    for _ in range(7):
        d = d + timedelta(days=1)
        if d.weekday() in working_days:
            return d
    return d


def iter_working_days(start: date, days: int, working_days: list[int]) -> list[date]:
    result = []
    current = start
    while len(result) < days:
        if current.weekday() in working_days:
            result.append(current)
        current += timedelta(days=1)
    return result


def get_free_slots(
    work_date: date,
    work_start: time,
    work_end: time,
    break_minutes: int,
    existing_schedules: list[Schedule],
) -> list[tuple[datetime, datetime]]:
    """Return free time slots for a given day as (start_dt, end_dt) pairs."""
    day_start = datetime.combine(work_date, work_start)
    day_end = datetime.combine(work_date, work_end)

    # Collect all occupied blocks
    occupied: list[tuple[datetime, datetime]] = []

    # Add break time
    break_start = day_start + timedelta(hours=4)
    break_end = break_start + timedelta(minutes=break_minutes)
    occupied.append((break_start, break_end))

    # Add existing schedules
    for sched in existing_schedules:
        s_start = datetime.fromisoformat(sched.scheduled_start)
        s_end = datetime.fromisoformat(sched.scheduled_end)
        if s_start.date() == work_date:
            occupied.append((s_start, s_end))

    occupied.sort()

    # Compute free slots by subtracting occupied from [day_start, day_end]
    free: list[tuple[datetime, datetime]] = []
    cursor = day_start

    for occ_start, occ_end in occupied:
        if occ_end <= cursor:
            continue
        if occ_start > cursor:
            free.append((cursor, occ_start))
        cursor = max(cursor, occ_end)

    if cursor < day_end:
        free.append((cursor, day_end))

    return free


def find_first_slot_that_fits(
    free_slots: list[tuple[datetime, datetime]],
    duration_minutes: int,
) -> tuple[datetime, datetime] | None:
    """Return the first slot that can accommodate the given duration."""
    duration = timedelta(minutes=duration_minutes)
    for slot_start, slot_end in free_slots:
        if (slot_end - slot_start) >= duration:
            return (slot_start, slot_start + duration)
    return None


def split_slot(
    slot: tuple[datetime, datetime],
    occupied: tuple[datetime, datetime],
) -> list[tuple[datetime, datetime]]:
    """Replace a slot with remaining free portions after subtracting occupied."""
    result: list[tuple[datetime, datetime]] = []
    if occupied[0] > slot[0]:
        result.append((slot[0], occupied[0]))
    if occupied[1] < slot[1]:
        result.append((occupied[1], slot[1]))
    return result


def apply_elastic_time(
    slots: list[tuple[datetime, datetime]],
    ratio: float,
) -> list[tuple[datetime, datetime]]:
    """Shrink each slot by ratio to leave elastic/buffer time."""
    if ratio <= 0:
        return slots
    shrunk = []
    for start, end in slots:
        total_minutes = (end - start).total_seconds() / 60
        shrink_minutes = total_minutes * ratio / 2
        new_start = start + timedelta(minutes=shrink_minutes)
        new_end = end - timedelta(minutes=shrink_minutes)
        if new_end > new_start:
            shrunk.append((new_start, new_end))
    return shrunk
