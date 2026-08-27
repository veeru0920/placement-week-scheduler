"""
Mirai Labs - Placement Week Scheduler
======================================

Version 2 - Realistic Placement Dataset Generator

Generates:
    - 800 students
    - 35 companies
    - 20 interview rooms
    - Company panels
    - CGPA cutoffs
    - Branch eligibility
    - Interview durations
    - Priority tiers
    - 4 placement days
    - Company operating slots
    - Company arrival times
    - Realistic student shortlists

The generated JSON files are saved inside /data.
"""

import json
import random
from pathlib import Path
from faker import Faker


# ============================================================
# 1. CONFIGURATION
# ============================================================

SEED = 42

NUM_STUDENTS = 800
NUM_COMPANIES = 35
NUM_ROOMS = 20
NUM_DAYS = 4

DAY_START = "09:00"
DAY_END = "17:00"

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data"


# ============================================================
# 2. RANDOM DATA SETUP
# ============================================================

random.seed(SEED)

fake = Faker("en_IN")
fake.seed_instance(SEED)


# ============================================================
# 3. CONSTANTS
# ============================================================

BRANCHES = [
    "CSE",
    "ISE",
    "ECE",
    "EEE",
    "ME",
    "CIVIL",
]

INTERVIEW_DURATIONS = [30, 45, 60]

PLACEMENT_DAYS = [
    "Day 1",
    "Day 2",
    "Day 3",
    "Day 4",
]


# ============================================================
# 4. COMPANY PROFILE
# ============================================================

def get_company_profile(company_number):
    """
    Creates realistic characteristics for a company.

    Tier 1:
        Large/mass recruiters.
        More panels.
        Lower CGPA cutoff.
        More students shortlisted.

    Tier 2:
        Medium-sized recruiters.

    Tier 3:
        Smaller/selective recruiters.
    """

    if company_number <= 10:
        tier = "Tier 1"

        cgpa_cutoff = round(
            random.uniform(6.0, 7.5),
            2
        )

        interview_duration = random.choice(
            [30, 30, 45]
        )

        panels = random.randint(3, 6)

        shortlist_probability = random.uniform(
            0.55,
            0.85
        )

    elif company_number <= 25:
        tier = "Tier 2"

        cgpa_cutoff = round(
            random.uniform(6.8, 8.0),
            2
        )

        interview_duration = random.choice(
            [30, 45, 60]
        )

        panels = random.randint(2, 4)

        shortlist_probability = random.uniform(
            0.30,
            0.55
        )

    else:
        tier = "Tier 3"

        cgpa_cutoff = round(
            random.uniform(7.5, 8.8),
            2
        )

        interview_duration = random.choice(
            [45, 60]
        )

        panels = random.randint(1, 3)

        shortlist_probability = random.uniform(
            0.15,
            0.35
        )

    return {
        "priority_tier": tier,
        "cgpa_cutoff": cgpa_cutoff,
        "interview_duration_minutes": interview_duration,
        "number_of_panels": panels,
        "shortlist_probability": shortlist_probability,
    }


# ============================================================
# 5. GENERATE STUDENTS
# ============================================================

def generate_students():
    """
    Generates 800 realistic students.

    CGPA distribution is weighted so that:
        - Most students are in the middle range.
        - Some students have very high CGPA.
        - Some students have lower CGPA.
    """

    students = []

    for i in range(1, NUM_STUDENTS + 1):

        # Weighted CGPA generation.
        cgpa = random.triangular(
            6.0,
            10.0,
            7.8
        )

        student = {
            "student_id": f"S{i:03d}",
            "name": fake.name(),
            "branch": random.choice(BRANCHES),
            "cgpa": round(cgpa, 2),
            "shortlisted_companies": [],
        }

        students.append(student)

    return students


# ============================================================
# 6. GENERATE COMPANIES
# ============================================================

