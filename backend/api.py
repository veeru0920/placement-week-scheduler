from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import json


                                                              
             
                                                              

app = FastAPI(
    title="Mirai Labs Placement Scheduler",
    description=(
        "Placement week scheduling and disruption "
        "replanning API"
    ),
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

                                                              
       
                                                              

ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data"


                                                              
             
                                                              

def load_json(filename):

    path = DATA_DIR / filename

    if not path.exists():

        raise HTTPException(
            status_code=404,
            detail=f"{filename} not found"
        )

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


                                                              
      
                                                              

@app.get("/")
def root():

    return {
        "application":
            "Mirai Labs Placement Scheduler",

        "status":
            "running",

        "version":
            "1.0.0"
    }


                                                              
              
                                                              

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


                                                              
          
                                                              

@app.get("/students")
def get_students():

    return load_json(
        "students.json"
    )


@app.get("/students/{student_id}")
def get_student(student_id: str):

    students = load_json(
        "students.json"
    )

    for student in students:

        if student["student_id"] == student_id:

            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


                                                              
           
                                                              

@app.get("/companies")
def get_companies():

    return load_json(
        "companies.json"
    )


@app.get("/companies/{company_id}")
def get_company(company_id: str):

    companies = load_json(
        "companies.json"
    )

    for company in companies:

        if company["company_id"] == company_id:

            return company

    raise HTTPException(
        status_code=404,
        detail="Company not found"
    )


                                                              
       
                                                              

@app.get("/rooms")
def get_rooms():

    return load_json(
        "rooms.json"
    )


                                                              
        
                                                              

@app.get("/panels")
def get_panels():

    return load_json(
        "panels.json"
    )


                                                              
                   
                                                              

@app.get("/schedule")
def get_schedule():

    return load_json(
        "schedule.json"
    )


                                                              
                    
                                                              

@app.get("/replanned-schedule")
def get_replanned_schedule():

    return load_json(
        "replanned_schedule.json"
    )


                                                              
         
                                                              

@app.get("/changes")
def get_changes():

    return load_json(
        "changes.json"
    )


                                                              
             
                                                              

@app.get("/unscheduled")
def get_unscheduled():

    return load_json(
        "unscheduled.json"
    )


                                                              
                   
                                                              

@app.get("/summary")
def get_summary():

    schedule = load_json(
        "schedule.json"
    )

    replanned = load_json(
        "replanned_schedule.json"
    )

    changes = load_json(
        "changes.json"
    )

    rescheduled = [
        item
        for item in changes
        if item.get("change")
        == "RESCHEDULED"
    ]

    unscheduled = [
        item
        for item in changes
        if item.get("change")
        == "UNSCHEDULED"
    ]

    preservation_rate = 0

    if len(schedule) > 0:

        preservation_rate = round(
            (
                len(schedule)
                - len(unscheduled)
            )
            / len(schedule)
            * 100,
            2
        )

    return {

        "baseline_scheduled":
            len(schedule),

        "replanned_scheduled":
            len(replanned),

        "rescheduled":
            len(rescheduled),

        "unscheduled":
            len(unscheduled),

        "total_changes":
            len(changes),

        "schedule_preservation_rate":
            preservation_rate

    }