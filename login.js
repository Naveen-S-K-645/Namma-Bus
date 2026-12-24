
// ========================================
// NAMMA BUS - LOGIN JAVASCRIPT
// ========================================

// Flask backend URL
const API_URL = "http://127.0.0.1:5000";

// Get HTML elements
const loginForm = document.getElementById("loginForm");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");

const loginButton = document.getElementById("loginButton");
const loginMessage = document.getElementById("loginMessage");

const roleName = document.getElementById("roleName");
const roleIcon = document.getElementById("roleIcon");

const showPassword = document.getElementById("showPassword");
const registerLink = document.getElementById("registerLink");


// ========================================
// 1. DETECT SELECTED USER ROLE
// ========================================

const params = new URLSearchParams(window.location.search);

const selectedRole = (
    params.get("role") || "passenger"
).toLowerCase();

const roleSettings = {
    passenger: {
        name: "Passenger Login",
        icon: "👤"
    },

    conductor: {
        name: "Conductor Login",
        icon: "🧑‍✈️"
    },

    admin: {
        name: "Admin Login",
        icon: "⚙️"
    }
};


// Invalid roles are rejected
if (!roleSettings[selectedRole]) {
    roleName.textContent = "Invalid Login Role";
    roleIcon.textContent = "⚠️";

    loginButton.disabled = true;
    loginMessage.textContent = "Please select a valid login role.";
    loginMessage.style.color = "red";

} else {
    roleName.textContent = roleSettings[selectedRole].name;
    roleIcon.textContent = roleSettings[selectedRole].icon;
}


// Only passengers can see the public registration link
if (selectedRole !== "passenger") {
    registerLink.style.display = "none";
}


// ========================================
// 2. SHOW / HIDE PASSWORD
// ========================================

showPassword.addEventListener("change", function () {

    passwordInput.type = this.checked
        ? "text"
        : "password";

});


// ========================================
// 3. DISPLAY LOGIN MESSAGE
// ========================================

function displayMessage(message, color = "red") {

    loginMessage.textContent = message;
    loginMessage.style.color = color;

}


// ========================================
// 4. LOGIN FORM SUBMISSION
// ========================================

loginForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    if (!roleSettings[selectedRole]) {
        displayMessage("Invalid login role.");
        return;
    }

    const email = emailInput.value.trim().toLowerCase();
    const password = passwordInput.value;

    if (!email || !password) {
        displayMessage("Please enter email and password.");
        return;
    }

    loginButton.disabled = true;
    loginButton.textContent = "Logging in...";

    displayMessage("Connecting to NAMMA BUS...", "#1769ff");

    try {

        const response = await fetch(`${API_URL}/api/auth/login`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "include",

            body: JSON.stringify({
                email: email,
                password: password
            })

        });


        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.message || "Login failed."
            );
        }


        // =================================
        // 5. VERIFY BACKEND USER ROLE
        // =================================

        if (!result.user || result.user.role !== selectedRole) {

            await fetch(`${API_URL}/api/auth/logout`, {
                method: "POST",
                credentials: "include"
            });

            throw new Error(
                "This account does not belong to the selected login role."
            );
        }


        displayMessage("Login successful!", "green");


        // =================================
        // 6. REDIRECT TO USER DASHBOARD
        // =================================

        const dashboards = {
            passenger: "passenger/passenger.html",
            conductor: "conductor/conductor.html",
            admin: "admin/admin.html"
        };

        window.location.href = dashboards[selectedRole];


    } catch (error) {

        displayMessage(error.message);

    } finally {

        loginButton.disabled = false;
        loginButton.textContent = "Login";

    }

});
