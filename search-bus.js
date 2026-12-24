
// NAMMA BUS - Bus Search

const API_BASE_URL = "http://127.0.0.1:5000/api";

const searchBusForm = document.getElementById("searchBusForm");
const searchButton = document.getElementById("searchButton");
const searchMessage = document.getElementById("searchMessage");
const busResults = document.getElementById("busResults");

// Search buses
searchBusForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const from = document.getElementById("from").value.trim();
    const to = document.getElementById("to").value.trim();

    if (!from || !to) {
        showMessage("Please enter both locations.", "red");
        return;
    }

    if (from.toLowerCase() === to.toLowerCase()) {
        showMessage("Starting point and destination cannot be the same.", "red");
        return;
    }

    searchButton.disabled = true;
    searchButton.textContent = "Searching...";

    showMessage("Searching for buses...", "blue");

    busResults.replaceChildren();

    try {

        const url = new URL(
            `${API_BASE_URL}/passenger/search`,
            window.location.origin
        );

        url.searchParams.set("from", from);
        url.searchParams.set("to", to);

        const response = await fetch(url, {
            method: "GET",
            credentials: "include"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Bus search failed.");
        }

        const buses = result.buses || [];

        if (buses.length === 0) {

            showMessage("No buses found for this route.", "orange");

            busResults.textContent = "Try different locations.";

            return;
        }

        showMessage(
            `${buses.length} bus(es) found.`,
            "green"
        );

        displayBuses(buses);

    } catch (error) {

        console.error("Bus search error:", error);

        showMessage(error.message, "red");

    } finally {

        searchButton.disabled = false;
        searchButton.textContent = "Search Buses";

    }

});

// Display search message
function showMessage(message, color) {

    searchMessage.textContent = message;
    searchMessage.style.color = color;

}

// Display bus results
function displayBuses(buses) {

    busResults.replaceChildren();

    buses.forEach(function (bus) {

        const card = document.createElement("div");
        card.className = "dashboard-card";

        const heading = document.createElement("h3");
        heading.textContent = bus.bus_number || "Bus";

        const busName = document.createElement("p");
        busName.textContent = "Bus Name: " + (bus.bus_name || "Not available");

        const route = document.createElement("p");
        route.textContent = "Route: " + (bus.route_name || "Not available");

        const from = document.createElement("p");
        from.textContent = "From: " + (bus.from || "Selected starting point");

        const to = document.createElement("p");
        to.textContent = "To: " + (bus.to || "Selected destination");

        const button = document.createElement("button");
        button.type = "button";
        button.textContent = "Track This Bus";

        button.addEventListener("click", function () {

            const busId = bus.bus_id || bus.id;

            if (!busId) {
                showMessage("Bus ID is missing.", "red");
                return;
            }

            window.location.href =
                `track-bus.html?bus_id=${encodeURIComponent(busId)}`;

        });

        card.appendChild(heading);
        card.appendChild(busName);
        card.appendChild(route);
        card.appendChild(from);
        card.appendChild(to);
        card.appendChild(button);

        busResults.appendChild(card);

    });

}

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
