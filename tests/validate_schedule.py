"""
Schedule Validation Tests
==========================

Independently validates the generated placement schedule.

Checks:

1. Student conflicts
2. Room conflicts
3. Panel conflicts
4. Company operating slots
5. Company arrival times
6. Valid room IDs
7. Valid panel IDs
"""

import json
from pathlib import Path
from collections import defaultdict


# ============================================================
# PATHS
# ============================================================

ROOT_DIR = (
    Path(__file__).resolve().parent.parent
)

DATA_DIR = ROOT_DIR / "data"

SCHEDULE_FILE = (
    DATA_DIR / "schedule.json"
)

COMPANIES_FILE = (
    DATA_DIR / "companies.json"
)

ROOMS_FILE = (
    DATA_DIR / "rooms.json"
)

PANELS_FILE = (
    DATA_DIR / "panels.json"
)


# ============================================================
# LOAD JSON
# ============================================================

def load_json(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# TIME CONVERSION
# ============================================================

def time_to_minutes(time_string):

    hours, minutes = map(
        int,
        time_string.split(":")
    )

    return hours * 60 + minutes


# ============================================================
# OVERLAP CHECK
# ============================================================

def overlaps(
    start_a,
    end_a,
    start_b,
    end_b
):

    return (
        start_a < end_b
        and
        start_b < end_a
    )


# ============================================================
# MAIN VALIDATION
# ============================================================

def validate_schedule():

    print("=" * 70)
    print("PLACEMENT SCHEDULE VALIDATION")
    print("=" * 70)

    # --------------------------------------------------------
    # Load files
    # --------------------------------------------------------

    schedule = load_json(
        SCHEDULE_FILE
    )

    companies = load_json(
        COMPANIES_FILE
    )

    rooms = load_json(
        ROOMS_FILE
    )

    panels = load_json(
        PANELS_FILE
    )

    print()
    print(
        f"Schedule entries: {len(schedule)}"
    )

    # --------------------------------------------------------
    # Lookup tables
    # --------------------------------------------------------

    company_lookup = {
        company["company_id"]: company
        for company in companies
    }

    valid_room_ids = {
        room["room_id"]
        for room in rooms
    }

    valid_panel_ids = {
        panel["panel_id"]
        for panel in panels
    }

    # --------------------------------------------------------
    # Error collections
    # --------------------------------------------------------

    errors = []

    student_bookings = defaultdict(list)

    room_bookings = defaultdict(list)

    panel_bookings = defaultdict(list)

    # ========================================================
    # BASIC VALIDATION
    # ========================================================

    for interview in schedule:

        interview_id = interview[
            "interview_id"
        ]

        student_id = interview[
            "student_id"
        ]

        company_id = interview[
            "company_id"
        ]

        day = interview[
            "day"
        ]

        room_id = interview[
            "room_id"
        ]

        panel_id = interview[
            "panel_id"
        ]

        start = time_to_minutes(
            interview["start_time"]
        )

        end = time_to_minutes(
            interview["end_time"]
        )

        # ----------------------------------------------------
        # Check company exists
        # ----------------------------------------------------

        if company_id not in company_lookup:

            errors.append(
                f"{interview_id}: "
                f"Unknown company {company_id}"
            )

            continue

        company = company_lookup[
            company_id
        ]

        # ----------------------------------------------------
        # Check room
        # ----------------------------------------------------

        if room_id not in valid_room_ids:

            errors.append(
                f"{interview_id}: "
                f"Invalid room {room_id}"
            )

        # ----------------------------------------------------
        # Check panel
        # ----------------------------------------------------

        if panel_id not in valid_panel_ids:

            errors.append(
                f"{interview_id}: "
                f"Invalid panel {panel_id}"
            )

        # ----------------------------------------------------
        # Check time
        # ----------------------------------------------------

        if end <= start:

            errors.append(
                f"{interview_id}: "
                f"Invalid time "
                f"{interview['start_time']}-"
                f"{interview['end_time']}"
            )

        # ----------------------------------------------------
        # Check company day
        # ----------------------------------------------------

        if day != company[
            "placement_day"
        ]:

            errors.append(
                f"{interview_id}: "
                f"Scheduled on {day}, "
                f"but company operates on "
                f"{company['placement_day']}"
            )

        # ----------------------------------------------------
        # Company operating slot
        # ----------------------------------------------------

        slot_start = time_to_minutes(
            company["slot"]["start_time"]
        )

        slot_end = time_to_minutes(
            company["slot"]["end_time"]
        )

        if start < slot_start:

            errors.append(
                f"{interview_id}: "
                f"Starts before company slot"
            )

        if end > slot_end:

            errors.append(
                f"{interview_id}: "
                f"Ends after company slot"
            )

        # ----------------------------------------------------
        # Company arrival
        # ----------------------------------------------------

        arrival = time_to_minutes(
            company["arrival_time"]
        )

        if start < arrival:

            errors.append(
                f"{interview_id}: "
                f"Starts before company arrival "
                f"({company['arrival_time']})"
            )

        # ----------------------------------------------------
        # Store booking for overlap checks
        # ----------------------------------------------------

        student_bookings[
            (
                student_id,
                day
            )
        ].append({

            "id": interview_id,

            "start": start,

            "end": end,

        })

        room_bookings[
            (
                room_id,
                day
            )
        ].append({

            "id": interview_id,

            "start": start,

            "end": end,

        })

        panel_bookings[
            (
                panel_id,
                day
            )
        ].append({

            "id": interview_id,

            "start": start,

            "end": end,

        })

    # ========================================================
    # CHECK STUDENT CONFLICTS
    # ========================================================

    student_conflicts = 0

    for key, bookings in (
        student_bookings.items()
    ):

        for i in range(
            len(bookings)
        ):

            for j in range(
                i + 1,
                len(bookings)
            ):

                first = bookings[i]
                second = bookings[j]

                if overlaps(
                    first["start"],
                    first["end"],
                    second["start"],
                    second["end"]
                ):

                    student_conflicts += 1

                    errors.append(
                        f"STUDENT CONFLICT: "
                        f"{key[0]} "
                        f"{first['id']} overlaps "
                        f"{second['id']}"
                    )

    # ========================================================
    # CHECK ROOM CONFLICTS
    # ========================================================

    room_conflicts = 0

    for key, bookings in (
        room_bookings.items()
    ):

        for i in range(
            len(bookings)
        ):

            for j in range(
                i + 1,
                len(bookings)
            ):

                first = bookings[i]
                second = bookings[j]

                if overlaps(
                    first["start"],
                    first["end"],
                    second["start"],
                    second["end"]
                ):

                    room_conflicts += 1

                    errors.append(
                        f"ROOM CONFLICT: "
                        f"{key[0]} "
                        f"{first['id']} overlaps "
                        f"{second['id']}"
                    )

    # ========================================================
    # CHECK PANEL CONFLICTS
    # ========================================================

    panel_conflicts = 0

    for key, bookings in (
        panel_bookings.items()
    ):

        for i in range(
            len(bookings)
        ):

            for j in range(
                i + 1,
                len(bookings)
            ):

                first = bookings[i]
                second = bookings[j]

                if overlaps(
                    first["start"],
                    first["end"],
                    second["start"],
                    second["end"]
                ):

                    panel_conflicts += 1

                    errors.append(
                        f"PANEL CONFLICT: "
                        f"{key[0]} "
                        f"{first['id']} overlaps "
                        f"{second['id']}"
                    )

    # ========================================================
    # RESULTS
    # ========================================================

    print()
    print("=" * 70)
    print("VALIDATION RESULTS")
    print("=" * 70)

    print(
        f"Student conflicts: "
        f"{student_conflicts}"
    )

    print(
        f"Room conflicts:    "
        f"{room_conflicts}"
    )

    print(
        f"Panel conflicts:   "
        f"{panel_conflicts}"
    )

    print(
        f"Other errors:      "
        f"{len(errors) - student_conflicts - room_conflicts - panel_conflicts}"
    )

    print()

    if errors:

        print(
            "❌ VALIDATION FAILED"
        )

        print()

        # Show first 20 errors.
        for error in errors[:20]:

            print(
                " -",
                error
            )

        if len(errors) > 20:

            print()

            print(
                f"... and "
                f"{len(errors) - 20} more errors."
            )

        return False

    else:

        print(
            "✅ VALIDATION PASSED"
        )

        print()
        print(
            "The generated schedule has:"
        )

        print(
            "  ✓ No student overlaps"
        )

        print(
            "  ✓ No room overlaps"
        )

        print(
            "  ✓ No panel overlaps"
        )

        print(
            "  ✓ Valid company days"
        )

        print(
            "  ✓ Valid company slots"
        )

        print(
            "  ✓ Valid company arrival times"
        )

        print(
            "  ✓ Valid rooms"
        )

        print(
            "  ✓ Valid panels"
        )

        return True


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    success = validate_schedule()

    if not success:

        raise SystemExit(1)