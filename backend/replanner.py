"""
MIRAI LABS - MINIMAL CHANGE REPLANNER

Disruption scenario:
    C04 arrives 2 hours late.

Replanning goals:
    1. Schedule as many interviews as possible.
    2. Give priority to interviews affected by the disruption.
    3. Keep unaffected interviews at their original time whenever possible.
    4. Move the minimum number of interviews necessary.
    5. Respect student conflicts.
    6. Respect room capacity.
    7. Respect company panel capacity.
    8. Respect company operating windows and arrival times.

The CP-SAT model optimizes TIME.
Rooms and panels are assigned afterward while preferring
their original assignments.
"""

import json
from pathlib import Path
from collections import defaultdict

from ortools.sat.python import cp_model


                                                              
       
                                                              

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

SCHEDULE_FILE = DATA_DIR / "schedule.json"
COMPANIES_FILE = DATA_DIR / "companies.json"
ROOMS_FILE = DATA_DIR / "rooms.json"
PANELS_FILE = DATA_DIR / "panels.json"

REPLANNED_FILE = DATA_DIR / "replanned_schedule.json"
CHANGES_FILE = DATA_DIR / "changes.json"


                                                              
            
                                                              

DISRUPTED_COMPANY = "C04"
DELAY_MINUTES = 120

DAY_NAME = "Day 1"

DAY_START = 9 * 60
DAY_END = 17 * 60

SLOT_SIZE = 15


                                                              
              
                                                              

def load_json(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def save_json(path, data):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=2
        )


                                                              
              
                                                              

def time_to_minutes(value):

    hours, minutes = map(
        int,
        value.split(":")
    )

    return hours * 60 + minutes


def minutes_to_time(value):

    return (
        f"{value // 60:02d}:"
        f"{value % 60:02d}"
    )


                                                              
            
                                                              

def update_company_arrival(companies):

    updated = []

    old_arrival = None
    new_arrival = None

    for company in companies:

        item = dict(company)

        if (
            item["company_id"]
            == DISRUPTED_COMPANY
        ):

            old_arrival = time_to_minutes(
                item["arrival_time"]
            )

            new_arrival = (
                old_arrival
                + DELAY_MINUTES
            )

            item["arrival_time"] = (
                minutes_to_time(
                    new_arrival
                )
            )

        updated.append(item)

    return (
        updated,
        old_arrival,
        new_arrival
    )


                                                              
                          
                                                              

def find_affected_interviews(
    schedule,
    new_arrival
):

    affected = []

    for interview in schedule:

        if interview["day"] != DAY_NAME:
            continue

        if (
            interview["company_id"]
            != DISRUPTED_COMPANY
        ):
            continue

        start = time_to_minutes(
            interview["start_time"]
        )

        if start < new_arrival:

            affected.append(
                interview
            )

    return affected


                                                              
                   
                                                              

