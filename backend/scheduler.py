"""
Mirai Labs - Placement Week Scheduler
======================================

Baseline scheduling engine using OR-Tools CP-SAT.

The solver handles:

1. Student interview conflicts
2. Room capacity
3. Company panel capacity
4. Company operating slots
5. Company arrival times
6. Placement days
7. Interview durations

After OR-Tools determines the timing, actual room IDs
are assigned using a deterministic room allocator.

Unscheduled interviews are retained separately.
"""

import json
from pathlib import Path
from collections import defaultdict

from ortools.sat.python import cp_model


                                                              
               
                                                              

DATA_DIR = (
    Path(__file__).resolve().parent.parent / "data"
)

OUTPUT_FILE = DATA_DIR / "schedule.json"

UNSCHEDULED_FILE = DATA_DIR / "unscheduled.json"

DAY_START_MINUTE = 9 * 60

DAY_END_MINUTE = 17 * 60

SLOT_SIZE = 15

ROOM_CAPACITY = 20


                                                              
              
                                                              

def load_json(filename):

    file_path = DATA_DIR / filename

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def save_json(filename, data):

    file_path = DATA_DIR / filename

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=2
        )

    return file_path


                                                              
              
                                                              

def time_to_minutes(value):

    hours, minutes = map(
        int,
        value.split(":")
    )

    return hours * 60 + minutes


def minutes_to_time(minutes):

    hours = minutes // 60

    mins = minutes % 60

    return f"{hours:02d}:{mins:02d}"


                                                              
                   
                                                              

def create_interviews(
    students,
    companies
):

    company_lookup = {
        company["company_id"]: company
        for company in companies
    }

    interviews = []

    interview_number = 1

    for student in students:

        for company_id in student[
            "shortlisted_companies"
        ]:

            company = company_lookup.get(
                company_id
            )

            if company is None:
                continue

            interviews.append({

                "interview_id":
                    f"I{interview_number:04d}",

                "student_id":
                    student["student_id"],

                "company_id":
                    company_id,

                "duration":
                    company[
                        "interview_duration_minutes"
                    ],

                "day":
                    company["placement_day"],

                "slot_start":
                    company["slot"]["start_time"],

                "slot_end":
                    company["slot"]["end_time"],

                "arrival_time":
                    company["arrival_time"],

                "priority":
                    company["priority_tier"],
            })

            interview_number += 1

    return interviews


                                                              
                 
                                                              

def priority_weight(interview):

    if interview["priority"] == "Tier 1":
        return 100

    if interview["priority"] == "Tier 2":
        return 60

    return 30


                                                              
                
                                                              

