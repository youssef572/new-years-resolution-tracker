# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    days = set()

    for day, name in checkins:
        if name == resolution:
            days.add(day)

    return len(days)


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    days = set()

    for day, name in checkins:
        if name == resolution:
            days.add(date.fromisoformat(day))

    if not days:
        return (0, 0)

    sorted_days = sorted(days)

    longest = 0
    streak = 0
    previous = None

    for day in sorted_days:
        if previous is not None and day == previous + timedelta(days=1):
            streak += 1
        else:
            streak = 1

        longest = max(longest, streak)
        previous = day

    today = date.fromisoformat(today)

    if today in days:
        current_day = today
    else:
        current_day = today - timedelta(days=1)

    current = 0

    while current_day in days:
        current += 1
        current_day -= timedelta(days=1)

    return (longest, current)


# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    days = set()

    for day, name in checkins:
        if name == resolution:
            days.add(date.fromisoformat(day))

    if not days:
        return (0, 0)

    today = date.fromisoformat(today)
    first_day = min(days)

    if today in days:
        last_day = today
    else:
        last_day = today - timedelta(days=1)

    used_freezes = set()
    longest = 0
    streak = 0
    current_day = first_day

    while current_day <= last_day:
        if current_day in days:
            streak += 1
            longest = max(longest, streak)

        else:
            month = (current_day.year, current_day.month)

            if month not in used_freezes:
                used_freezes.add(month)
            else:
                streak = 0

        current_day += timedelta(days=1)

    return (longest, streak)


# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    days = set()

    for day, name in checkins:
        if name == resolution:
            days.add(date.fromisoformat(day))

    if not days:
        return (0, 0)

    today = date.fromisoformat(today)
    first_day = min(days)

    first_week = first_day - timedelta(days=first_day.weekday())
    current_week = today - timedelta(days=today.weekday())

    longest = 0
    streak = 0
    week = first_week

    while week <= current_week:
        week_end = week + timedelta(days=6)
        count = 0

        for day in days:
            if week <= day <= week_end:
                count += 1

        if count >= per_week:
            streak += 1
            longest = max(longest, streak)

        elif week != current_week:
            streak = 0

        week += timedelta(days=7)

    return (longest, streak)


# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    today = date.fromisoformat(today)

    checkins = []
    bad_lines = []

    for line_number, line in enumerate(lines, start=1):
        if not isinstance(line, str) or line.count(",") != 1:
            bad_lines.append(line_number)
            continue

        parts = line.split(",")
        date_text = parts[0].strip()
        resolution = parts[1].strip().lower()

        if not date_text or resolution not in goals:
            bad_lines.append(line_number)
            continue

        if date_text.lower() == "undo":
            found = False

            for index in range(len(checkins) - 1, -1, -1):
                if checkins[index][1] == resolution:
                    checkins.pop(index)
                    found = True
                    break

            if not found:
                bad_lines.append(line_number)

            continue

        parsed_date = None

        try:
            if len(date_text) == 10 and date_text[4] == "-" and date_text[7] == "-":
                parsed_date = date.fromisoformat(date_text)

                if parsed_date.isoformat() != date_text:
                    parsed_date = None

            else:
                pieces = date_text.split("/")

                if len(pieces) == 3 and len(pieces[2]) == 4:
                    parsed_date = date(
                        int(pieces[2]),
                        int(pieces[0]),
                        int(pieces[1])
                    )

        except ValueError:
            parsed_date = None

        if parsed_date is None or parsed_date > today:
            bad_lines.append(line_number)
        else:
            checkins.append((parsed_date.isoformat(), resolution))

    return (checkins, bad_lines)


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, bad_lines = clean_log(lines, goals, today)

    rows = []

    for resolution, goal in goals.items():
        days = days_done(checkins, resolution)

        if goal == "daily":
            longest, current = freeze_streaks(
                checkins, resolution, today
            )
            unit = "days"

        else:
            longest, current = weekly_streaks(
                checkins, resolution, goal, today
            )
            unit = "weeks"

        rows.append((resolution, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))

    return rows


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
