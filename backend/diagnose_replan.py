import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name):
    with open(DATA / name, "r", encoding="utf-8") as f:
        return json.load(f)


def minutes(value):
    h, m = map(int, value.split(":"))
    return h * 60 + m


def overlaps(a_start, a_end, b_start, b_end):
    return a_start < b_end and b_start < a_end


def main():

    schedule = load("schedule.json")
    rooms = load("rooms.json")

    affected = [
        x for x in schedule
        if x["company_id"] == "C04"
        and minutes(x["start_time"]) < 11 * 60
    ]

    affected_ids = {
        x["interview_id"]
        for x in affected
    }

    fixed = [
        x for x in schedule
        if x["interview_id"] not in affected_ids
    ]

    print("=" * 70)
    print("ROOM CAPACITY DIAGNOSTIC")
    print("=" * 70)

    print()
    print("Affected C04 interviews:", len(affected))
    print("Rooms:", len(rooms))

    print()
    print(
        f"{'TIME':<15}"
        f"{'USED':<10}"
        f"{'FREE':<10}"
    )

    print("-" * 35)

    # Check every 30-minute slot after the new arrival.
    for start in range(
        11 * 60,
        17 * 60,
        30
    ):

        end = start + 30

        used_rooms = set()

        for interview in fixed:

            if interview["day"] != "Day 1":
                continue

            existing_start = minutes(
                interview["start_time"]
            )

            existing_end = minutes(
                interview["end_time"]
            )

            if overlaps(
                start,
                end,
                existing_start,
                existing_end
            ):

                used_rooms.add(
                    interview["room_id"]
                )

        used = len(used_rooms)
        free = len(rooms) - used

        print(
            f"{start // 60:02d}:{start % 60:02d}-"
            f"{end // 60:02d}:{end % 60:02d}"
            f"{used:>10}"
            f"{free:>10}"
        )


if __name__ == "__main__":
    main()