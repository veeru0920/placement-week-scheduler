import json
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


# ============================================================
# LOAD JSON
# ============================================================

def load(filename):
    path = DATA / filename

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)


# ============================================================
# TIME CONVERSION
# ============================================================

def time_to_minutes(value):
    hours, minutes = map(
        int,
        value.split(":")
    )

    return hours * 60 + minutes


# ============================================================
# MAIN EVALUATION
# ============================================================

def main():

    # --------------------------------------------------------
    # Load files
    # --------------------------------------------------------

    baseline = load(
        "schedule.json"
    )

    replanned = load(
        "replanned_schedule.json"
    )

    changes = load(
        "changes.json"
    )

    # --------------------------------------------------------
    # Create lookup dictionaries
    # --------------------------------------------------------

    baseline_by_id = {
        item["interview_id"]: item
        for item in baseline
    }

    replanned_by_id = {
        item["interview_id"]: item
        for item in replanned
    }

    # ========================================================
    # BASIC COUNTS
    # ========================================================

    baseline_count = len(
        baseline
    )

    replanned_count = len(
        replanned
    )

    unscheduled_count = (
        baseline_count
        - replanned_count
    )

    # ========================================================
    # CHANGE COUNTS
    # ========================================================

    rescheduled = [
        item
        for item in changes
        if item.get("change")
        == "RESCHEDULED"
    ]

    unscheduled_changes = [
        item
        for item in changes
        if item.get("change")
        == "UNSCHEDULED"
    ]

    # ========================================================
    # FIND AFFECTED C04 INTERVIEWS
    #
    # C04 arrival changed from 09:00 to 11:00.
    #
    # Therefore Day 1 C04 interviews originally starting
    # before 11:00 are considered affected.
    # ========================================================

    affected = []

    unaffected = []

    for interview in baseline:

        is_c04 = (
            interview.get("company_id")
            == "C04"
        )

        is_day1 = (
            interview.get("day")
            == "Day 1"
        )

        if is_c04 and is_day1:

            start = time_to_minutes(
                interview["start_time"]
            )

            if start < 11 * 60:

                affected.append(
                    interview
                )

                continue

        unaffected.append(
            interview
        )

    # ========================================================
    # AFFECTED INTERVIEW RESULTS
    # ========================================================

    affected_rescheduled = 0
    affected_unscheduled = 0
    affected_unchanged = 0

    for interview in affected:

        interview_id = interview[
            "interview_id"
        ]

        if interview_id not in replanned_by_id:

            affected_unscheduled += 1

            continue

        new_interview = replanned_by_id[
            interview_id
        ]

        if (
            interview["start_time"]
            == new_interview["start_time"]
            and
            interview["end_time"]
            == new_interview["end_time"]
        ):

            affected_unchanged += 1

        else:

            affected_rescheduled += 1

    # ========================================================
    # UNAFFECTED INTERVIEW RESULTS
    # ========================================================

    unchanged_unaffected = 0
    changed_unaffected = 0
    unaffected_unscheduled = 0

    for interview in unaffected:

        interview_id = interview[
            "interview_id"
        ]

        # Interview disappeared from replanned schedule
        if interview_id not in replanned_by_id:

            unaffected_unscheduled += 1

            continue

        new_interview = replanned_by_id[
            interview_id
        ]

        # Check whether everything stayed the same
        same_start = (
            interview.get("start_time")
            == new_interview.get("start_time")
        )

        same_end = (
            interview.get("end_time")
            == new_interview.get("end_time")
        )

        same_room = (
            interview.get("room_id")
            == new_interview.get("room_id")
        )

        same_panel = (
            interview.get("panel_id")
            == new_interview.get("panel_id")
        )

        if (
            same_start
            and same_end
            and same_room
            and same_panel
        ):

            unchanged_unaffected += 1

        else:

            changed_unaffected += 1

    # ========================================================
    # SCHEDULE PRESERVATION RATE
    #
    # This measures the percentage of unaffected interviews
    # that remained completely unchanged.
    # ========================================================

    total_unaffected = len(
        unaffected
    )

    if total_unaffected > 0:

        preservation_rate = (
            unchanged_unaffected
            / total_unaffected
            * 100
        )

    else:

        preservation_rate = 0

    # ========================================================
    # TIME MOVEMENT ANALYSIS
    # ========================================================

    moved_interviews = []

    for item in rescheduled:

        interview_id = item[
            "interview_id"
        ]

        if (
            interview_id
            not in baseline_by_id
        ):

            continue

        old_item = baseline_by_id[
            interview_id
        ]

        new_item = replanned_by_id.get(
            interview_id
        )

        if new_item is None:
            continue

        old_start = time_to_minutes(
            old_item["start_time"]
        )

        new_start = time_to_minutes(
            new_item["start_time"]
        )

        movement = abs(
            new_start
            - old_start
        )

        moved_interviews.append(
            movement
        )

    if moved_interviews:

        average_movement = (
            sum(moved_interviews)
            / len(moved_interviews)
        )

        maximum_movement = max(
            moved_interviews
        )

    else:

        average_movement = 0
        maximum_movement = 0

    # ========================================================
    # PRINT REPORT
    # ========================================================

    print("=" * 70)
    print("MINIMAL CHANGE EVALUATION")
    print("=" * 70)

    # --------------------------------------------------------
    # BASELINE
    # --------------------------------------------------------

    print()
    print("BASELINE")
    print("-" * 70)

    print(
        "Scheduled interviews:",
        baseline_count
    )

    # --------------------------------------------------------
    # REPLANNED
    # --------------------------------------------------------

    print()
    print("REPLANNED")
    print("-" * 70)

    print(
        "Scheduled interviews:",
        replanned_count
    )

    print(
        "Unscheduled interviews:",
        unscheduled_count
    )

    print(
        "Rescheduled interviews:",
        len(rescheduled)
    )

    # --------------------------------------------------------
    # DISRUPTION
    # --------------------------------------------------------

    print()
    print("DISRUPTION IMPACT")
    print("-" * 70)

    print(
        "Affected C04 interviews:",
        len(affected)
    )

    print(
        "Affected interviews rescheduled:",
        affected_rescheduled
    )

    print(
        "Affected interviews unchanged:",
        affected_unchanged
    )

    print(
        "Affected interviews unscheduled:",
        affected_unscheduled
    )

    # --------------------------------------------------------
    # MINIMAL CHANGE
    # --------------------------------------------------------

    print()
    print("MINIMAL CHANGE")
    print("-" * 70)

    print(
        "Unaffected interviews:",
        total_unaffected
    )

    print(
        "Unaffected interviews unchanged:",
        unchanged_unaffected
    )

    print(
        "Unaffected interviews moved:",
        changed_unaffected
    )

    print(
        "Unaffected interviews unscheduled:",
        unaffected_unscheduled
    )

    print(
        f"Schedule preservation rate: "
        f"{preservation_rate:.2f}%"
    )

    # --------------------------------------------------------
    # MOVEMENT
    # --------------------------------------------------------

    print()
    print("TIME MOVEMENT")
    print("-" * 70)

    print(
        "Interviews with movement:",
        len(moved_interviews)
    )

    print(
        f"Average movement: "
        f"{average_movement:.2f} minutes"
    )

    print(
        "Maximum movement:",
        f"{maximum_movement} minutes"
    )

    # --------------------------------------------------------
    # CHANGE FILE
    # --------------------------------------------------------

    print()
    print("CHANGE REPORT")
    print("-" * 70)

    print(
        "Rescheduled changes:",
        len(rescheduled)
    )

    print(
        "Unscheduled changes:",
        len(unscheduled_changes)
    )

    print(
        "Total changes:",
        len(changes)
    )

    # --------------------------------------------------------
    # FINAL
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("EVALUATION COMPLETE")
    print("=" * 70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()