def solve_replanning(
    schedule,
    companies,
    panels,
    affected_ids
):

    model = cp_model.CpModel()

    company_lookup = {
        company["company_id"]: company
        for company in companies
    }

    panel_capacity = defaultdict(int)

    for panel in panels:

        panel_capacity[
            panel["company_id"]
        ] += 1

                                                              
                                                           
                                                
                                                              

    day1 = [
        interview
        for interview in schedule
        if interview["day"] == DAY_NAME
    ]

    scheduled_vars = {}
    start_vars = {}

    student_intervals = defaultdict(list)
    company_intervals = defaultdict(list)

    objective_terms = []

                                                              
                      
                                                              

    for interview in day1:

        iid = interview["interview_id"]

        company = company_lookup[
            interview["company_id"]
        ]

        duration = interview[
            "duration_minutes"
        ]

                                                              
                             
                                                              

        company_start = max(
            DAY_START,
            time_to_minutes(
                company["slot"]["start_time"]
            ),
            time_to_minutes(
                company["arrival_time"]
            )
        )

        company_end = min(
            DAY_END,
            time_to_minutes(
                company["slot"]["end_time"]
            )
        )

        latest_start = (
            company_end
            - duration
        )

        if latest_start < company_start:

            continue

        first_slot = (
            company_start - DAY_START
        ) // SLOT_SIZE

        last_slot = (
            latest_start - DAY_START
        ) // SLOT_SIZE

        scheduled = model.NewBoolVar(
            f"scheduled_{iid}"
        )

        start_slot = model.NewIntVar(
            first_slot,
            last_slot,
            f"start_{iid}"
        )

        scheduled_vars[iid] = scheduled
        start_vars[iid] = start_slot

        start_expr = (
            DAY_START
            + start_slot * SLOT_SIZE
        )

        end_expr = (
            start_expr
            + duration
        )

        interval = (
            model.NewOptionalIntervalVar(
                start_expr,
                duration,
                end_expr,
                scheduled,
                f"interval_{iid}"
            )
        )

                                                              
                            
                                                              

        student_intervals[
            interview["student_id"]
        ].append(interval)

                                                              
                                
                                                              

        company_intervals[
            interview["company_id"]
        ].append(interval)

                                                              
                   
                                                              

                                                              
                           
                                       
                                                              

        if iid in affected_ids:

            objective_terms.append(
                1_000_000_000 * scheduled
            )

        else:

                                                             
            objective_terms.append(
                1_000_000 * scheduled
            )

                                                              
                             
                                                              

        original_start = time_to_minutes(
            interview["start_time"]
        )

        original_slot = (
            original_start - DAY_START
        ) // SLOT_SIZE

        same_time = model.NewBoolVar(
            f"same_time_{iid}"
        )

        model.Add(
            start_slot == original_slot
        ).OnlyEnforceIf(
            same_time
        )

        model.Add(
            start_slot != original_slot
        ).OnlyEnforceIf(
            same_time.Not()
        )

        model.Add(
            same_time <= scheduled
        )

                                                            
        objective_terms.append(
            10_000 * same_time
        )

                                                  
                                
        if iid not in affected_ids:

            objective_terms.append(
                50_000 * same_time
            )

                                                              
                        
                                                              

    for intervals in student_intervals.values():

        model.AddNoOverlap(
            intervals
        )

                                                              
                   
     
                                                    
                                                        
                                                              

    all_intervals = []

    for intervals in student_intervals.values():

        all_intervals.extend(intervals)

    model.AddCumulative(
        all_intervals,
        [1] * len(all_intervals),
        20
    )

                                                              
                    
                                                              

    for company_id, intervals in (
        company_intervals.items()
    ):

        capacity = panel_capacity[
            company_id
        ]

        model.AddCumulative(
            intervals,
            [1] * len(intervals),
            capacity
        )

                                                              
           
                                                              

    model.Maximize(
        sum(objective_terms)
    )

    print()
    print(
        "Solving disruption-aware CP-SAT model..."
    )

    solver = cp_model.CpSolver()

    solver.parameters.max_time_in_seconds = 120

    solver.parameters.num_search_workers = 8

    solver.parameters.random_seed = 42

    status = solver.Solve(model)

    print(
        "Solver status:",
        solver.StatusName(status)
    )

    if status not in (
        cp_model.OPTIMAL,
        cp_model.FEASIBLE
    ):

        return None

                                                              
                   
                                                              

    result = []

    for interview in day1:

        iid = interview["interview_id"]

        if iid not in scheduled_vars:

            continue

        if solver.Value(
            scheduled_vars[iid]
        ) != 1:

            continue

        start_slot = solver.Value(
            start_vars[iid]
        )

        start = (
            DAY_START
            + start_slot * SLOT_SIZE
        )

        end = (
            start
            + interview[
                "duration_minutes"
            ]
        )

        item = dict(interview)

        item["start_time"] = (
            minutes_to_time(start)
        )

        item["end_time"] = (
            minutes_to_time(end)
        )

        result.append(item)

                                                              
                                          
                                                              

    for interview in schedule:

        if interview["day"] != DAY_NAME:

            result.append(
                dict(interview)
            )

    return result


                                                              
                     
                                                              

