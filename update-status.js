
// NAMMA BUS - Conductor Journey Status

const API_BASE_URL = "http://127.0.0.1:5000/api";

const statusForm = document.getElementById("statusForm");
const assignedBus = document.getElementById("assignedBus");
const journeyStatus = document.getElementById("journeyStatus");
const updateButton = document.getElementById("updateStatusButton");
const statusMessage = document.getElementById("statusMessage");
const latestStatus = document.getElementById("latestStatus");
const latestUpdated = document.getElementById("latestUpdated");
const logoutButton = document.getElementById("logoutButton");

function showMessage(message, color) {
    statusMessage.textContent = message;
    statusMessage.style.color = color;
}

// Verify login and load the assigned bus.
async function loadAssignedBus() {
    updateButton.disabled = true;

    try {
        const response = await fetch(
            `${API_BASE_URL}/conductor/my-bus`,
            { credentials: "include" }
        );

        if (response.status === 401 || response.status === 403) {
            window.location.href = "../login.html?role=conductor";
            return;
        }

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Unable to load bus.");
        }

        if (!result.bus) {
            assignedBus.value = "No bus assigned";
            showMessage("Ask the admin to assign a bus.", "red");
            return;
        }

        assignedBus.value = result.bus.bus_number || "Assigned bus";
        updateButton.disabled = false;
        showMessage("Select the current journey status.", "blue");

    } catch (error) {
        assignedBus.value = "Unable to load";
        showMessage("Cannot load bus. Check the Flask server.", "red");
    }
}

// Submit the selected journey status.
statusForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const status = journeyStatus.value;

    if (!status || updateButton.disabled) {
        return;
    }

    updateButton.disabled = true;
    updateButton.textContent = "Updating...";

    try {
        const response = await fetch(
            `${API_BASE_URL}/conductor/update-status`,
            {
                method: "POST",
                credentials: "include",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ status: status })
            }
        );

        if (response.status === 401 || response.status === 403) {
            window.location.href = "../login.html?role=conductor";
            return;
        }

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Status update failed.");
        }

        latestStatus.textContent = status;
        latestUpdated.textContent = new Date().toLocaleString();
        journeyStatus.value = "";

        showMessage("Journey status updated successfully!", "green");

    } catch (error) {
        showMessage(error.message, "red");

    } finally {
        updateButton.disabled = false;
        updateButton.textContent = "Update Status";
    }
});

// Log out the conductor.
logoutButton.addEventListener("click", async function () {
    try {
        const response = await fetch(
            `${API_BASE_URL}/auth/logout`,
            {
                method: "POST",
                credentials: "include"
            }
        );

        if (!response.ok) {
            throw new Error("Unable to logout.");
        }

        window.location.href = "../login.html?role=conductor";

    } catch (error) {
        showMessage("Logout failed. Check the server.", "red");
    }
});

loadAssignedBus();
