
// =====================================
// NAMMA BUS - USER MANAGEMENT
// File: frontend/assets/js/manage-users.js
// =====================================

const API_URL = "http://127.0.0.1:5000/api";

const userTableBody = document.getElementById("userTableBody");
const userMessage = document.getElementById("userMessage");

const roleFilter = document.getElementById("roleFilter");
const filterButton = document.getElementById("filterButton");
const refreshButton = document.getElementById("refreshButton");
const logoutButton = document.getElementById("logoutButton");

let allUsers = [];

// =====================================
// DISPLAY MESSAGE
// =====================================

function showUserMessage(message, success = true) {

    userMessage.textContent = message;

    userMessage.style.color = success ? "green" : "red";

}

// =====================================
// LOAD REGISTERED USERS
// =====================================

async function loadUsers() {

    userTableBody.innerHTML = `
        <tr>
            <td colspan="7">Loading users...</td>
        </tr>
    `;

    try {

        const response = await fetch(`${API_URL}/admin/users`, {
            method: "GET",
            credentials: "include"
        });

        if (response.status === 401 || response.status === 403) {
            window.location.href = "../login.html";
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load users.");
        }

        allUsers = Array.isArray(data) ? data : data.users || [];

        displayUsers(allUsers);

    } catch (error) {

        console.error("Load Users Error:", error);

        userTableBody.innerHTML = `
            <tr>
                <td colspan="7">Unable to load users.</td>
            </tr>
        `;

        showUserMessage(error.message, false);

    }

}

// =====================================
// DISPLAY USERS
// =====================================

function displayUsers(users) {

    userTableBody.innerHTML = "";

    if (users.length === 0) {

        userTableBody.innerHTML = `
            <tr>
                <td colspan="7">No users found.</td>
            </tr>
        `;

        return;
    }

    users.forEach((user, index) => {

        const row = document.createElement("tr");

        const values = [
            index + 1,
            user.name,
            user.email,
            user.phone,
            user.role,
            user.is_active ? "Active" : "Inactive"
        ];

        values.forEach(value => {

            const cell = document.createElement("td");

            cell.textContent = value ?? "-";

            row.appendChild(cell);

        });

        // Action column
        const actionCell = document.createElement("td");

        const statusButton = document.createElement("button");

        statusButton.textContent = user.is_active
            ? "Deactivate"
            : "Activate";

        statusButton.addEventListener("click", function () {

            updateUserStatus(user.id, user.is_active);

        });

        actionCell.appendChild(statusButton);

        row.appendChild(actionCell);

        userTableBody.appendChild(row);

    });

}

// =====================================
// FILTER USERS BY ROLE
// =====================================

function filterUsers() {

    const selectedRole = roleFilter.value;

    let filteredUsers = allUsers;

    if (selectedRole !== "all") {

        filteredUsers = allUsers.filter(user => {

            return user.role === selectedRole;

        });

    }

    displayUsers(filteredUsers);

}

// =====================================
// UPDATE USER STATUS
// =====================================

async function updateUserStatus(userId, currentStatus) {

    if (!userId) {
        showUserMessage("User ID is missing.", false);
        return;
    }

    const newStatus = !currentStatus;

    const action = newStatus ? "activate" : "deactivate";

    const confirmed = confirm(
        `Are you sure you want to ${action} this user?`
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(`${API_URL}/admin/user-status`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "include",

            body: JSON.stringify({

                user_id: userId,

                is_active: newStatus

            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to update user status.");
        }

        showUserMessage(`User ${action}d successfully!`);

        await loadUsers();

    } catch (error) {

        console.error("Update User Error:", error);

        showUserMessage(error.message, false);

    }

}

// =====================================
// FILTER BUTTON
// =====================================

if (filterButton) {

    filterButton.addEventListener("click", filterUsers);

}

// =====================================
// REFRESH BUTTON
// =====================================

if (refreshButton) {

    refreshButton.addEventListener("click", function () {

        showUserMessage("Refreshing users...");

        loadUsers();

    });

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

    loadUsers();

});