def create_schedule(
    interviews,
    companies,
    rooms,
    panels
):
    """
    Uses CP-SAT to determine which interviews can be
    scheduled and at what times.

    Rooms are represented as a cumulative capacity of 20.

    Panels are represented as cumulative capacity equal
    to the number of panels belonging to each company.
    """

    model = cp_model.CpModel()

    company_lookup = {
        company["company_id"]: company
        for company in companies
    }

                                                              
                             
                                                              

    interviews_by_day = defaultdict(list)

    for interview in interviews:

        interviews_by_day[
            interview["day"]
        ].append(interview)

                                                              
               
                                                              

    scheduled_vars = {}

    start_vars = {}

    end_vars = {}

    student_intervals = defaultdict(list)

    room_intervals = defaultdict(list)

    company_intervals = defaultdict(list)

                                                              
                      
                                                              

    for interview in interviews:

        interview_id = interview[
            "interview_id"
        ]

        student_id = interview[
            "student_id"
        ]

        company_id = interview[
            "company_id"
        ]

        duration = interview[
            "duration"
        ]

        company = company_lookup[
            company_id
        ]

                                                              
                              
                                                              

        company_start = max(
            time_to_minutes(
                company["slot"]["start_time"]
            ),
            time_to_minutes(
                company["arrival_time"]
            )
        )

        company_end = time_to_minutes(
            company["slot"]["end_time"]
        )

        earliest_slot = (
            company_start
            - DAY_START_MINUTE
        ) // SLOT_SIZE

        latest_slot = (
            company_end
            - DAY_START_MINUTE
            - duration
        ) // SLOT_SIZE

                                                              
                                                      
                            
                                                              

        if latest_slot < earliest_slot:

            continue

                                                              
                                      
                                                              

        scheduled = model.NewBoolVar(
            f"scheduled_{interview_id}"
        )

        scheduled_vars[
            interview_id
        ] = scheduled

                                                              
                                                       
                                                              

        start_slot = model.NewIntVar(
            earliest_slot,
            latest_slot,
            f"start_{interview_id}"
        )

        start_vars[
            interview_id
        ] = start_slot

        start_time = (
            DAY_START_MINUTE
            + start_slot * SLOT_SIZE
        )

        end_time = (
            start_time
            + duration
        )

        end_vars[
            interview_id
        ] = end_time

                                                              
                          
                                                              

        student_interval = (
            model.NewOptionalIntervalVar(
                start_time,
                duration,
                end_time,
                scheduled,
                f"student_interval_{interview_id}"
            )
        )

        student_intervals[
            (
                student_id,
                interview["day"]
            )
        ].append(
            student_interval
        )

                                                              
                                
                                                              

        room_interval = (
            model.NewOptionalIntervalVar(
                start_time,
                duration,
                end_time,
                scheduled,
                f"room_interval_{interview_id}"
            )
        )

        room_intervals[
            interview["day"]
        ].append(
            room_interval
        )

                                                              
                                
                                                              

        company_interval = (
            model.NewOptionalIntervalVar(
                start_time,
                duration,
                end_time,
                scheduled,
                f"company_interval_{interview_id}"
            )
        )

        company_intervals[
            (
                interview["day"],
                company_id
            )
        ].append(
            company_interval
        )

                                                              
                        
                                                              

    for intervals in student_intervals.values():

        model.AddNoOverlap(
            intervals
        )

                                                              
                              
     
                                         
                                                              

    for day, intervals in room_intervals.items():

        model.AddCumulative(
            intervals,
            [1] * len(intervals),
            ROOM_CAPACITY
        )

                                                              
                               
     
                                                          
                       
                                                              

    company_panel_count = defaultdict(int)

    for panel in panels:

        company_panel_count[
            panel["company_id"]
        ] += 1

    for (
        day_company,
        intervals
    ) in company_intervals.items():

        day, company_id = day_company

        capacity = company_panel_count[
            company_id
        ]

        model.AddCumulative(
            intervals,
            [1] * len(intervals),
            capacity
        )

                                                              
               
                                                              

    objective_terms = []

    for interview in interviews:

        interview_id = interview[
            "interview_id"
        ]

        if interview_id not in scheduled_vars:
            continue

        weight = priority_weight(
            interview
        )

                                                    
                                   
        objective_terms.append(
            weight
            * scheduled_vars[
                interview_id
            ]
        )

    model.Maximize(
        sum(objective_terms)
    )

                                                              
           
                                                              

    print()
    print(
        "Running OR-Tools CP-SAT..."
    )

    solver = cp_model.CpSolver()

    solver.parameters.max_time_in_seconds = 90

    solver.parameters.num_search_workers = 8

    solver.parameters.random_seed = 42

    status = solver.Solve(
        model
    )

    print(
        "Solver status:",
        solver.StatusName(status)
    )

    if status not in (
        cp_model.OPTIMAL,
        cp_model.FEASIBLE
    ):

        return [], interviews

                                                              
                              
                                                              

    timed_schedule = []

    scheduled_ids = set()

    for interview in interviews:

        interview_id = interview[
            "interview_id"
        ]

        if interview_id not in scheduled_vars:
            continue

        if solver.Value(
            scheduled_vars[
                interview_id
            ]
        ) != 1:

            continue

        start_slot = solver.Value(
            start_vars[
                interview_id
            ]
        )

        start_minutes = (
            DAY_START_MINUTE
            + start_slot * SLOT_SIZE
        )

        end_minutes = (
            start_minutes
            + interview["duration"]
        )

        timed_schedule.append({

            "interview_id":
                interview_id,

            "student_id":
                interview["student_id"],

            "company_id":
                interview["company_id"],

            "day":
                interview["day"],

            "start_minutes":
                start_minutes,

            "end_minutes":
                end_minutes,

            "duration_minutes":
                interview["duration"],

            "priority":
                interview["priority"],
        })

        scheduled_ids.add(
            interview_id
        )

                                                              
                     
                                                              

    room_ids = [
        room["room_id"]
        for room in rooms
    ]

                                                     
    room_bookings = {
        room_id: defaultdict(list)
        for room_id in room_ids
    }

                                      
    timed_schedule.sort(
        key=lambda item: (
            item["day"],
            item["start_minutes"],
            -item["duration_minutes"]
        )
    )

    final_schedule = []

    for interview in timed_schedule:

        assigned_room = None

        for room_id in room_ids:

            bookings = room_bookings[
                room_id
            ][
                interview["day"]
            ]

            conflict = False

            for booking in bookings:

                overlaps = (
                    interview["start_minutes"]
                    < booking["end_minutes"]
                    and
                    booking["start_minutes"]
                    < interview["end_minutes"]
                )

                if overlaps:

                    conflict = True
                    break

            if not conflict:

                assigned_room = room_id
                break

                                                          
                                         
        if assigned_room is None:
            continue

        room_bookings[
            assigned_room
        ][
            interview["day"]
        ].append({

            "start_minutes":
                interview["start_minutes"],

            "end_minutes":
                interview["end_minutes"],
        })

        final_schedule.append({

            "interview_id":
                interview["interview_id"],

            "student_id":
                interview["student_id"],

            "company_id":
                interview["company_id"],

            "day":
                interview["day"],

            "start_time":
                minutes_to_time(
                    interview["start_minutes"]
                ),

            "end_time":
                minutes_to_time(
                    interview["end_minutes"]
                ),

            "room_id":
                assigned_room,

            "duration_minutes":
                interview["duration_minutes"],

            "priority":
                interview["priority"],
        })

                                                              
                      
                                                              

    panel_ids_by_company = defaultdict(list)

    for panel in panels:

        panel_ids_by_company[
            panel["company_id"]
        ].append(
            panel["panel_id"]
        )

    panel_bookings = {
        panel_id: defaultdict(list)
        for panel_ids in
        panel_ids_by_company.values()
        for panel_id in panel_ids
    }

    final_schedule.sort(
        key=lambda item: (
            item["day"],
            item["start_time"]
        )
    )

    cleaned_schedule = []

    for interview in final_schedule:

        company_id = interview[
            "company_id"
        ]

        possible_panels = (
            panel_ids_by_company[
                company_id
            ]
        )

        assigned_panel = None

        start_minutes = time_to_minutes(
            interview["start_time"]
        )

        end_minutes = time_to_minutes(
            interview["end_time"]
        )

        for panel_id in possible_panels:

            bookings = panel_bookings[
                panel_id
            ][
                interview["day"]
            ]

            conflict = False

            for booking in bookings:

                overlaps = (
                    start_minutes
                    < booking["end_minutes"]
                    and
                    booking["start_minutes"]
                    < end_minutes
                )

                if overlaps:

                    conflict = True
                    break

            if not conflict:

                assigned_panel = panel_id
                break

        if assigned_panel is None:
            continue

        panel_bookings[
            assigned_panel
        ][
            interview["day"]
        ].append({

            "start_minutes":
                start_minutes,

            "end_minutes":
                end_minutes,
        })

        interview["panel_id"] = assigned_panel

        cleaned_schedule.append(
            interview
        )

                                                              
                            
                                                              

    scheduled_ids = {
        item["interview_id"]
        for item in cleaned_schedule
    }

    unscheduled = []

    for interview in interviews:

        if interview["interview_id"] in scheduled_ids:
            continue

        unscheduled.append({

            "interview_id":
                interview["interview_id"],

            "student_id":
                interview["student_id"],

            "company_id":
                interview["company_id"],

            "day":
                interview["day"],

            "duration_minutes":
                interview["duration"],

            "priority":
                interview["priority"],

            "reason":
                "Capacity or scheduling conflict",
        })

    return cleaned_schedule, unscheduled


                                                              
               
                                                              

