"""
Placement Week Scheduler - Report Generator
============================================

Generates useful statistics from the baseline schedule.

Reports:
- Overall scheduling performance
- Day-wise scheduling
- Company-wise scheduling
- Tier-wise scheduling
- Room utilization
- Panel utilization
"""

import json
from pathlib import Path
from collections import Counter, defaultdict


                                                              
       
                                                              

ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data"


                                                              
           
                                                              

def load_json(filename):

    with open(
        DATA_DIR / filename,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


                                                              
             
                                                              

def time_to_minutes(value):

    hours, minutes = map(
        int,
        value.split(":")
    )

    return hours * 60 + minutes


                                                              
             
                                                              

def generate_report():

    students = load_json(
        "students.json"
    )

    companies = load_json(
        "companies.json"
    )

    rooms = load_json(
        "rooms.json"
    )

    panels = load_json(
        "panels.json"
    )

    schedule = load_json(
        "schedule.json"
    )

    unscheduled = load_json(
        "unscheduled.json"
    )

                                                              
             
                                                              

    company_lookup = {
        company["company_id"]: company
        for company in companies
    }

                                                              
             
                                                              

    total_interviews = (
        len(schedule)
        + len(unscheduled)
    )

    scheduled_count = len(schedule)

    unscheduled_count = len(
        unscheduled
    )

    percentage = (
        scheduled_count
        / total_interviews
        * 100
        if total_interviews
        else 0
    )

    print()
    print("=" * 70)
    print("PLACEMENT WEEK SCHEDULE REPORT")
    print("=" * 70)

    print()
    print("OVERALL PERFORMANCE")
    print("-" * 70)

    print(
        f"Students:             {len(students)}"
    )

    print(
        f"Companies:            {len(companies)}"
    )

    print(
        f"Rooms:                {len(rooms)}"
    )

    print(
        f"Panels:               {len(panels)}"
    )

    print(
        f"Total interviews:     {total_interviews}"
    )

    print(
        f"Scheduled interviews: {scheduled_count}"
    )

    print(
        f"Unscheduled:          {unscheduled_count}"
    )

    print(
        f"Schedule rate:        {percentage:.2f}%"
    )

                                                              
              
                                                              

    print()
    print("DAY-WISE PERFORMANCE")
    print("-" * 70)

    scheduled_by_day = Counter(
        item["day"]
        for item in schedule
    )

    total_by_day = Counter(
        item["day"]
        for item in schedule
    )

    for item in unscheduled:

        total_by_day[
            item["day"]
        ] += 1

    for day in [
        "Day 1",
        "Day 2",
        "Day 3",
        "Day 4"
    ]:

        scheduled = scheduled_by_day[
            day
        ]

        total = total_by_day[
            day
        ]

        rate = (
            scheduled / total * 100
            if total
            else 0
        )

        print(
            f"{day:<10}"
            f" Total: {total:<5}"
            f" Scheduled: {scheduled:<5}"
            f" Rate: {rate:.2f}%"
        )

                                                              
                  
                                                              

    print()
    print("COMPANY-WISE PERFORMANCE")
    print("-" * 70)

    company_total = Counter()

    company_scheduled = Counter()

    for item in schedule:

        company_id = item[
            "company_id"
        ]

        company_total[
            company_id
        ] += 1

        company_scheduled[
            company_id
        ] += 1

    for item in unscheduled:

        company_id = item[
            "company_id"
        ]

        company_total[
            company_id
        ] += 1

    print(
        f"{'Company':<10}"
        f"{'Tier':<10}"
        f"{'Total':<10}"
        f"{'Scheduled':<12}"
        f"{'Rate':<10}"
    )

    print("-" * 52)

    for company in companies:

        company_id = company[
            "company_id"
        ]

        total = company_total[
            company_id
        ]

        scheduled = company_scheduled[
            company_id
        ]

        rate = (
            scheduled / total * 100
            if total
            else 0
        )

        print(
            f"{company_id:<10}"
            f"{company['priority_tier']:<10}"
            f"{total:<10}"
            f"{scheduled:<12}"
            f"{rate:.2f}%"
        )

                                                              
               
                                                              

    print()
    print("TIER-WISE PERFORMANCE")
    print("-" * 70)

    tier_total = Counter()

    tier_scheduled = Counter()

    for company_id, total in (
        company_total.items()
    ):

        tier = company_lookup[
            company_id
        ]["priority_tier"]

        tier_total[
            tier
        ] += total

    for company_id, scheduled in (
        company_scheduled.items()
    ):

        tier = company_lookup[
            company_id
        ]["priority_tier"]

        tier_scheduled[
            tier
        ] += scheduled

    for tier in [
        "Tier 1",
        "Tier 2",
        "Tier 3"
    ]:

        total = tier_total[
            tier
        ]

        scheduled = tier_scheduled[
            tier
        ]

        rate = (
            scheduled / total * 100
            if total
            else 0
        )

        print(
            f"{tier:<10}"
            f" Total: {total:<6}"
            f" Scheduled: {scheduled:<6}"
            f" Rate: {rate:.2f}%"
        )

                                                              
                      
                                                              

    print()
    print("ROOM UTILIZATION")
    print("-" * 70)

    room_minutes = Counter()

    for item in schedule:

        start = time_to_minutes(
            item["start_time"]
        )

        end = time_to_minutes(
            item["end_time"]
        )

        duration = end - start

        room_minutes[
            item["room_id"]
        ] += duration

    available_minutes_per_room = (
        8 * 60 * 4
    )

    for room in rooms:

        room_id = room[
            "room_id"
        ]

        used = room_minutes[
            room_id
        ]

        utilization = (
            used
            / available_minutes_per_room
            * 100
        )

        print(
            f"{room_id:<8}"
            f" Used: {used:<5} minutes"
            f" Utilization: {utilization:.2f}%"
        )

                                                              
                       
                                                              

    print()
    print("PANEL UTILIZATION")
    print("-" * 70)

    panel_minutes = Counter()

    for item in schedule:

        panel_id = item[
            "panel_id"
        ]

        start = time_to_minutes(
            item["start_time"]
        )

        end = time_to_minutes(
            item["end_time"]
        )

        panel_minutes[
            panel_id
        ] += end - start

    available_panel_minutes = (
        8 * 60
    )

    utilization_values = []

    for panel in panels:

        panel_id = panel[
            "panel_id"
        ]

        used = panel_minutes[
            panel_id
        ]

        utilization = (
            used
            / available_panel_minutes
            * 100
        )

        utilization_values.append(
            utilization
        )

    if utilization_values:

        average_panel_utilization = (
            sum(utilization_values)
            / len(utilization_values)
        )

    else:

        average_panel_utilization = 0

    print(
        f"Average panel utilization: "
        f"{average_panel_utilization:.2f}%"
    )

                                                              
                         
                                                              

    print()
    print("UNSCHEDULED INTERVIEW SUMMARY")
    print("-" * 70)

    unscheduled_by_day = Counter(
        item["day"]
        for item in unscheduled
    )

    for day in [
        "Day 1",
        "Day 2",
        "Day 3",
        "Day 4"
    ]:

        print(
            f"{day:<10}"
            f"{unscheduled_by_day[day]}"
            f" unscheduled"
        )

                                                              
              
                                                              

    print()
    print("=" * 70)
    print("REPORT COMPLETE")
    print("=" * 70)


                                                              
             
                                                              

if __name__ == "__main__":

    generate_report()