def generate_companies():
    """
    Generates 35 companies.

    Companies are distributed across 4 placement days.

    Tier 1 companies are concentrated toward Day 1 because
    the assignment describes Day 1 companies as mass recruiters.
    """

    companies = []

    for i in range(1, NUM_COMPANIES + 1):

        profile = get_company_profile(i)

        # Placement day distribution.
        if i <= 5:
            # Tier 1 / mass recruiters
            day = "Day 1"

        elif i <= 10:
            day = "Day 2"

        elif i <= 19:
            day = "Day 2"

        elif i <= 28:
            day = "Day 3"

        else:
            day = "Day 4"

        # Companies don't all start at exactly the same time.
        possible_start_times = [
            "09:00",
            "09:30",
            "10:00",
        ]

        start_time = random.choice(
            possible_start_times
        )

        # Simulate realistic arrival times.
        #
        # Most companies arrive on time.
        # Some companies arrive later, which will later
        # allow us to test the disruption/replanning system.

        arrival_options = [
            "09:00",
            "09:00",
            "09:00",
            "09:15",
            "09:30",
            "10:00",
        ]

        arrival_time = random.choice(
            arrival_options
        )

        # Select branches this company accepts.
        #
        # Some companies accept all branches.
        # Others are more selective.

        if profile["priority_tier"] == "Tier 1":

            eligible_branches = BRANCHES.copy()

        else:

            number_of_branches = random.randint(
                2,
                len(BRANCHES)
            )

            eligible_branches = random.sample(
                BRANCHES,
                number_of_branches
            )

        company = {
            "company_id": f"C{i:02d}",
            "name": fake.company(),
            "priority_tier": profile["priority_tier"],
            "cgpa_cutoff": profile["cgpa_cutoff"],
            "interview_duration_minutes": (
                profile["interview_duration_minutes"]
            ),
            "number_of_panels": profile["number_of_panels"],
            "eligible_branches": eligible_branches,
            "placement_day": day,
            "slot": {
                "start_time": start_time,
                "end_time": DAY_END,
            },
            "arrival_time": arrival_time,
            "shortlist_probability": (
                profile["shortlist_probability"]
            ),
        }

        companies.append(company)

    return companies


# ============================================================
# 7. GENERATE ROOMS
# ============================================================

def generate_rooms():

    rooms = []

    for i in range(1, NUM_ROOMS + 1):

        room = {
            "room_id": f"R{i:02d}",
            "name": f"Interview Room {i:02d}",
            "available": True,
        }

        rooms.append(room)

    return rooms


# ============================================================
# 8. GENERATE PANELS
# ============================================================

def generate_panels(companies):

    panels = []

    for company in companies:

        for panel_number in range(
            1,
            company["number_of_panels"] + 1
        ):

            panel = {
                "panel_id": (
                    f"P-{company['company_id']}-{panel_number}"
                ),
                "company_id": company["company_id"],
                "available": True,
            }

            panels.append(panel)

    return panels


# ============================================================
# 9. GENERATE REALISTIC SHORTLISTS
# ============================================================

# ============================================================
# 9. GENERATE REALISTIC SHORTLISTS
# ============================================================

def generate_shortlists(
    students,
    companies
):
    """
    Generates realistic student-company shortlists.

    Target:
        Approximately 1,500 - 2,000 total shortlists.

    Tier 1:
        Large recruiters.
        Roughly 90-130 students per company.

    Tier 2:
        Medium recruiters.
        Roughly 25-50 students per company.

    Tier 3:
        Selective recruiters.
        Roughly 10-25 students per company.

    Eligibility:
        - Student must satisfy CGPA cutoff.
        - Student branch must be accepted.

    Strong students receive a higher selection weight,
    making them more likely to appear on multiple lists.
    """

    # --------------------------------------------------------
    # Create a lookup so we can easily access students.
    # --------------------------------------------------------

    student_lookup = {
        student["student_id"]: student
        for student in students
    }

    # --------------------------------------------------------
    # Start with empty shortlists.
    # --------------------------------------------------------

    for student in students:
        student["shortlisted_companies"] = []

    # --------------------------------------------------------
    # Process each company independently.
    # --------------------------------------------------------

    for company in companies:

        company_id = company["company_id"]
        tier = company["priority_tier"]

        # ----------------------------------------------------
        # Decide how many students this company wants.
        # ----------------------------------------------------

        if tier == "Tier 1":

            target_count = random.randint(
                90,
                130
            )

        elif tier == "Tier 2":

            target_count = random.randint(
                25,
                50
            )

        else:

            target_count = random.randint(
                10,
                25
            )

        # ----------------------------------------------------
        # Find students who are actually eligible.
        # ----------------------------------------------------

        eligible_students = []

        for student in students:

            cgpa_ok = (
                student["cgpa"]
                >= company["cgpa_cutoff"]
            )

            branch_ok = (
                student["branch"]
                in company["eligible_branches"]
            )

            if cgpa_ok and branch_ok:
                eligible_students.append(student)

        # ----------------------------------------------------
        # If there are fewer eligible students than the
        # target, use all eligible students.
        # ----------------------------------------------------

        target_count = min(
            target_count,
            len(eligible_students)
        )

        if target_count == 0:
            continue

        # ----------------------------------------------------
        # Create weighted selection.
        #
        # Higher-CGPA students have a higher probability
        # of being selected.
        # ----------------------------------------------------

        weighted_students = []

        for student in eligible_students:

            cgpa = student["cgpa"]

            if cgpa >= 9.0:
                weight = 5.0

            elif cgpa >= 8.5:
                weight = 3.5

            elif cgpa >= 8.0:
                weight = 2.5

            elif cgpa >= 7.5:
                weight = 1.5

            else:
                weight = 1.0

            weighted_students.append(
                (
                    student,
                    weight
                )
            )

        # ----------------------------------------------------
        # Weighted sampling without replacement.
        #
        # We repeatedly select one student based on weight,
        # then remove that student from the pool.
        # ----------------------------------------------------

        selected_students = []

        available_students = (
            weighted_students.copy()
        )

        for _ in range(target_count):

            if not available_students:
                break

            total_weight = sum(
                weight
                for _, weight
                in available_students
            )

            random_value = random.uniform(
                0,
                total_weight
            )

            cumulative_weight = 0

            selected_index = 0

            for index, (
                student,
                weight
            ) in enumerate(
                available_students
            ):

                cumulative_weight += weight

                if random_value <= cumulative_weight:

                    selected_index = index
                    break

            selected_student, _ = (
                available_students.pop(
                    selected_index
                )
            )

            selected_students.append(
                selected_student
            )

        # ----------------------------------------------------
        # Add company to each selected student's shortlist.
        # ----------------------------------------------------

        for student in selected_students:

            student[
                "shortlisted_companies"
            ].append(company_id)


