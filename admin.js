
// =====================================
// NAMMA BUS - ADMIN DASHBOARD
// File: frontend/assets/js/admin.js
// =====================================

const API_URL = "http://127.0.0.1:5000/api";

// Get HTML elements
const adminName = document.getElementById("adminName");
const totalBuses = document.getElementById("totalBuses");
const totalRoutes = document.getElementById("totalRoutes");
const totalStops = document.getElementById("totalStops");
const totalUsers = document.getElementById("totalUsers");

const logoutButton = document.getElementById("logoutButton");

// =====================================
// LOAD DASHBOARD DATA
// =====================================

async function loadAdminDashboard() {

    try {

        const response = await fetch(
            `${API_URL}/admin/dashboard`,
            {
                method: "GET",
                credentials: "include"
            }
        );

        if (response.status === 401 || response.status === 403) {
            alert("Please login as an administrator.");
            window.location.href = "../login.html";
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load dashboard.");
        }

        // Display admin name
        if (data.admin_name && adminName) {
            adminName.textContent = data.admin_name;
        }

        // Display statistics
        if (totalBuses) {
            totalBuses.textContent = data.total_buses ?? 0;
        }

        if (totalRoutes) {
            totalRoutes.textContent = data.total_routes ?? 0;
        }

        if (totalStops) {
            totalStops.textContent = data.total_stops ?? 0;
        }

        if (totalUsers) {
            totalUsers.textContent = data.total_users ?? 0;
        }

    } catch (error) {

        console.error("Dashboard Error:", error);

        alert("Unable to connect to the server. Please try again.");

    }
}

// =====================================
// ADMIN LOGOUT
// =====================================

async function adminLogout() {

    const confirmLogout = confirm(
        "Are you sure you want to logout?"
    );

    if (!confirmLogout) {
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/logout`,
            {
                method: "POST",
                credentials: "include"
            }
        );

        if (!response.ok) {
            throw new Error("Logout failed.");
        }

        alert("Logged out successfully.");

        window.location.href = "../login.html";

    } catch (error) {

        console.error("Logout Error:", error);

        alert("Unable to logout. Please try again.");

    }
}

// =====================================
// EVENT LISTENERS
// =====================================

if (logoutButton) {
    logoutButton.addEventListener("click", adminLogout);
}

// =====================================
// INITIALIZE DASHBOARD
// =====================================

document.addEventListener("DOMContentLoaded", function () {

    loadAdminDashboard();

});
