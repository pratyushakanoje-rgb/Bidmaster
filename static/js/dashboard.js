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

    const notification =
        document.querySelector(".notification");

    if (notification) {

        notification.addEventListener("click", function (e) {

            /*
             * DO NOT SHOW THE OLD
             * "You have 3 new notifications"
             * ALERT.
             *
             * The notification bell now goes
             * directly to the real notification page.
             */

        });

    }


    // ===============================
    // Dashboard Graph Animation
    // ===============================

    const bars =
        document.querySelectorAll(".points span");

    bars.forEach((bar, index) => {

        const finalHeight =
            bar.style.height;

        bar.style.height = "0";

        setTimeout(() => {

            bar.style.transition =
                "height 1s ease";

            bar.style.height =
                finalHeight;

        }, index * 150);

    });


    // ===============================
    // Chart Dropdowns
    // ===============================

    const selects =
        document.querySelectorAll(
            ".chart-header select"
        );

    selects.forEach(select => {

        select.addEventListener(
            "change",
            function () {

                alert(
                    "Showing: " +
                    this.value
                );

            }
        );

    });


    // ===============================
    // View All Links
    // ===============================

    const links =
        document.querySelectorAll(
            ".panel-header a"
        );

    links.forEach(link => {

        link.addEventListener(
            "click",
            function (e) {

                e.preventDefault();

                alert(
                    "This feature will be connected to the database."
                );

            }
        );

    });


    // ===============================
    // Auction Status Colors
    // ===============================

    document
        .querySelectorAll(".status")
        .forEach(status => {

            const text =
                status.innerText
                    .trim()
                    .toLowerCase();


            if (text === "live") {

                status.style.background =
                    "#065f46";

                status.style.color =
                    "#34d399";

            }


            if (text === "ended") {

                status.style.background =
                    "#7f1d1d";

                status.style.color =
                    "#f87171";

            }

        });


    // ===============================
    // Recent Activity Animation
    // ===============================

    const activities =
        document.querySelectorAll(
            ".activity"
        );

    activities.forEach(
        (activity, index) => {

            activity.style.opacity = "0";

            activity.style.transform =
                "translateX(25px)";


            setTimeout(() => {

                activity.style.transition =
                    "all .6s ease";

                activity.style.opacity =
                    "1";

                activity.style.transform =
                    "translateX(0)";

            }, index * 200);

        }
    );


    // ===============================
    // Live Clock
    // ===============================

    const welcomeBox =
        document.querySelector(
            ".welcome-box"
        );

    if (welcomeBox) {

        const clock =
            document.createElement("p");

        clock.id =
            "dashboardClock";

        clock.style.marginTop =
            "8px";

        clock.style.color =
            "#94a3b8";


        welcomeBox.appendChild(clock);


        function updateClock() {

            const now =
                new Date();

            clock.innerHTML =
                now.toLocaleDateString() +
                " | " +
                now.toLocaleTimeString();

        }


        updateClock();

        setInterval(
            updateClock,
            1000
        );

    }


    // ==========================================
    // ADMIN NOTIFICATION CHECK
    // ==========================================

    function checkNotifications() {

        fetch("/admin/notification-status")

            .then(response => {

                if (!response.ok) {

                    throw new Error(
                        "Notification request failed"
                    );

                }

                return response.json();

            })

            .then(data => {

                const dot =
                    document.getElementById(
                        "notificationDot"
                    );


                // If the red dot doesn't exist
                // stop here.

                if (!dot) {

                    console.error(
                        "notificationDot element not found."
                    );

                    return;

                }


                // Debug message
                console.log(
                    "Unread notification:",
                    data.unread
                );


                // ==================================
                // SHOW RED DOT
                // ==================================

                if (data.unread === true) {

                    dot.style.display =
                        "block";

                }


                // ==================================
                // HIDE RED DOT
                // ==================================

                else {

                    dot.style.display =
                        "none";

                }

            })

            .catch(error => {

                console.error(
                    "Notification check error:",
                    error
                );

            });

    }


    // ==========================================
    // CHECK IMMEDIATELY
    // ==========================================

    checkNotifications();


    // ==========================================
    // CHECK EVERY 5 SECONDS
    // ==========================================

    setInterval(
        checkNotifications,
        5000
    );

});