def assign_resources(
    schedule,
    rooms,
    panels
):

    room_ids = [
        room["room_id"]
        for room in rooms
    ]

    panels_by_company = defaultdict(list)

    for panel in panels:

        panels_by_company[
            panel["company_id"]
        ].append(
            panel["panel_id"]
        )

    room_bookings = defaultdict(list)

    panel_bookings = defaultdict(list)

                                                              
                                         
                                                              

    schedule.sort(
        key=lambda item: (
            item["day"],
            time_to_minutes(
                item["start_time"]
            ),
            item["interview_id"]
        )
    )

                                                              
                     
                                                              

    for interview in schedule:

        day = interview["day"]

        start = time_to_minutes(
            interview["start_time"]
        )

        end = time_to_minutes(
            interview["end_time"]
        )

        preferred = interview.get(
            "room_id"
        )

        candidates = []

        if preferred in room_ids:

            candidates.append(
                preferred
            )

        candidates.extend(
            room
            for room in room_ids
            if room != preferred
        )

        assigned = None

        for room_id in candidates:

            conflict = False

            for booking in room_bookings[
                (day, room_id)
            ]:

                if (
                    start < booking["end"]
                    and
                    booking["start"] < end
                ):

                    conflict = True
                    break

            if not conflict:

                assigned = room_id
                break

        if assigned is None:

            return None

        interview["room_id"] = assigned

        room_bookings[
            (day, assigned)
        ].append({

            "start": start,
            "end": end

        })

                                                              
                      
                                                              

    for interview in schedule:

        company_id = interview[
            "company_id"
        ]

        available_panels = (
            panels_by_company[
                company_id
            ]
        )

        preferred = interview.get(
            "panel_id"
        )

        candidates = []

        if preferred in available_panels:

            candidates.append(
                preferred
            )

        candidates.extend(
            panel
            for panel in available_panels
            if panel != preferred
        )

        start = time_to_minutes(
            interview["start_time"]
        )

        end = time_to_minutes(
            interview["end_time"]
        )

        assigned = None

        for panel_id in candidates:

            conflict = False

            for booking in panel_bookings[
                (interview["day"], panel_id)
            ]:

                if (
                    start < booking["end"]
                    and
                    booking["start"] < end
                ):

                    conflict = True
                    break

            if not conflict:

                assigned = panel_id
                break

        if assigned is None:

            return None

        interview["panel_id"] = assigned

        panel_bookings[
            (interview["day"], assigned)
        ].append({

            "start": start,
            "end": end

        })

    return schedule


                                                              
               
                                                              

def build_change_report(
    original,
    replanned,
    affected_ids
):

    old = {
        item["interview_id"]: item
        for item in original
    }

    new = {
        item["interview_id"]: item
        for item in replanned
    }

    changes = []

    for iid, old_item in old.items():

        if iid not in new:

            changes.append({

                "interview_id": iid,

                "student_id":
                    old_item["student_id"],

                "company_id":
                    old_item["company_id"],

                "affected_by_disruption":
                    iid in affected_ids,

                "change":
                    "UNSCHEDULED",

                "old_start":
                    old_item["start_time"],

                "old_end":
                    old_item["end_time"],

                "reason":
                    "Could not fit within constraints"

            })

            continue

        new_item = new[iid]

        changed_fields = []

        for field in [
            "start_time",
            "end_time",
            "room_id",
            "panel_id"
        ]:

            if (
                old_item.get(field)
                != new_item.get(field)
            ):

                changed_fields.append(
                    field
                )

        if changed_fields:

            changes.append({

                "interview_id": iid,

                "student_id":
                    old_item["student_id"],

                "company_id":
                    old_item["company_id"],

                "affected_by_disruption":
                    iid in affected_ids,

                "change":
                    "RESCHEDULED",

                "changed_fields":
                    changed_fields,

                "old_start":
                    old_item["start_time"],

                "old_end":
                    old_item["end_time"],

                "new_start":
                    new_item["start_time"],

                "new_end":
                    new_item["end_time"],

                "old_room":
                    old_item.get("room_id"),

                "new_room":
                    new_item.get("room_id"),

                "old_panel":
                    old_item.get("panel_id"),

                "new_panel":
                    new_item.get("panel_id")

            })

    return changes


                                                              
      
                                                              

