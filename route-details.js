
// NAMMA BUS - Route Details

const API_BASE_URL = "http://127.0.0.1:5000/api";

const routeSearchForm = document.getElementById("routeSearchForm");
const routeSearchButton = document.getElementById("routeSearchButton");
const routeMessage = document.getElementById("routeMessage");
const routeStops = document.getElementById("routeStops");

// Display message
function showRouteMessage(message, color) {
    routeMessage.textContent = message;
    routeMessage.style.color = color;
}

// Load route details
async function loadRouteDetails(routeId) {

    routeSearchButton.disabled = true;
    routeSearchButton.textContent = "Loading...";

    showRouteMessage("Loading route details...", "blue");

    try {

        const response = await fetch(
            `${API_BASE_URL}/passenger/route/${encodeURIComponent(routeId)}`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Unable to load route.");
        }

        const route = result.route || result;

        const stops = Array.isArray(route.stops)
            ? route.stops
            : [];

        // Display route name
        document.getElementById("routeName").textContent =
            route.route_name || "Route Details";

        // Display starting point
        document.getElementById("startingPoint").textContent =
            stops.length > 0 ? stops[0] : "Not available";

        // Display destination
        document.getElementById("destination").textContent =
            stops.length > 0 ? stops[stops.length - 1] : "Not available";

        // Display total stops
        document.getElementById("totalStops").textContent =
            stops.length;

        // Clear old stops
        routeStops.replaceChildren();

        if (stops.length === 0) {

            routeStops.textContent = "No stops available.";

        } else {

            const list = document.createElement("ol");

            stops.forEach(function (stop) {

                const item = document.createElement("li");
                item.textContent = stop;

                list.appendChild(item);

            });

            routeStops.appendChild(list);

        }

        showRouteMessage("Route details loaded successfully.", "green");

    } catch (error) {

        console.error("Route loading error:", error);

        showRouteMessage(error.message, "red");

        routeStops.textContent = "Unable to display route details.";

    } finally {

        routeSearchButton.disabled = false;
        routeSearchButton.textContent = "View Route";

    }

}

// Handle route search
routeSearchForm.addEventListener("submit", function (event) {

    event.preventDefault();

    const routeId = document.getElementById("routeId").value.trim();

    if (!routeId) {
        showRouteMessage("Please enter a Route ID.", "red");
        return;
    }

    loadRouteDetails(routeId);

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

// Read Route ID from URL if provided
const urlParams = new URLSearchParams(window.location.search);
const routeIdFromURL = urlParams.get("route_id");

if (routeIdFromURL) {

    document.getElementById("routeId").value = routeIdFromURL;

    loadRouteDetails(routeIdFromURL);

}
