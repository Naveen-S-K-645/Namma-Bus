
// NAMMA BUS - Passenger Dashboard

const API_BASE_URL = "http://127.0.0.1:5000/api";

const passengerName = document.getElementById("passengerName");
const logoutButton = document.getElementById("logoutButton");
const notificationList = document.getElementById("notificationList");

// Check passenger login
async function checkPassengerLogin() {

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
            window.location.href = "../login.html?role=passenger";
            return;
        }

        // Verify passenger role
        if (result.user.role !== "passenger") {
            window.location.href = "../login.html";
            return;
        }

        passengerName.textContent =
            result.user.name || "Passenger";

    } catch (error) {

        console.error("Login verification error:", error);

        passengerName.textContent = "Passenger";

    }
}

// Logout passenger
async function logoutPassenger() {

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
            alert("Unable to logout. Please try again.");
        }

    } catch (error) {

        console.error("Logout error:", error);
        alert("Cannot connect to the server.");

    }

}

// Load passenger notifications
async function loadNotifications() {

    if (!notificationList) return;

    try {

        const response = await fetch(
            `${API_BASE_URL}/passenger/notifications`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        if (!response.ok) {
            return;
        }

        const result = await response.json();

        const notifications = result.notifications || [];

        notificationList.replaceChildren();

        if (notifications.length === 0) {

            const message = document.createElement("p");
            message.textContent = "No notifications available.";
            notificationList.appendChild(message);

            return;
        }

        notifications.forEach(function (item) {

            const notification = document.createElement("div");
            notification.className = "notification-item";

            const heading = document.createElement("h3");
            heading.textContent = item.title || "NAMMA BUS Update";

            const message = document.createElement("p");
            message.textContent = item.message || "";

            notification.appendChild(heading);
            notification.appendChild(message);

            notificationList.appendChild(notification);

        });

    } catch (error) {

        console.error("Notification loading error:", error);

    }

}

// Event listeners
if (logoutButton) {
    logoutButton.addEventListener("click", logoutPassenger);
}

// Start dashboard
document.addEventListener("DOMContentLoaded", function () {

    checkPassengerLogin();
    loadNotifications();

});