def main():

    print("=" * 70)
    print("MIRAI LABS - MINIMAL CHANGE REPLANNER")
    print("=" * 70)

                                                              
          
                                                              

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
        "Baseline scheduled interviews:",
        len(schedule)
    )

                                                              
                      
                                                              

    (
        updated_companies,
        old_arrival,
        new_arrival
    ) = update_company_arrival(
        companies
    )

    print()
    print(
        "DISRUPTION"
    )

    print(
        f"Company: {DISRUPTED_COMPANY}"
    )

    print(
        f"Old arrival: "
        f"{minutes_to_time(old_arrival)}"
    )

    print(
        f"New arrival: "
        f"{minutes_to_time(new_arrival)}"
    )

                                                              
                              
                                                              

    affected = find_affected_interviews(
        schedule,
        new_arrival
    )

    affected_ids = {
        item["interview_id"]
        for item in affected
    }

    print()
    print(
        "Affected C04 interviews:",
        len(affected)
    )

                                                              
              
                                                              

    replanned = solve_replanning(
        schedule,
        updated_companies,
        panels,
        affected_ids
    )

    if replanned is None:

        print()
        print(
            "No feasible replanned schedule."
        )

        return

                                                              
                              
                                                              

    replanned = assign_resources(
        replanned,
        rooms,
        panels
    )

    if replanned is None:

        print()
        print(
            "Resource assignment failed."
        )

        return

                                                              
                   
                                                              

    changes = build_change_report(
        schedule,
        replanned,
        affected_ids
    )

                                                              
                
                                                              

    original_ids = {
        item["interview_id"]
        for item in schedule
    }

    new_ids = {
        item["interview_id"]
        for item in replanned
    }

    unscheduled = (
        original_ids - new_ids
    )

    rescheduled = [
        change
        for change in changes
        if change["change"]
        == "RESCHEDULED"
    ]

    affected_rescheduled = [
        change
        for change in rescheduled
        if change[
            "affected_by_disruption"
        ]
    ]

    unaffected_rescheduled = [
        change
        for change in rescheduled
        if not change[
            "affected_by_disruption"
        ]
    ]

                                                              
          
                                                              

    save_json(
        REPLANNED_FILE,
        replanned
    )

    save_json(
        CHANGES_FILE,
        changes
    )

                                                              
                  
                                                              

    print()
    print("=" * 70)
    print("REPLANNING SUMMARY")
    print("=" * 70)

    print(
        f"Original scheduled:       {len(schedule)}"
    )

    print(
        f"New scheduled:            {len(replanned)}"
    )

    print(
        f"Unscheduled:              {len(unscheduled)}"
    )

    print(
        f"Total rescheduled:        {len(rescheduled)}"
    )

    print(
        f"Affected C04 moved:       "
        f"{len(affected_rescheduled)}"
    )

    print(
        f"Other interviews moved:   "
        f"{len(unaffected_rescheduled)}"
    )

    print(
        f"Total changes:            "
        f"{len(changes)}"
    )

    print()
    print(
        "Saved:"
    )

    print(
        "  data/replanned_schedule.json"
    )

    print(
        "  data/changes.json"
    )

    print()
    print("=" * 70)
    print("REPLANNING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":

    main()