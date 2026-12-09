"use strict";

/* RDR2 Bank - Centralized API Client */

const API_BASE_URL = "/api";
const TOKEN_KEY = "rdr2_access_token";

/* Authentication token management */

function saveToken(token) {
    sessionStorage.setItem(TOKEN_KEY, token);
}

function getToken() {
    return sessionStorage.getItem(TOKEN_KEY);
}

function removeToken() {
    sessionStorage.removeItem(TOKEN_KEY);
}

function isAuthenticated() {
    return Boolean(getToken());
}

/* Custom API error */

class APIError extends Error {

    constructor(message, status, details = null) {

        super(message);

        this.name = "APIError";
        this.status = status;
        this.details = details;
    }
}

/* Centralized HTTP request function */

async function apiRequest(
    endpoint,
    method = "GET",
    body = null,
    authenticated = true
) {

    const headers = {
        "Accept": "application/json"
    };

    if (body !== null) {
        headers["Content-Type"] = "application/json";
    }

    if (authenticated) {

        const token = getToken();

        if (!token) {
            throw new APIError(
                "Please sign in to continue.",
                401
            );
        }

        headers["Authorization"] = `Bearer ${token}`;
    }

    const options = {
        method: method,
        headers: headers
    };

    if (body !== null) {
        options.body = JSON.stringify(body);
    }

    let response;

    try {

        response = await fetch(
            `${API_BASE_URL}${endpoint}`,
            options
        );

    } catch (error) {

        throw new APIError(
            "Unable to connect to RDR2 Bank. Please try again.",
            0
        );
    }

    let data = null;

    try {
        data = await response.json();
    } catch (error) {
        data = null;
    }

    if (!response.ok) {

        let message = `Request failed (${response.status}).`;

        if (typeof data?.detail === "string") {

            message = data.detail;

        } else if (Array.isArray(data?.detail)) {

            message = data.detail
                .map(item => item.msg || "Invalid input")
                .join(". ");
        }

        if (response.status === 401 && authenticated) {
            removeToken();
        }

        throw new APIError(
            message,
            response.status,
            data
        );
    }

    return data;
}

/* Reusable API methods */

const API = {

    get(endpoint, authenticated = true) {

        return apiRequest(
            endpoint,
            "GET",
            null,
            authenticated
        );
    },

    post(endpoint, body = null, authenticated = true) {

        return apiRequest(
            endpoint,
            "POST",
            body,
            authenticated
        );
    }
};

/* Reusable message display */

function showMessage(element, message, type = "error") {

    element.textContent = message;

    element.className =
        `bank-alert bank-alert-${type}`;

    element.hidden = false;
}

function clearMessage(element) {

    element.textContent = "";
    element.hidden = true;
}

/* Currency formatting */

function formatCurrency(amountPaise) {

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(amountPaise / 100);
}

/* Protected page authentication */

function requireAuthentication() {

    if (!isAuthenticated()) {

        window.location.replace("/login");

        return false;
    }

    return true;
}
