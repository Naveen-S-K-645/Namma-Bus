
// =====================================
// NAMMA BUS - ROUTE MANAGEMENT
// File: frontend/assets/js/manage-routes.js
// =====================================

const API_URL = "http://127.0.0.1:5000/api";

const addRouteForm = document.getElementById("addRouteForm");
const routeTableBody = document.getElementById("routeTableBody");
const routeMessage = document.getElementById("routeMessage");
const logoutButton = document.getElementById("logoutButton");

// =====================================
// DISPLAY MESSAGE
// =====================================

function showRouteMessage(message, success = true) {

    routeMessage.textContent = message;

    routeMessage.style.color = success ? "green" : "red";

}

// =====================================
// LOAD REGISTERED ROUTES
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

        routeTableBody.innerHTML = "";

        if (routes.length === 0) {

            routeTableBody.innerHTML = `
                <tr>
                    <td colspan="6">No routes registered yet.</td>
                </tr>
            `;

            return;
        }

        routes.forEach((route, index) => {

            const row = document.createElement("tr");

            const values = [
                index + 1,
                route.route_number,
                route.route_name,
                route.start_point,
                route.end_point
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
                deleteRoute(route.id);
            });

            actionCell.appendChild(deleteButton);

            row.appendChild(actionCell);

            routeTableBody.appendChild(row);

        });

    } catch (error) {

        console.error("Load Routes Error:", error);

        routeTableBody.innerHTML = `
            <tr>
                <td colspan="6">Unable to load routes.</td>
            </tr>
        `;

    }

}

// =====================================
// ADD NEW ROUTE
// =====================================

addRouteForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const routeData = {

        route_number: document.getElementById("routeNumber").value.trim(),

        route_name: document.getElementById("routeName").value.trim(),

        start_point: document.getElementById("startPoint").value.trim(),

        end_point: document.getElementById("endPoint").value.trim(),

        description: document.getElementById("routeDescription").value.trim()

    };

    try {

        const response = await fetch(`${API_URL}/admin/add-route`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "include",

            body: JSON.stringify(routeData)

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to add route.");
        }

        showRouteMessage("Route added successfully!");

        addRouteForm.reset();

        loadRoutes();

    } catch (error) {

        console.error("Add Route Error:", error);

        showRouteMessage(error.message, false);

    }

});

// =====================================
// DELETE ROUTE
// =====================================

async function deleteRoute(routeId) {

    if (!routeId) {
        alert("Route ID is missing.");
        return;
    }

    const confirmDelete = confirm(
        "Are you sure you want to delete this route?"
    );

    if (!confirmDelete) {
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/admin/delete-route/${encodeURIComponent(routeId)}`,
            {
                method: "DELETE",
                credentials: "include"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to delete route.");
        }

        showRouteMessage("Route deleted successfully!");

        loadRoutes();

    } catch (error) {

        console.error("Delete Route Error:", error);

        showRouteMessage(error.message, false);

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

});
