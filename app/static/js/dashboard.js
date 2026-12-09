"use strict";

function renderDashboardAccounts(accounts) {

    const container = document.getElementById(
        "dashboard-accounts"
    );

    container.replaceChildren();

    if (accounts.length === 0) {

        const empty = document.createElement("div");

        empty.className = "dashboard-empty-state";
        empty.dataset.testid = "accounts-empty-state";

        const message = document.createElement("p");
        message.textContent = "You do not have any bank accounts yet.";

        const link = document.createElement("a");
        link.href = "/accounts";
        link.className = "btn-gold";
        link.textContent = "Create an account";

        empty.append(message, link);
        container.appendChild(empty);

        return;
    }

    const list = document.createElement("div");
    list.className = "dashboard-account-list";

    accounts.forEach(account => {

        const item = document.createElement("div");
        item.className = "dashboard-account-item";
        item.dataset.testid = "dashboard-account-item";

        const details = document.createElement("div");
        details.className = "dashboard-account-details";

        const name = document.createElement("strong");

        name.textContent =
            account.account_type === "SAVINGS"
                ? "Savings account"
                : "Current account";

        const number = document.createElement("span");

        number.className = "text-secondary-custom";

        number.textContent =
            "•••• " + String(account.account_number).slice(-4);

        const balance = document.createElement("strong");

        balance.className = "text-gold";
        balance.dataset.testid = "dashboard-account-balance";

        balance.textContent =
            formatCurrency(account.balance_paise);

        details.append(name, number);
        item.append(details, balance);
        list.appendChild(item);

    });

    container.appendChild(list);
}


async function loadDashboardAccounts() {

    const message = document.getElementById(
        "dashboard-message"
    );

    const totalBalance = document.getElementById(
        "total-balance"
    );

    const accountCount = document.getElementById(
        "account-count"
    );

    clearMessage(message);

    try {

        const accounts = await API.get("/accounts");

        if (!Array.isArray(accounts)) {
            throw new Error("Invalid account response.");
        }

        const totalPaise = accounts.reduce(
            (total, account) => total + account.balance_paise,
            0
        );

        totalBalance.textContent = formatCurrency(totalPaise);

        accountCount.textContent = String(accounts.length);

        renderDashboardAccounts(accounts);

        await loadDashboardTransactions(accounts);

    } catch (error) {

        if (error.status === 401) {

            removeToken();

            window.location.replace(
                "/login?session_expired=true"
            );

            return;
        }

        totalBalance.textContent = "Unavailable";
        accountCount.textContent = "--";

        document.getElementById(
            "dashboard-accounts"
        ).textContent = "Unable to load accounts.";

        showMessage(
            message,
            "Unable to load banking information. Please refresh."
        );
    }
}


document.addEventListener(
    "rdr2:session-ready",
    loadDashboardAccounts
);


function renderDashboardTransactions(transactions, accounts) {

    const container = document.getElementById(
        "dashboard-transactions"
    );

    container.replaceChildren();

    if (transactions.length === 0) {

        const empty = document.createElement("div");

        empty.className = "dashboard-empty-state";
        empty.dataset.testid = "transactions-empty-state";
        empty.textContent = "No recent transactions found.";

        container.appendChild(empty);

        return;
    }

    const ownedAccountIds = new Set(
        accounts.map(account => account.id)
    );

    const list = document.createElement("div");

    list.className = "dashboard-transaction-list";

    transactions.forEach(transaction => {

        const item = document.createElement("div");

        item.className = "dashboard-transaction-item";
        item.dataset.testid = "dashboard-transaction-item";

        const details = document.createElement("div");

        details.className = "dashboard-transaction-details";

        const name = document.createElement("strong");

        const senderOwned = ownedAccountIds.has(
            transaction.sender_account_id
        );

        const receiverOwned = ownedAccountIds.has(
            transaction.receiver_account_id
        );

        let label = transaction.transaction_type;
        let direction = "neutral";

        if (transaction.transaction_type === "DEPOSIT") {

            label = "Deposit";
            direction = "credit";

        } else if (
            transaction.transaction_type === "WITHDRAWAL"
        ) {

            label = "Withdrawal";
            direction = "debit";

        } else if (
            transaction.transaction_type === "TRANSFER"
        ) {

            if (senderOwned && receiverOwned) {

                label = "Internal transfer";

            } else if (receiverOwned) {

                label = "Incoming transfer";
                direction = "credit";

            } else if (senderOwned) {

                label = "Outgoing transfer";
                direction = "debit";
            }
        }

        name.textContent = label;

        const reference = document.createElement("span");

        reference.className = "text-secondary-custom";
        reference.textContent = transaction.reference;

        const date = document.createElement("span");

        date.className = "text-secondary-custom";

        const timestamp = transaction.created_at;

        const utcTimestamp =
            /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestamp)
                ? timestamp
                : timestamp + "Z";

        date.textContent = new Date(
            utcTimestamp
        ).toLocaleString("en-IN");

        const amount = document.createElement("strong");

        amount.dataset.testid = "dashboard-transaction-amount";

        const formatted = formatCurrency(
            transaction.amount_paise
        );

        if (direction === "credit") {

            amount.className = "amount-credit";
            amount.textContent = "+" + formatted;

        } else if (direction === "debit") {

            amount.className = "amount-debit";
            amount.textContent = "-" + formatted;

        } else {

            amount.className = "text-gold";
            amount.textContent = formatted;
        }

        const status = document.createElement("span");

        status.textContent = transaction.status;

        status.className =
            transaction.status === "SUCCESS"
                ? "status-success"
                : "status-failed";

        details.append(name, reference, date, status);

        item.append(details, amount);

        list.appendChild(item);

    });

    container.appendChild(list);
}


async function loadDashboardTransactions(accounts) {

    const count = document.getElementById(
        "transaction-count"
    );

    const container = document.getElementById(
        "dashboard-transactions"
    );

    try {

        const transactions = await API.get(
            "/transactions/history?limit=5"
        );

        if (!Array.isArray(transactions)) {

            throw new Error("Invalid transaction response.");
        }

        count.textContent = String(transactions.length);

        renderDashboardTransactions(
            transactions,
            accounts
        );

    } catch (error) {

        if (error.status === 401) {

            removeToken();

            window.location.replace(
                "/login?session_expired=true"
            );

            return;
        }

        count.textContent = "--";

        container.textContent =
            "Unable to load recent transactions.";
    }
}
