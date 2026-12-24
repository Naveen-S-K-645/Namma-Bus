
// NAMMA BUS - Passenger Bus Tracking

const API_BASE_URL = "http://127.0.0.1:5000/api";

const trackBusForm = document.getElementById("trackBusForm");
const trackButton = document.getElementById("trackButton");
const trackMessage = document.getElementById("trackMessage");

let currentBusId = null;
let refreshInterval = null;

// Get bus ID from URL
const urlParams = new URLSearchParams(window.location.search);
const urlBusId = urlParams.get("bus_id");

if (urlBusId) {
    document.getElementById("busId").value = urlBusId;
    currentBusId = urlBusId;
    loadBusTracking(urlBusId);
}

// Display message
function showTrackMessage(message, color) {
    trackMessage.textContent = message;
    trackMessage.style.color = color;
}

// Load bus information
async function loadBusTracking(busId) {

    try {

        showTrackMessage("Loading bus information...", "blue");

        const response = await fetch(
            `${API_BASE_URL}/passenger/bus/${encodeURIComponent(busId)}/location`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Unable to track bus.");
        }

        const update = result.latest || result.location || result;

        document.getElementById("currentStop").textContent =
            update.current_stop || "Waiting for update";

        document.getElementById("conductorMessage").textContent =
            update.message || "No message available";

        document.getElementById("busStatus").textContent =
            update.status || "Unknown";

        document.getElementById("lastUpdated").textContent =
            update.updated_at || "Not available";

        // Display optional bus details
        if (result.bus) {

            document.getElementById("busNumber").textContent =
                result.bus.bus_number || "Not available";

            document.getElementById("busRoute").textContent =
                result.bus.route_name || "Not available";

        }

        showTrackMessage("Bus information updated successfully.", "green");

    } catch (error) {

        console.error("Tracking error:", error);

        showTrackMessage(error.message, "red");

    }

}

// Handle tracking form
trackBusForm.addEventListener("submit", function (event) {

    event.preventDefault();

    const busId = document.getElementById("busId").value.trim();

    if (!busId) {
        showTrackMessage("Please enter a Bus ID.", "red");
        return;
    }

    currentBusId = busId;

    loadBusTracking(busId);

    // Clear previous refresh interval
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }

    // Refresh every 15 seconds
    refreshInterval = setInterval(function () {

        if (currentBusId) {
            loadBusTracking(currentBusId);
        }

    }, 15000);

});

// Logout
const logoutButton = document.getElementById("logoutButton");

if (logoutButton) {

    logoutButton.addEventListener("click", async function () {

        try {

            const response = await fetch(
                `${API_BASE_URL}/auth/logout`,
                {
                    method: "POST",
                    credentials: "include"
                }
            );

            if (response.ok) {
                window.location.href = "../login.html?role=passenger";
            } else {
                alert("Unable to logout.");
            }

        } catch (error) {

            alert("Server connection failed.");

        }

    });

}

// Stop refreshing when leaving the page
window.addEventListener("beforeunload", function () {

    if (refreshInterval) {
        clearInterval(refreshInterval);
    }

});
