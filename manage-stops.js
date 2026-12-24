
// =====================================
// NAMMA BUS - STOP MANAGEMENT
// File: frontend/assets/js/manage-stops.js
// =====================================

const API_URL = "http://127.0.0.1:5000/api";

const addStopForm = document.getElementById("addStopForm");
const routeSelect = document.getElementById("routeSelect");
const stopTableBody = document.getElementById("stopTableBody");
const stopMessage = document.getElementById("stopMessage");
const logoutButton = document.getElementById("logoutButton");

// =====================================
// DISPLAY MESSAGE
// =====================================

function showStopMessage(message, success = true) {

    stopMessage.textContent = message;

    stopMessage.style.color = success ? "green" : "red";

}

// =====================================
// LOAD ROUTES INTO DROPDOWN
// =====================================

async function loadRoutes() {

    try {

        const response = await fetch(`${API_URL}/admin/routes`, {
            method: "GET",
            credentials: "include"
        });

        if (response.status === 401 || response.status === 403) {
            window.location.href = "../login.html";
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load routes.");
        }

        const routes = Array.isArray(data) ? data : data.routes || [];

        routeSelect.innerHTML = "";

        const defaultOption = document.createElement("option");
        defaultOption.value = "";
        defaultOption.textContent = "Select a Route";
        routeSelect.appendChild(defaultOption);

        routes.forEach(route => {

            const option = document.createElement("option");

            option.value = route.id;

            option.textContent =
                `${route.route_number} - ${route.route_name}`;

            routeSelect.appendChild(option);

        });

        if (routes.length === 0) {
            showStopMessage("Please add a route before adding stops.", false);
        }

    } catch (error) {

        console.error("Load Routes Error:", error);

        routeSelect.innerHTML = `
            <option value="">Unable to load routes</option>
        `;

    }

}

// =====================================
// LOAD REGISTERED STOPS
// =====================================

async function loadStops() {

    try {

        const response = await fetch(`${API_URL}/admin/stops`, {
            method: "GET",
            credentials: "include"
        });

        if (response.status === 401 || response.status === 403) {
            window.location.href = "../login.html";
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load stops.");
        }

        const stops = Array.isArray(data) ? data : data.stops || [];

        stopTableBody.innerHTML = "";

        if (stops.length === 0) {

            stopTableBody.innerHTML = `
                <tr>
                    <td colspan="6">No bus stops registered yet.</td>
                </tr>
            `;

            return;
        }

        stops.forEach((stop, index) => {

            const row = document.createElement("tr");

            const values = [
                index + 1,
                stop.route_name || stop.route_id,
                stop.stop_name,
                stop.location,
                stop.sequence_number
            ];

            values.forEach(value => {

                const cell = document.createElement("td");

                cell.textContent = value ?? "-";

                row.appendChild(cell);

            });

            const actionCell = document.createElement("td");

            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", function () {
                deleteStop(stop.id);
            });

            actionCell.appendChild(deleteButton);

            row.appendChild(actionCell);

            stopTableBody.appendChild(row);

        });

    } catch (error) {

        console.error("Load Stops Error:", error);

        stopTableBody.innerHTML = `
            <tr>
                <td colspan="6">Unable to load stops.</td>
            </tr>
        `;

    }

}

// =====================================
// ADD NEW BUS STOP
// =====================================

addStopForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const stopData = {

        route_id: routeSelect.value,

        stop_name: document.getElementById("stopName").value.trim(),

        location: document.getElementById("stopLocation").value.trim(),

        sequence_number: Number(
            document.getElementById("stopSequence").value
        )

    };

    if (!stopData.route_id) {
        showStopMessage("Please select a route.", false);
        return;
    }

    if (!Number.isInteger(stopData.sequence_number) ||
        stopData.sequence_number < 1) {

        showStopMessage("Enter a valid stop sequence number.", false);
        return;

    }

    try {

        const response = await fetch(`${API_URL}/admin/add-stop`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "include",

            body: JSON.stringify(stopData)

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to add stop.");
        }

        showStopMessage("Bus stop added successfully!");

        addStopForm.reset();

        loadStops();

    } catch (error) {

        console.error("Add Stop Error:", error);

        showStopMessage(error.message, false);

    }

});

// =====================================
// DELETE BUS STOP
// =====================================

async function deleteStop(stopId) {

    if (!stopId) {
        alert("Stop ID is missing.");
        return;
    }

    const confirmDelete = confirm(
        "Are you sure you want to delete this bus stop?"
    );

    if (!confirmDelete) {
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/admin/delete-stop/${encodeURIComponent(stopId)}`,
            {
                method: "DELETE",
                credentials: "include"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to delete stop.");
        }

        showStopMessage("Bus stop deleted successfully!");

        loadStops();

    } catch (error) {

        console.error("Delete Stop Error:", error);

        showStopMessage(error.message, false);

    }

}

// =====================================
// ADMIN LOGOUT
// =====================================

if (logoutButton) {

    logoutButton.addEventListener("click", async function () {

        if (!confirm("Are you sure you want to logout?")) {
            return;
        }

        try {

            const response = await fetch(`${API_URL}/logout`, {
                method: "POST",
                credentials: "include"
            });

            if (!response.ok) {
                throw new Error("Logout failed.");
            }

            window.location.href = "../login.html";

        } catch (error) {

            console.error("Logout Error:", error);

            alert("Unable to logout. Please try again.");

        }

    });

}

// =====================================
// INITIALIZE PAGE
// =====================================

document.addEventListener("DOMContentLoaded", function () {

    loadRoutes();

    loadStops();

});
