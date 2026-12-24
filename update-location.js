
// NAMMA BUS - Conductor Location Update

const API_BASE_URL = "http://127.0.0.1:5000/api";

const locationForm = document.getElementById("locationForm");
const assignedBus = document.getElementById("assignedBus");
const routeName = document.getElementById("routeName");
const currentStop = document.getElementById("currentStop");
const locationMessage = document.getElementById("locationMessage");
const updateButton = document.getElementById("updateLocationButton");
const updateMessage = document.getElementById("locationUpdateMessage");
const latestStop = document.getElementById("latestStop");
const latestUpdated = document.getElementById("latestUpdated");
const logoutButton = document.getElementById("logoutButton");

function showMessage(message, color) {
    updateMessage.textContent = message;
    updateMessage.style.color = color;
}

// Load the conductor's assigned bus and route stops.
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

        const bus = result.bus;

        if (!bus) {
            assignedBus.value = "No bus assigned";
            showMessage("Ask the admin to assign a bus.", "red");
            return;
        }

        assignedBus.value = bus.bus_number || "Not available";
        routeName.value = bus.route_name || "Not available";

        let route = result.route || bus.route;

        // Fetch the route if the bus response only contains a route ID.
        if (!Array.isArray(route?.stops) && bus.route_id) {
            const routeResponse = await fetch(
                `${API_BASE_URL}/passenger/route/${encodeURIComponent(bus.route_id)}`,
                { credentials: "include" }
            );

            if (!routeResponse.ok) {
                throw new Error("Unable to load route stops.");
            }

            const routeResult = await routeResponse.json();
            route = routeResult.route;
        }

        if (!Array.isArray(route?.stops) || route.stops.length === 0) {
            throw new Error("No stops available for this route.");
        }

        routeName.value = route.route_name || routeName.value;

        currentStop.replaceChildren(
            new Option("Select current stop", "")
        );

        route.stops.forEach(function (stop) {
            currentStop.add(new Option(stop, stop));
        });

        updateButton.disabled = false;
        showMessage("Select the current bus stop.", "blue");

    } catch (error) {
        showMessage(error.message, "red");
    }
}

// Submit the selected stop and passenger message.
locationForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const stop = currentStop.value;
    const message = locationMessage.value.trim();

    if (!stop) {
        showMessage("Please select a bus stop.", "red");
        return;
    }

    updateButton.disabled = true;
    updateButton.textContent = "Submitting...";

    try {
        const response = await fetch(
            `${API_BASE_URL}/conductor/update-location`,
            {
                method: "POST",
                credentials: "include",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    current_stop: stop,
                    message: message
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Location update failed.");
        }

        latestStop.textContent = stop;
        latestUpdated.textContent = new Date().toLocaleString();
        locationMessage.value = "";

        showMessage("Location updated successfully!", "green");

    } catch (error) {
        showMessage(error.message, "red");

    } finally {
        updateButton.disabled = false;
        updateButton.textContent = "Submit Location";
    }
});

// Logout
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
        showMessage(error.message, "red");
    }
});

loadAssignedBus();