def print_summary(
    schedule,
    unscheduled,
    total
):

    print()
    print("=" * 70)
    print("SCHEDULE SUMMARY")
    print("=" * 70)

    print(
        f"Total interviews:     {total}"
    )

    print(
        f"Scheduled interviews: {len(schedule)}"
    )

    print(
        f"Unscheduled interviews: "
        f"{len(unscheduled)}"
    )

    if total:

        percentage = (
            len(schedule)
            / total
            * 100
        )

        print(
            f"Scheduled percentage:  "
            f"{percentage:.2f}%"
        )

    print("=" * 70)

                                                              
                      
                                                              

    counts = defaultdict(int)

    for interview in schedule:

        counts[
            interview["day"]
        ] += 1

    print()
    print("DAY-WISE SCHEDULE")

    for day in [
        "Day 1",
        "Day 2",
        "Day 3",
        "Day 4"
    ]:

        print(
            f"{day}: "
            f"{counts[day]} interviews"
        )


                                                              
      
                                                              

def main():

    print("=" * 70)
    print("MIRAI LABS - PLACEMENT WEEK SCHEDULER")
    print("=" * 70)

    print()
    print("Loading data...")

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

    print(
        f"Students:  {len(students)}"
    )

    print(
        f"Companies: {len(companies)}"
    )

    print(
        f"Rooms:     {len(rooms)}"
    )

    print(
        f"Panels:    {len(panels)}"
    )

    print()
    print("Creating interview tasks...")

    interviews = create_interviews(
        students,
        companies
    )

    print(
        f"Total interviews: "
        f"{len(interviews)}"
    )

    schedule, unscheduled = (
        create_schedule(
            interviews,
            companies,
            rooms,
            panels
        )
    )

                                                              
                  
                                                              

    save_json(
        "schedule.json",
        schedule
    )

    save_json(
        "unscheduled.json",
        unscheduled
    )

    print()
    print(
        "Schedule saved to:",
        OUTPUT_FILE
    )

    print(
        "Unscheduled saved to:",
        UNSCHEDULED_FILE
    )

    print_summary(
        schedule,
        unscheduled,
        len(interviews)
    )

    print()
    print("=" * 70)
    print("SCHEDULER COMPLETE")
    print("=" * 70)


                                                              
             
                                                              

if __name__ == "__main__":
    main()