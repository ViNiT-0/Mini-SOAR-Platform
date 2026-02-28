/* ==============================
   INCIDENT DATA STORE
============================== */
let incidentsData = [];


/* ==============================
   WEBSOCKET CONNECTION
============================== */
const socket = new WebSocket("ws://localhost:8000/ws");

socket.onmessage = function(event) {
    const updatedIncident = JSON.parse(event.data);

    const index = incidentsData.findIndex(i => i.id === updatedIncident.id);

    if (index !== -1) {
        incidentsData[index] = updatedIncident;
    } else {
        incidentsData.push(updatedIncident);
    }

    applyFilters();
};


/* ==============================
   LOAD INCIDENTS
============================== */
async function loadIncidents() {
    try {
        const response = await fetch("http://localhost:8000/incidents");
        incidentsData = await response.json();
        applyFilters();
    } catch (error) {
        console.error("Failed to load incidents:", error);
    }
}


/* ==============================
   RENDER INCIDENT TABLE
============================== */
function renderTable(data) {

    const table = document.getElementById("incidentBody");
    table.innerHTML = "";

    data.forEach((incident) => {

        let severity = getSeverityFromRisk(incident.risk_score);

        const row = `
            <tr>
                <td>${incident.time}</td>
                <td>${incident.raw_log}</td>
                <td>${incident.risk_score}</td>

                <td class="${severity.toLowerCase()}">
                    ${severity}
                </td>

                <td>
                    <select onchange="updateStatus('${incident.id}', this.value)">
                        <option value="Created" ${incident.status === "Created" ? "selected" : ""}>Created</option>
                        <option value="Investigating" ${incident.status === "Investigating" ? "selected" : ""}>Investigating</option>
                        <option value="Closed" ${incident.status === "Closed" ? "selected" : ""}>Closed</option>
                    </select>
                </td>
            </tr>
        `;

        table.insertAdjacentHTML("beforeend", row);
    });
}


/* ==============================
   UPDATE SUMMARY
============================== */
function updateSummary(data) {

    document.getElementById("totalCount").innerText = data.length;

    const high = data.filter(i => i.risk_score >= 75).length;
    document.getElementById("highCount").innerText = high;

    const open = data.filter(i =>
        i.status === "Created" || i.status === "Investigating"
    ).length;

    document.getElementById("openCount").innerText = open;
}


/* ==============================
   UPDATE STATUS
============================== */
async function updateStatus(id, status) {

    try {
        await fetch("http://localhost:8000/update-status", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id, status })
        });

    } catch (error) {
        console.error("Failed to update status:", error);
    }
}


/* ==============================
   FILTERING
============================== */
function applyFilters() {

    let filtered = incidentsData;

    const searchValue =
        document.getElementById("searchIP").value.toLowerCase();

    const severityValue =
        document.getElementById("severityFilter").value;

    if (searchValue !== "") {
        filtered = filtered.filter(i =>
            i.raw_log.toLowerCase().includes(searchValue)
        );
    }

    if (severityValue !== "All") {
        filtered = filtered.filter(i =>
            getSeverityFromRisk(i.risk_score) === severityValue
        );
    }

    renderTable(filtered);
    updateSummary(filtered);
}


/* ==============================
   SEVERITY FROM RISK
============================== */
function getSeverityFromRisk(score) {
    if (score >= 75) return "High";
    if (score >= 40) return "Medium";
    return "Low";
}


/* ==============================
   SUBMIT LOG
============================== */
async function submitLog() {
    const log = document.getElementById("logInput").value;

    await fetch("http://localhost:8000/incident", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ raw_log: log })
    });

    document.getElementById("logInput").value = "";
}


/* ==============================
   INITIAL LOAD
============================== */
loadIncidents();
