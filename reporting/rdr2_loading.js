(() => {
    const loader = document.createElement("div");

    loader.id = "rdr2-loading-screen";

    loader.innerHTML = `
        <div class="rdr2-loading-content">
            <div class="rdr2-loading-title">RDR2 BANK</div>
            <div class="rdr2-loading-subtitle">
                MADE BY KOMAL REDDY SHERU
            </div>
            <div class="rdr2-loading-line"></div>
            <div class="rdr2-loading-message">
                ENTERING THE AUTOMATION FRONTIER
            </div>
        </div>
    `;

    document.body.appendChild(loader);

    setTimeout(() => {
        loader.classList.add("finished");

        setTimeout(() => loader.remove(), 800);
    }, 2200);
})();
