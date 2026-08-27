# Placement Week Scheduler

An intelligent placement week scheduling and disruption replanning system designed to generate, validate, and evaluate interview schedules while minimizing disruption when changes occur.

## Overview

The Placement Week Scheduler manages interview scheduling for placement activities involving:

- Students
- Recruiting companies
- Interview rooms
- Interview panels
- Interview time slots
- Company-specific scheduling constraints
- Disruption and schedule changes

The system provides both a Python backend API and a web-based dashboard for viewing the generated and replanned schedules.

## Key Features

### Scheduling

- Generates a placement interview schedule.
- Assigns students to companies, time slots, rooms, and panels.
- Handles multiple placement days.
- Supports different interview durations and scheduling constraints.

### Disruption Replanning

The system can replan an existing schedule when a disruption occurs.

It tracks:

- Rescheduled interviews
- Unscheduled interviews
- Interviews affected by the disruption
- Interviews that remain unchanged
- Interviews that are moved
- Overall schedule preservation

### Schedule Validation

The validation module checks the generated schedule for:

- Student conflicts
- Room conflicts
- Panel conflicts
- Invalid company days
- Invalid company slots
- Invalid company arrival times
- Invalid rooms
- Invalid panels

### Evaluation

The project includes evaluation scripts to measure the impact of replanning.

Current evaluation results:

| Metric | Result |
|---|---:|
| Baseline scheduled interviews | 763 |
| Replanned scheduled interviews | 746 |
| Rescheduled interviews | 48 |
| Unscheduled interviews | 17 |
| Total changes | 65 |
| Schedule preservation rate | 97.77% |

The validation tests currently report:

- Student conflicts: 0
- Room conflicts: 0
- Panel conflicts: 0
- Other errors: 0

## Project Structure

```text
placement-week-scheduler/
│
├── backend/
│   ├── api.py
│   ├── capacity_report.py
│   ├── data_generator.py
│   ├── diagnose_replan.py
│   ├── evaluate.py
│   ├── replanner.py
│   ├── report.py
│   └── scheduler.py
│
├── data/
│   ├── changes.json
│   ├── companies.json
│   ├── panels.json
│   ├── replanned_schedule.json
│   ├── rooms.json
│   ├── schedule.json
│   ├── students.json
│   └── unscheduled.json
│
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── style.css
│
├── tests/
│   └── validate_schedule.py
│
├── .gitignore
└── README.md