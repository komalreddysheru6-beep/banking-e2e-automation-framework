"use strict";

/* RDR2 Bank - Authentication Module */

document.addEventListener("DOMContentLoaded", () => {

    initializeRegistration();
    initializeLogin();

});

/* Customer registration */

function initializeRegistration() {

    const form = document.getElementById("register-form");

    if (!form) {
        return;
    }

    const fullName = document.getElementById("full-name");
    const email = document.getElementById("email");
    const password = document.getElementById("password");

    const confirmPassword =
        document.getElementById("confirm-password");

    const showPassword =
        document.getElementById("show-password");

    const message =
        document.getElementById("register-message");

    const submitButton =
        form.querySelector('button[type="submit"]');

    /* Enable registration */

    submitButton.disabled = false;

    /* Password visibility */

    showPassword.addEventListener("change", () => {

        const inputType =
            showPassword.checked ? "text" : "password";

        password.type = inputType;
        confirmPassword.type = inputType;

    });

    /* Registration submission */

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        clearMessage(message);

        const customerName = fullName.value.trim();
        const customerEmail = email.value.trim().toLowerCase();

        if (customerName.length < 2) {

            showMessage(
                message,
                "Please enter a valid full name."
            );

            return;
        }

        if (password.value.length < 8) {

            showMessage(
                message,
                "Password must contain at least 8 characters."
            );

            return;
        }

        if (password.value !== confirmPassword.value) {

            showMessage(
                message,
                "Passwords do not match."
            );

            return;
        }

        const payload = {
            full_name: customerName,
            email: customerEmail,
            password: password.value
        };

        submitButton.disabled = true;
        submitButton.textContent = "Creating account...";

        let registered = false;

        try {

            await API.post(
                "/auth/register",
                payload,
                false
            );

            registered = true;

            showMessage(
                message,
                "Registration successful! Redirecting to login...",
                "success"
            );

            form.reset();

            password.type = "password";
            confirmPassword.type = "password";

            setTimeout(() => {

                window.location.replace(
                    "/login?registered=true"
                );

            }, 1500);

        } catch (error) {

            if (error.status === 409) {

                showMessage(
                    message,
                    "This email address is already registered."
                );

            } else {

                showMessage(
                    message,
                    error.message || "Registration failed."
                );

            }

        } finally {

            if (!registered) {

                submitButton.disabled = false;
                submitButton.textContent = "Create account";

            }

        }

    });

}

/* Customer login */

function initializeLogin() {

    const form = document.getElementById("login-form");

    if (!form) {
        return;
    }

    const email =
        document.getElementById("login-email");

    const password =
        document.getElementById("login-password");

    const showPassword =
        document.getElementById("login-show-password");

    const message =
        document.getElementById("login-message");

    const submitButton =
        form.querySelector('button[type="submit"]');

    submitButton.disabled = false;

    /* Registration success notification */

    const params =
        new URLSearchParams(window.location.search);

    if (params.get("logout") === "true") {

        showMessage(
            message,
            "You have been logged out.",
            "success"
        );

    }

    if (params.get("session_expired") === "true") {

        showMessage(
            message,
            "Your session has expired. Please sign in again."
        );

    }

    if (params.get("registered") === "true") {

        showMessage(
            message,
            "Account created successfully. Please sign in.",
            "success"
        );

    }

    /* Password visibility */

    showPassword.addEventListener("change", () => {

        password.type =
            showPassword.checked ? "text" : "password";

    });

    /* Login submission */

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        if (submitButton.disabled) {
            return;
        }

        clearMessage(message);

        const payload = {
            email: email.value.trim().toLowerCase(),
            password: password.value
        };

        submitButton.disabled = true;
        submitButton.textContent = "Signing in...";

        let loggedIn = false;

        try {

            const response = await API.post(
                "/auth/login",
                payload,
                false
            );

            if (!response?.access_token) {

                throw new Error(
                    "Authentication token was not received."
                );

            }

            saveToken(response.access_token);

            loggedIn = true;

            showMessage(
                message,
                "Login successful! Redirecting to dashboard...",
                "success"
            );

            form.reset();
            password.type = "password";

            setTimeout(() => {

                window.location.replace("/dashboard");

            }, 1000);

        } catch (error) {

            if (error.status === 401) {

                showMessage(
                    message,
                    "Invalid email address or password."
                );

            } else {

                showMessage(
                    message,
                    error.message || "Login failed."
                );

            }

        } finally {

            if (!loggedIn) {

                submitButton.disabled = false;
                submitButton.textContent = "Sign in";

            }

        }

    });

}
