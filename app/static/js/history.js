"use strict";

async function initializeHistoryPage() {

    const form = document.getElementById("history-filter-form");

    if (!form) return;

    const account = document.getElementById("history-account");
    const type = document.getElementById("history-type");
    const body = document.getElementById("history-body");
    const message = document.getElementById("history-message");
    const count = document.getElementById("history-count");
    const page = document.getElementById("history-page");
    const previous = document.getElementById("history-previous");
    const next = document.getElementById("history-next");
    const submit = document.getElementById("history-filter-submit");

    const limit = 10;

    let offset = 0;
    let busy = false;
    let hasNext = false;
    let activeAccount = "";
    let activeType = "";

    function handleError(error) {

        if (error.status === 401) {
            removeToken();
            window.location.replace("/login?session_expired=true");
            return;
        }

        showMessage(message, error.message || "Unable to load history.");
    }

    function renderTransactions(transactions) {

        body.replaceChildren();

        if (!transactions.length) {

            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 5;
            cell.textContent = "No transactions found.";
            cell.dataset.testid = "history-empty-state";

            row.appendChild(cell);
            body.appendChild(row);

            return;
        }

        transactions.forEach(transaction => {

            const row = document.createElement("tr");

            row.dataset.testid = "history-row";

            const timestamp = transaction.created_at;

            const utcTimestamp =
                /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestamp)
                    ? timestamp
                    : timestamp + "Z";

            const values = [
                transaction.reference,
                transaction.transaction_type,
                formatCurrency(transaction.amount_paise),
                transaction.status,
                new Date(utcTimestamp).toLocaleString("en-IN")
            ];

            values.forEach((value, index) => {

                const cell = document.createElement("td");

                cell.textContent = value;

                if (index === 3) {
                    cell.className =
                        value === "SUCCESS"
                            ? "status-success"
                            : "status-failed";
                }

                row.appendChild(cell);

            });

            body.appendChild(row);

        });
    }

    async function loadHistory(targetOffset = 0) {

        if (busy) return;

        busy = true;

        clearMessage(message);

        submit.disabled = true;
        previous.disabled = true;
        next.disabled = true;

        try {

            const params = new URLSearchParams({
                limit: String(limit + 1),
                offset: String(targetOffset)
            });

            if (activeAccount) {
                params.set("account_number", activeAccount);
            }

            if (activeType) {
                params.set("transaction_type", activeType);
            }

            const transactions = await API.get(
                "/transactions/history?" + params.toString()
            );

            if (!Array.isArray(transactions)) {
                throw new Error("Invalid history response.");
            }

            hasNext = transactions.length > limit;

            const visible = transactions.slice(0, limit);

            offset = targetOffset;

            renderTransactions(visible);

            count.textContent =
                visible.length + " transactions on this page";

            page.textContent =
                "Page " + (Math.floor(offset / limit) + 1);

        } catch (error) {

            body.replaceChildren();
            count.textContent = "History unavailable";
            hasNext = false;

            handleError(error);

        } finally {

            busy = false;

            submit.disabled = false;
            previous.disabled = offset === 0;
            next.disabled = !hasNext;
        }
    }

    try {

        const accounts = await API.get("/accounts");

        accounts.forEach(item => {

            const option = document.createElement("option");

            option.value = item.account_number;

            option.textContent =
                item.account_type + " | " + item.account_number;

            account.appendChild(option);

        });

    } catch (error) {

        handleError(error);
        return;
    }

    form.addEventListener("submit", event => {

        event.preventDefault();

        if (busy) return;

        activeAccount = account.value;
        activeType = type.value;

        loadHistory(0);
    });

    previous.addEventListener("click", () => {

        if (offset >= limit) {
            loadHistory(offset - limit);
        }
    });

    next.addEventListener("click", () => {

        if (hasNext) {
            loadHistory(offset + limit);
        }
    });

    await loadHistory(0);
}

document.addEventListener(
    "rdr2:session-ready",
    initializeHistoryPage
);
