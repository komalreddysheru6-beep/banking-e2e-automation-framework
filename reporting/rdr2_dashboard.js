(() => {
    function customizeDashboard() {
        const brand = document.querySelector(".side-nav__brand");

        if (brand) {
            brand.setAttribute("aria-label", "RDR2 Bank");
        }

        const widgets = [...document.querySelectorAll(".widget")];

        const summary = widgets.find(widget =>
            widget.textContent.includes("test cases")
        );

        if (!summary) return;

        let parent = summary.parentElement;

        while (parent && parent !== document.body) {
            if (parent.querySelectorAll(".widget").length >= 4) {
                break;
            }
            parent = parent.parentElement;
        }

        if (!parent || parent === document.body) return;

        let container = parent;

        while (container && container !== document.body) {
            container.style.setProperty(
                "background-color",
                "transparent",
                "important"
            );

            container = container.parentElement;
        }

        if (!parent.querySelector(".rdr2-dashboard-banner")) {
            const banner = document.createElement("img");

            banner.src = "rdr2_banner.svg";
            banner.alt = "RDR2 Bank Automation Command Center";
            banner.className = "rdr2-dashboard-banner";

            parent.prepend(banner);
        }
    }

    let scheduled = false;

    function scheduleCustomization() {
        if (scheduled) return;

        scheduled = true;

        requestAnimationFrame(() => {
            scheduled = false;
            customizeDashboard();
        });
    }

    function initialize() {
        const observer = new MutationObserver(
            scheduleCustomization
        );

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        customizeDashboard();
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded", initialize
        );
    } else {
        initialize();
    }
})();
