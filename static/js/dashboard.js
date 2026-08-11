document.addEventListener("DOMContentLoaded", function () {

    // ===============================
    // Card Hover Animation
    // ===============================
    const cards = document.querySelectorAll(".card");

    cards.forEach(card => {
        card.addEventListener("mouseenter", () => {
            card.style.transform = "translateY(-6px)";
        });

        card.addEventListener("mouseleave", () => {
            card.style.transform = "translateY(0)";
        });
    });

    // ===============================
    // Notification Bell
    // ===============================
    const notification = document.querySelector(".notification");

    if (notification) {

        notification.addEventListener("click", function (e) {

            e.preventDefault();

            alert("You have 3 new notifications.");

            const badge = document.querySelector(".badge");

            if (badge) {
                badge.style.display = "none";
            }

        });

    }

    // ===============================
    // Dashboard Graph Animation
    // ===============================

    const bars = document.querySelectorAll(".points span");

    bars.forEach((bar, index) => {

        const finalHeight = bar.style.height;

        bar.style.height = "0";

        setTimeout(() => {

            bar.style.transition = "height 1s ease";

            bar.style.height = finalHeight;

        }, index * 150);

    });

    // ===============================
    // Chart Dropdowns
    // ===============================

    const selects = document.querySelectorAll(".chart-header select");

    selects.forEach(select => {

        select.addEventListener("change", function () {

            alert("Showing: " + this.value);

        });

    });

    // ===============================
    // View All Links
    // ===============================

    const links = document.querySelectorAll(".panel-header a");

    links.forEach(link => {

        link.addEventListener("click", function (e) {

            e.preventDefault();

            alert("This feature will be connected to the database.");

        });

    });

    // ===============================
    // Auction Status Colors
    // ===============================

    document.querySelectorAll(".status").forEach(status => {

        const text = status.innerText.trim().toLowerCase();

        if (text === "live") {

            status.style.background = "#065f46";
            status.style.color = "#34d399";

        }

        if (text === "ended") {

            status.style.background = "#7f1d1d";
            status.style.color = "#f87171";

        }

    });

    // ===============================
    // Recent Activity Animation
    // ===============================

    const activities = document.querySelectorAll(".activity");

    activities.forEach((activity, index) => {

        activity.style.opacity = "0";
        activity.style.transform = "translateX(25px)";

        setTimeout(() => {

            activity.style.transition = "all .6s ease";
            activity.style.opacity = "1";
            activity.style.transform = "translateX(0)";

        }, index * 200);

    });

    // ===============================
    // Live Clock
    // ===============================

    const welcomeBox = document.querySelector(".welcome-box");

    if (welcomeBox) {

        const clock = document.createElement("p");
        clock.id = "dashboardClock";
        clock.style.marginTop = "8px";
        clock.style.color = "#94a3b8";

        welcomeBox.appendChild(clock);

        function updateClock() {

            const now = new Date();

            clock.innerHTML =
                now.toLocaleDateString() +
                " | " +
                now.toLocaleTimeString();

        }

        updateClock();

        setInterval(updateClock, 1000);

    }

});