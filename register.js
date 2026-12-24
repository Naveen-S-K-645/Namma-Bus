
// NAMMA BUS - Passenger Registration

const registerForm = document.getElementById("registerForm");
const registerButton = document.getElementById("registerButton");
const registerMessage = document.getElementById("registerMessage");

// Backend API URL
const API_URL = "http://127.0.0.1:5000/api/auth/register";

// Display messages
function showMessage(message, color) {
    registerMessage.textContent = message;
    registerMessage.style.color = color;
}

// Handle registration form
registerForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const confirmPassword =
        document.getElementById("confirmPassword").value;

    // Validate name
    if (name.length < 2) {
        showMessage("Please enter a valid name.", "red");
        return;
    }

    // Validate password length
    if (password.length < 8) {
        showMessage(
            "Password must contain at least 8 characters.",
            "red"
        );
        return;
    }

    // Check password confirmation
    if (password !== confirmPassword) {
        showMessage("Passwords do not match.", "red");
        return;
    }

    // Disable button while registering
    registerButton.disabled = true;
    registerButton.textContent = "Creating Account...";

    showMessage("Please wait...", "blue");

    try {

        const response = await fetch(API_URL, {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "include",

            body: JSON.stringify({
                name: name,
                email: email,
                password: password
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.message || "Registration failed."
            );
        }

        showMessage(
            "Registration successful! Redirecting to login...",
            "green"
        );

        registerForm.reset();

        setTimeout(function () {
            window.location.href = "login.html?role=passenger";
        }, 1500);

    } catch (error) {

        showMessage(
            error.message || "Unable to connect to the server.",
            "red"
        );

    } finally {

        registerButton.disabled = false;
        registerButton.textContent = "Create Account";

    }

});
