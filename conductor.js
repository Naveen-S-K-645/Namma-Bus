
// NAMMA BUS - Conductor Dashboard

const API_BASE_URL = "http://127.0.0.1:5000/api";

const conductorName = document.getElementById("conductorName");
const busNumber = document.getElementById("busNumber");
const busRoute =
    document.getElementById("busRoute") ||
    document.getElementById("routeName");
const latestStop =
    document.getElementById("latestStop") ||
    document.getElementById("currentLocation");
const latestStatus =
    document.getElementById("latestStatus") ||
    document.getElementById("runningStatus");
const latestUpdated = document.getElementById("latestUpdated");
const logoutButton = document.getElementById("logoutButton");

// Verify conductor login
async function checkConductorLogin() {

    try {

        const response = await fetch(
            `${API_BASE_URL}/auth/me`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        const result = await response.json();

        if (!response.ok || !result.user) {
            window.location.href = "../login.html?role=conductor";
            return false;
        }

        if (result.user.role !== "conductor") {
            window.location.href = "../login.html?role=conductor";
            return false;
        }

        conductorName.textContent =
            result.user.name || "Conductor";

        return true;

    } catch (error) {

        console.error("Login verification error:", error);

        conductorName.textContent = "Conductor";

        return false;

    }

}

// Load assigned bus
async function loadAssignedBus() {

    try {

        const response = await fetch(
            `${API_BASE_URL}/conductor/my-bus`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Unable to load assigned bus.");
        }

        const bus = result.bus;

        if (!bus) {
            busNumber.textContent = "No bus assigned";
            busRoute.textContent = "Not available";
            return;
        }

        busNumber.textContent =
            bus.bus_number || "Not available";

        busRoute.textContent =
            bus.route_name || "Not available";

        loadLatestUpdate();

    } catch (error) {

        console.error("Assigned bus error:", error);

        busNumber.textContent = "Unable to load";
        busRoute.textContent = "Unable to load";

    }

}

// Load latest conductor update
async function loadLatestUpdate() {

    try {

        const response = await fetch(
            `${API_BASE_URL}/conductor/my-bus`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        const result = await response.json();

        if (!response.ok || !result.bus) {
            return;
        }

        const busId = result.bus.bus_id || result.bus.id;

        if (!busId) {
            return;
        }

        const locationResponse = await fetch(
            `${API_BASE_URL}/passenger/bus/${encodeURIComponent(busId)}/location`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        const locationResult = await locationResponse.json();

        if (!locationResponse.ok) {
            return;
        }

        const update =
            locationResult.latest ||
            locationResult.location ||
            locationResult;

        if (latestStop) {
            latestStop.textContent =
                update.current_stop || "No update yet";
        }

        if (latestStatus) {
            latestStatus.textContent =
                update.status || "Unknown";
        }

        if (latestUpdated) {
            latestUpdated.textContent =
                update.updated_at || "Not available";
        }

    } catch (error) {

        console.error("Latest update error:", error);

    }

}

// Conductor logout
async function logoutConductor() {

    try {

        const response = await fetch(
            `${API_BASE_URL}/auth/logout`,
            {
                method: "POST",
                credentials: "include"
            }
        );

        if (response.ok) {
            window.location.href = "../login.html?role=conductor";
        } else {
            alert("Unable to logout.");
        }

    } catch (error) {

        console.error("Logout error:", error);
        alert("Server connection failed.");

    }

}

// Start dashboard
document.addEventListener("DOMContentLoaded", async function () {

    const isLoggedIn = await checkConductorLogin();

    if (isLoggedIn) {
        await loadAssignedBus();
    }

});

// Logout event
if (logoutButton) {
    logoutButton.addEventListener("click", logoutConductor);
}
