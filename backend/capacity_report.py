import json
from pathlib import Path
from collections import defaultdict


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name):
    with open(DATA / name, "r", encoding="utf-8") as f:
        return json.load(f)


def minutes(value):
    h, m = map(int, value.split(":"))
    return h * 60 + m


def main():

    schedule = load("schedule.json")
    rooms = load("rooms.json")
    companies = load("companies.json")

    day1 = [
        x for x in schedule
        if x["day"] == "Day 1"
    ]

    print("=" * 70)
    print("DAY 1 CAPACITY REPORT")
    print("=" * 70)

                                                              
                             
                                                              

    total_minutes = sum(
        x["duration_minutes"]
        for x in day1
    )

    room_count = len(rooms)

    available_room_minutes = (
        room_count * 8 * 60
    )

    utilization = (
        total_minutes
        / available_room_minutes
        * 100
    )

    print()
    print(
        "Day 1 scheduled interviews:",
        len(day1)
    )

    print(
        "Total interview minutes:",
        total_minutes
    )

    print(
        "Room count:",
        room_count
    )

    print(
        "Theoretical room capacity:",
        available_room_minutes,
        "minutes"
    )

    print(
        f"Overall room utilization: "
        f"{utilization:.2f}%"
    )

                                                              
                       
                                                              

    company_lookup = {
        c["company_id"]: c
        for c in companies
    }

    company_stats = defaultdict(
        lambda: {
            "count": 0,
            "minutes": 0
        }
    )

    for item in day1:

        cid = item["company_id"]

        company_stats[cid]["count"] += 1

        company_stats[cid]["minutes"] += (
            item["duration_minutes"]
        )

    print()
    print("=" * 70)
    print("DAY 1 COMPANY LOAD")
    print("=" * 70)

    rows = []

    for cid, stats in company_stats.items():

        company = company_lookup[cid]

        rows.append(
            (
                cid,
                company["priority_tier"],
                stats["count"],
                stats["minutes"]
            )
        )

    rows.sort(
        key=lambda x: x[3],
        reverse=True
    )

    print(
        f"{'Company':<10}"
        f"{'Tier':<10}"
        f"{'Interviews':<12}"
        f"{'Minutes':<10}"
    )

    print("-" * 45)

    for row in rows:

        print(
            f"{row[0]:<10}"
            f"{row[1]:<10}"
            f"{row[2]:<12}"
            f"{row[3]:<10}"
        )

                                                              
                     
                                                              

    c04 = [
        x for x in day1
        if x["company_id"] == "C04"
    ]

    c04_minutes = sum(
        x["duration_minutes"]
        for x in c04
    )

    print()
    print("=" * 70)
    print("C04 REQUIREMENT")
    print("=" * 70)

    print(
        "C04 scheduled interviews:",
        len(c04)
    )

    print(
        "C04 interview minutes:",
        c04_minutes
    )

    print(
        "C04 panels:",
        company_lookup["C04"]["number_of_panels"]
    )

    print(
        "C04 operating window:",
        company_lookup["C04"]["slot"]
    )

    print()
    print("=" * 70)
    print("INTERPRETATION")
    print("=" * 70)

    if total_minutes > available_room_minutes:

        print(
            "❌ Day 1 exceeds theoretical room capacity."
        )

        print(
            "The baseline itself requires more room"
        )

        print(
            "minutes than the available room capacity."
        )

    elif utilization >= 95:

        print(
            "⚠️ Day 1 is extremely close to room capacity."
        )

        print(
            "A disruption will require moving or"
        )

        print(
            "dropping existing interviews."
        )

    else:

        print(
            "✅ Day 1 has theoretical spare capacity."
        )

        print(
            "The bottleneck is caused by the timing"
        )

        print(
            "distribution rather than total capacity."
        )


if __name__ == "__main__":
    main()