"use strict";

function bankingError(message, error) {

    if (error.status === 401) {
        removeToken();
        window.location.replace("/login?session_expired=true");
        return;
    }

    showMessage(
        message,
        error.message || "Banking operation failed."
    );
}


function amountToPaise(value) {

    const text = String(value).trim();

    if (!/^\d+(\.\d{1,2})?$/.test(text)) {
        throw new Error("Enter a valid amount with up to two decimal places.");
    }

    const [whole, fraction = ""] = text.split(".");

    const paise =
        Number(whole) * 100 +
        Number(fraction.padEnd(2, "0"));

    if (!Number.isSafeInteger(paise) ||
        paise < 1 ||
        paise > 10000000) {

        throw new Error("Amount must be between ₹0.01 and ₹1,00,000.");
    }

    return paise;
}


async function loadBankAccounts() {

    const accounts = await API.get("/accounts");

    if (!Array.isArray(accounts)) {
        throw new Error("Invalid account response.");
    }

    return accounts;
}


function renderBankAccounts(accounts) {

    const container = document.getElementById("account-list");

    container.replaceChildren();

    if (!accounts.length) {

        const empty = document.createElement("p");

        empty.className = "dashboard-empty-state";
        empty.textContent = "No bank accounts available.";

        container.appendChild(empty);
        return;
    }

    const list = document.createElement("div");

    list.className = "dashboard-account-list";

    accounts.forEach(account => {

        const card = document.createElement("div");

        card.className = "bank-card";
        card.dataset.testid = "bank-account-card";

        const heading = document.createElement("h3");

        heading.className = "text-gold";
        heading.textContent = account.account_type + " ACCOUNT";

        const number = document.createElement("p");

        number.className = "banking-account-number";
        number.dataset.testid = "bank-account-number";
        number.textContent = account.account_number;

        const balance = document.createElement("h2");

        balance.className = "text-gold";
        balance.dataset.testid = "bank-account-balance";
        balance.textContent = formatCurrency(account.balance_paise);

        const actions = document.createElement("div");

        actions.className = "banking-account-actions";

        ["deposit", "withdraw", "transfer"].forEach(action => {

            const link = document.createElement("a");

            link.className = "btn-outline-gold";

            const params = new URLSearchParams({
                action: action,
                account: account.account_number
            });

            link.href = "/transactions?" + params.toString();

            link.textContent =
                action.charAt(0).toUpperCase() + action.slice(1);

            actions.appendChild(link);

        });

        card.append(heading, number, balance, actions);

        list.appendChild(card);

    });

    container.appendChild(list);
}


async function initializeAccountsPage() {

    const form = document.getElementById("create-account-form");

    if (!form) return;

    const message = document.getElementById("account-message");

    const button = document.getElementById("create-account-submit");

    const accountType = document.getElementById("account-type");

    try {

        renderBankAccounts(await loadBankAccounts());

    } catch (error) {

        bankingError(message, error);
    }

    button.disabled = false;

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (button.disabled) return;

        clearMessage(message);

        button.disabled = true;

        let created = false;

        try {

            const account = await API.post("/accounts", {
                account_type: accountType.value
            });

            created = true;

            showMessage(
                message,
                "Account created successfully: " + account.account_number,
                "success"
            );

            renderBankAccounts(await loadBankAccounts());

        } catch (error) {

            if (created && error.status !== 401) {
                showMessage(message,
                    "Account created, but the list could not refresh. Reload the page.");
            } else {
                bankingError(message, error);
            }

        } finally {

            button.disabled = false;
        }
    });
}


async function initializeTransactionsPage() {

    const form = document.getElementById("transaction-form");

    if (!form) return;

    const action = document.getElementById("transaction-action");

    const source = document.getElementById("source-account");

    const receiver = document.getElementById("receiver-account");

    const receiverGroup = document.getElementById("receiver-group");

    const amount = document.getElementById("transaction-amount");

    const button = document.getElementById("transaction-submit");

    const message = document.getElementById("transaction-message");

    const receipt = document.getElementById("transaction-receipt");

    const params = new URLSearchParams(window.location.search);

    function updateAction() {

        const transfer = action.value === "transfer";

        receiverGroup.hidden = !transfer;

        receiver.required = transfer;

        button.textContent = {
            deposit: "Deposit Funds",
            withdraw: "Withdraw Funds",
            transfer: "Transfer Funds"
        }[action.value];
    }

    async function refreshAccounts() {

        const previous = source.value;

        const accounts = await loadBankAccounts();

        source.replaceChildren();

        accounts.forEach(account => {

            const option = document.createElement("option");

            option.value = account.account_number;

            option.textContent =
                account.account_type + " | " +
                account.account_number + " | " +
                formatCurrency(account.balance_paise);

            source.appendChild(option);
        });

        const requested = previous || params.get("account");

        if (accounts.some(a => a.account_number === requested)) {
            source.value = requested;
        }

        return accounts.length;
    }

    if (["deposit", "withdraw", "transfer"].includes(params.get("action"))) {
        action.value = params.get("action");
    }

    action.addEventListener("change", updateAction);

    updateAction();

    try {

        const count = await refreshAccounts();

        button.disabled = count === 0;

        if (!count) {
            showMessage(message, "Create a bank account first.");
        }

    } catch (error) {

        bankingError(message, error);
        return;
    }

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (button.disabled) return;

        clearMessage(message);

        receipt.hidden = true;

        button.disabled = true;

        let committed = false;

        try {

            const amountPaise = amountToPaise(amount.value);

            const operation = action.value;

            const accountNumber = source.value;

            let result;

            if (operation === "transfer") {

                const receiverNumber = receiver.value.trim();

                if (!/^\d{10,20}$/.test(receiverNumber)) {
                    throw new Error("Enter a valid receiver account number.");
                }

                if (accountNumber === receiverNumber) {
                    throw new Error("Cannot transfer to the same account.");
                }

                result = await API.post("/transactions/transfer", {

                    sender_account_number: accountNumber,

                    receiver_account_number: receiverNumber,

                    amount_paise: amountPaise
                });

            } else {

                result = await API.post(
                    "/transactions/" + operation + "/" +
                    encodeURIComponent(accountNumber),
                    {amount_paise: amountPaise}
                );
            }

            committed = true;

            document.getElementById("receipt-reference")
                .textContent = result.reference;

            document.getElementById("receipt-type")
                .textContent = result.transaction_type;

            document.getElementById("receipt-amount")
                .textContent = formatCurrency(result.amount_paise);

            document.getElementById("receipt-status")
                .textContent = result.status;

            receipt.hidden = false;

            showMessage(message, "Transaction successful.", "success");

            amount.value = "";
            receiver.value = "";

            await refreshAccounts();

        } catch (error) {

            if (committed && error.status !== 401) {

                showMessage(message,
                    "Transaction completed, but balances could not refresh. Reload the page.");

            } else if (error.status === 0) {

                showMessage(message,
                    "Transaction outcome unknown. Check your history before retrying.");

            } else {

                bankingError(message, error);
            }

        } finally {

            button.disabled = source.options.length === 0;
        }
    });
}


document.addEventListener("rdr2:session-ready", () => {

    initializeAccountsPage();

    initializeTransactionsPage();

});
