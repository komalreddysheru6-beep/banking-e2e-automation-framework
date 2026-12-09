"use strict";

/* RDR2 Bank - Session Management */

let currentCustomer = null;

/* Validate authenticated session */

async function validateSession() {

    if (!requireAuthentication()) {
        return null;
    }

    try {

        currentCustomer = await API.get("/auth/me");

        return currentCustomer;

    } catch (error) {

        currentCustomer = null;

        if (error.status === 401) {

            removeToken();

            window.location.replace(
                "/login?session_expired=true"
            );

        } else {

            throw error;

        }

        return null;

    }

}

/* Customer logout */

async function logoutCustomer() {

    try {

        if (isAuthenticated()) {

            await API.post("/auth/logout");

        }

    } catch (error) {

        console.warn(
            "Server logout could not be confirmed."
        );

    } finally {

        currentCustomer = null;

        removeToken();

        window.location.replace("/login?logout=true");

    }

}

/* Protected page initialization */

async function initializeProtectedPage() {

    const content =
        document.getElementById("protected-content");

    const message =
        document.getElementById("session-message");

    const logoutButton =
        document.getElementById("logout-button");

    if (!content) {
        return;
    }

    content.hidden = true;

    if (logoutButton) {

        logoutButton.disabled = true;

        logoutButton.addEventListener("click", () => {

            logoutButton.disabled = true;

            logoutCustomer();

        });

    }

    try {

        const customer = await validateSession();

        if (!customer) {
            return;
        }

        const customerName =
            document.getElementById("customer-name");

        if (customerName) {

            customerName.textContent =
                customer.full_name;

        }

        content.hidden = false;

        document.dispatchEvent(
            new CustomEvent("rdr2:session-ready", {
                detail: customer
            })
        );


        if (logoutButton) {

            logoutButton.disabled = false;

        }

    } catch (error) {

        if (message) {

            showMessage(
                message,
                "Unable to validate your session. Please refresh."
            );

        }

    }

}

document.addEventListener(
    "DOMContentLoaded",
    initializeProtectedPage
);

window.addEventListener("pageshow", (event) => {

    if (event.persisted) {

        window.location.reload();

    }

});
