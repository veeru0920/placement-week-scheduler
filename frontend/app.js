// ============================================================
// API CONFIGURATION
// ============================================================

const API_BASE = "http://127.0.0.1:8000";


// ============================================================
// GLOBAL DATA
// ============================================================

let scheduleData = [];
let changesData = [];


// ============================================================
// API HELPER
// ============================================================

async function fetchAPI(endpoint) {

    const response = await fetch(
        `${API_BASE}${endpoint}`
    );

    if (!response.ok) {

        throw new Error(
            `API request failed: ${endpoint}`
        );

    }

    return await response.json();
}


// ============================================================
// LOAD DASHBOARD
// ============================================================

async function loadDashboard() {

    try {

        // Load all required data
        const [
            students,
            companies,
            summary,
            schedule,
            changes
        ] = await Promise.all([

            fetchAPI("/students"),

            fetchAPI("/companies"),

            fetchAPI("/summary"),

            fetchAPI("/replanned-schedule"),

            fetchAPI("/changes")

        ]);


        // Store globally
        scheduleData = schedule;
        changesData = changes;


        // Update KPI cards
        updateKPIs(
            students,
            companies,
            summary
        );


        // Display schedule
        renderSchedule(
            scheduleData
        );


        // Display changes
        renderChanges(
            changesData
        );


    } catch (error) {

        console.error(
            "Dashboard loading error:",
            error
        );

        showError();

    }

}


// ============================================================
// UPDATE KPI CARDS
// ============================================================

function updateKPIs(
    students,
    companies,
    summary
) {

    document.getElementById(
        "studentsCount"
    ).textContent = students.length;


    document.getElementById(
        "companiesCount"
    ).textContent = companies.length;


    document.getElementById(
        "scheduledCount"
    ).textContent =
        summary.baseline_scheduled;


    document.getElementById(
        "replannedCount"
    ).textContent =
        summary.replanned_scheduled;


    document.getElementById(
        "changesCount"
    ).textContent =
        summary.total_changes;


    document.getElementById(
        "rescheduledCount"
    ).textContent =
        summary.rescheduled;


    document.getElementById(
        "unscheduledCount"
    ).textContent =
        summary.unscheduled;


    document.getElementById(
        "preservationRate"
    ).textContent =
        `${summary.schedule_preservation_rate}%`;

}


// ============================================================
// RENDER SCHEDULE
// ============================================================

function renderSchedule(
    data
) {

    const table =
        document.getElementById(
            "scheduleTable"
        );


    if (!data || data.length === 0) {

        table.innerHTML = `
            <tr>
                <td colspan="7"
                    class="loading">
                    No schedule data available.
                </td>
            </tr>
        `;

        return;

    }


    const selectedDay =
        document.getElementById(
            "dayFilter"
        ).value;


    let filteredData = data;


    if (selectedDay !== "all") {

        filteredData =
            data.filter(
                interview =>
                    interview.day === selectedDay
            );

    }


    // Display first 100 records
    // to keep the dashboard fast.
    const displayData =
        filteredData.slice(0, 100);


    if (displayData.length === 0) {

        table.innerHTML = `
            <tr>
                <td colspan="7"
                    class="loading">
                    No interviews found for
                    ${selectedDay}.
                </td>
            </tr>
        `;

        return;

    }


    table.innerHTML =
        displayData.map(
            interview => `

        <tr>

            <td>
                <strong>
                    ${escapeHTML(
                        interview.interview_id
                    )}
                </strong>
            </td>

            <td>
                ${escapeHTML(
                    interview.student_id
                )}
            </td>

            <td>
                ${escapeHTML(
                    interview.company_id
                )}
            </td>

            <td>
                ${escapeHTML(
                    interview.day
                )}
            </td>

            <td>
                ${escapeHTML(
                    interview.start_time
                )}
                -
                ${escapeHTML(
                    interview.end_time
                )}
            </td>

            <td>
                ${escapeHTML(
                    interview.room_id
                )}
            </td>

            <td>
                ${escapeHTML(
                    interview.panel_id
                )}
            </td>

        </tr>

    `
        ).join("");

}


// ============================================================
// RENDER CHANGES
// ============================================================

function renderChanges(
    data
) {

    const table =
        document.getElementById(
            "changesTable"
        );


    if (!data || data.length === 0) {

        table.innerHTML = `
            <tr>
                <td colspan="5"
                    class="loading">
                    No changes recorded.
                </td>
            </tr>
        `;

        return;

    }


    // Show first 100 changes
    const displayData =
        data.slice(0, 100);


    table.innerHTML =
        displayData.map(
            change => {

                const changeType =
                    String(
                        change.change || ""
                    ).toUpperCase();


                let badgeClass =
                    "badge-normal";


                if (
                    changeType ===
                    "RESCHEDULED"
                ) {

                    badgeClass =
                        "badge-rescheduled";

                }


                if (
                    changeType ===
                    "UNSCHEDULED"
                ) {

                    badgeClass =
                        "badge-unscheduled";

                }


                return `

                    <tr>

                        <td>
                            <strong>
                                ${escapeHTML(
                                    change.interview_id
                                )}
                            </strong>
                        </td>

                        <td>
                            ${escapeHTML(
                                change.student_id
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                change.company_id
                            )}
                        </td>

                        <td>

                            <span class="badge
                                ${badgeClass}">

                                ${escapeHTML(
                                    changeType
                                )}

                            </span>

                        </td>

                        <td>
                            ${escapeHTML(
                                change.reason ||
                                "Schedule adjustment"
                            )}
                        </td>

                    </tr>

                `;

            }
        ).join("");

}


// ============================================================
// HTML SAFETY
// ============================================================

function escapeHTML(
    value
) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }


    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );

}


// ============================================================
// ERROR DISPLAY
// ============================================================

function showError() {

    const scheduleTable =
        document.getElementById(
            "scheduleTable"
        );


    const changesTable =
        document.getElementById(
            "changesTable"
        );


    scheduleTable.innerHTML = `

        <tr>

            <td colspan="7"
                class="error">

                Unable to load schedule.
                Make sure the FastAPI server
                is running.

            </td>

        </tr>

    `;


    changesTable.innerHTML = `

        <tr>

            <td colspan="5"
                class="error">

                Unable to load changes.
                Make sure the FastAPI server
                is running.

            </td>

        </tr>

    `;

}


// ============================================================
// DAY FILTER
// ============================================================

document
    .getElementById("dayFilter")
    .addEventListener(
        "change",
        function () {

            renderSchedule(
                scheduleData
            );

        }
    );


// ============================================================
// START APPLICATION
// ============================================================

loadDashboard();