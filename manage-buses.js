
// =====================================
// NAMMA BUS - BUS MANAGEMENT
// File: frontend/assets/js/manage-buses.js
// =====================================

const API_URL = "http://127.0.0.1:5000/api";

const addBusForm = document.getElementById("addBusForm");
const busTableBody = document.getElementById("busTableBody");
const busMessage = document.getElementById("busMessage");
const logoutButton = document.getElementById("logoutButton");

// =====================================
// DISPLAY MESSAGE
// =====================================

function showMessage(message, success = true) {

    busMessage.textContent = message;

    busMessage.style.color = success ? "green" : "red";

}

// =====================================
// LOAD REGISTERED BUSES
// =====================================

async function loadBuses() {

    try {

        const response = await fetch(`${API_URL}/admin/buses`, {
            method: "GET",
            credentials: "include"
        });

        if (response.status === 401 || response.status === 403) {
            window.location.href = "../login.html";
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load buses.");
        }

        const buses = Array.isArray(data) ? data : data.buses || [];

        busTableBody.innerHTML = "";

        if (buses.length === 0) {

            busTableBody.innerHTML = `
                <tr>
                    <td colspan="6">No buses registered yet.</td>
                </tr>
            `;

            return;
        }

        buses.forEach((bus, index) => {

            const row = document.createElement("tr");

            const values = [
                index + 1,
                bus.bus_number,
                bus.bus_name,
                bus.registration_number,
                bus.bus_type
            ];

            values.forEach(value => {

                const cell = document.createElement("td");

                cell.textContent = value ?? "-";

                row.appendChild(cell);

            });

            const actionCell = document.createElement("td");

            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", () => {
                deleteBus(bus.id);
            });

            actionCell.appendChild(deleteButton);

            row.appendChild(actionCell);

            busTableBody.appendChild(row);

        });

    } catch (error) {

        console.error("Load Buses Error:", error);

        busTableBody.innerHTML = `
            <tr>
                <td colspan="6">Unable to load buses.</td>
            </tr>
        `;

    }

}

// =====================================
// ADD NEW BUS
// =====================================

addBusForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const busData = {

        bus_number: document.getElementById("busNumber").value.trim(),

        bus_name: document.getElementById("busName").value.trim(),

        registration_number: document.getElementById("registrationNumber").value.trim(),

        bus_type: document.getElementById("busType").value

    };

    try {

        const response = await fetch(`${API_URL}/admin/add-bus`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "include",

            body: JSON.stringify(busData)

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to add bus.");
        }

        showMessage("Bus added successfully!");

        addBusForm.reset();

        loadBuses();

    } catch (error) {

        console.error("Add Bus Error:", error);

        showMessage(error.message, false);

    }

});

// =====================================
// DELETE BUS
// =====================================

async function deleteBus(busId) {

    if (!busId) {
        alert("Bus ID is missing.");
        return;
    }

    const confirmDelete = confirm(
        "Are you sure you want to delete this bus?"
    );

    if (!confirmDelete) {
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/admin/delete-bus/${encodeURIComponent(busId)}`,
            {
                method: "DELETE",
                credentials: "include"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to delete bus.");
        }

        showMessage("Bus deleted successfully!");

        loadBuses();

    } catch (error) {

        console.error("Delete Bus Error:", error);

        showMessage(error.message, false);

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

            alert("Unable to logout. Please try again.");

            console.error(error);

        }

    });

}

// =====================================
// INITIALIZE PAGE
// =====================================

document.addEventListener("DOMContentLoaded", function () {

    loadBuses();

});