# ============================================================
# 10. SAVE JSON
# ============================================================

def save_json(
    filename,
    data
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = OUTPUT_DIR / filename

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"Created: {file_path}"
    )


# ============================================================
# 11. PRINT COMPANY STATISTICS
# ============================================================

def print_company_statistics(
    students,
    companies
):

    print()
    print("=" * 70)
    print("COMPANY SHORTLIST STATISTICS")
    print("=" * 70)

    for company in companies:

        count = sum(
            1
            for student in students
            if company["company_id"]
            in student["shortlisted_companies"]
        )

        print(
            f"{company['company_id']} | "
            f"{company['priority_tier']:7} | "
            f"{company['placement_day']} | "
            f"Shortlisted: {count:3} | "
            f"Panels: {company['number_of_panels']} | "
            f"Duration: "
            f"{company['interview_duration_minutes']} min"
        )


# ============================================================
# 12. MAIN
# ============================================================

def main():

    print("=" * 70)
    print("MIRAI LABS - PLACEMENT WEEK DATASET GENERATOR")
    print("=" * 70)

    print()
    print("Generating students...")

    students = generate_students()

    print("Generating companies...")

    companies = generate_companies()

    print("Generating rooms...")

    rooms = generate_rooms()

    print("Generating panels...")

    panels = generate_panels(
        companies
    )

    print("Generating realistic shortlists...")

    generate_shortlists(
        students,
        companies
    )

    # Save all datasets.

    save_json(
        "students.json",
        students
    )

    save_json(
        "companies.json",
        companies
    )

    save_json(
        "rooms.json",
        rooms
    )

    save_json(
        "panels.json",
        panels
    )

    # Calculate statistics.

    total_shortlists = sum(
        len(student["shortlisted_companies"])
        for student in students
    )

    students_with_multiple_shortlists = sum(
        1
        for student in students
        if len(student["shortlisted_companies"]) >= 5
    )

    tier_1_companies = sum(
        1
        for company in companies
        if company["priority_tier"] == "Tier 1"
    )

    tier_2_companies = sum(
        1
        for company in companies
        if company["priority_tier"] == "Tier 2"
    )

    tier_3_companies = sum(
        1
        for company in companies
        if company["priority_tier"] == "Tier 3"
    )

    print()

    print("=" * 70)
    print("DATASET SUMMARY")
    print("=" * 70)

    print(
        f"Students:                         {len(students)}"
    )

    print(
        f"Companies:                        {len(companies)}"
    )

    print(
        f"Rooms:                            {len(rooms)}"
    )

    print(
        f"Panels:                           {len(panels)}"
    )

    print(
        f"Total student-company shortlists: {total_shortlists}"
    )

    print(
        f"Average shortlists per student:   "
        f"{total_shortlists / len(students):.2f}"
    )

    print(
        f"Students with 5+ shortlists:      "
        f"{students_with_multiple_shortlists}"
    )

    print()

    print(
        f"Tier 1 companies:                 {tier_1_companies}"
    )

    print(
        f"Tier 2 companies:                 {tier_2_companies}"
    )

    print(
        f"Tier 3 companies:                 {tier_3_companies}"
    )

    print()

    print_company_statistics(
        students,
        companies
    )

    print()

    print("=" * 70)
    print("DATASET GENERATION COMPLETE")
    print("=" * 70)


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()