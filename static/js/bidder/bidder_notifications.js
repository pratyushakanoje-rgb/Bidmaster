document.addEventListener("DOMContentLoaded", () => {

    const cards = document.querySelectorAll(".notification-card");
    const markAllBtn = document.querySelector(".mark-btn");
    const countText = document.querySelector(".notification-count span");

    const tabs = document.querySelectorAll(".tab-btn");

    // -------------------------
    // Update Unread Counter
    // -------------------------

    function updateUnreadCount() {

        const unread = document.querySelectorAll(".notification-card.unread").length;

        countText.textContent = `${unread} Unread`;

        const unreadTab = tabs[1];

        if (unreadTab.querySelector("span")) {
            unreadTab.querySelector("span").textContent = unread;
        }

    }

    updateUnreadCount();

    // -------------------------
    // Mark Single Notification Read
    // -------------------------

    document.querySelectorAll(".action-btn").forEach(button => {

        if (!button.classList.contains("delete")) {

            button.addEventListener("click", function () {

                const card = this.closest(".notification-card");

                card.classList.remove("unread");

                this.remove();

                updateUnreadCount();

            });

        }

    });

    // -------------------------
    // Delete Notification
    // -------------------------

    document.querySelectorAll(".delete").forEach(button => {

        button.addEventListener("click", function () {

            const card = this.closest(".notification-card");

            card.style.opacity = "0";
            card.style.transform = "translateX(80px)";

            setTimeout(() => {

                card.remove();

                updateUnreadCount();

            }, 300);

        });

    });

    // -------------------------
    // Mark All Read
    // -------------------------

    markAllBtn.addEventListener("click", () => {

        document.querySelectorAll(".notification-card.unread").forEach(card => {

            card.classList.remove("unread");

            const readBtn = card.querySelector(".action-btn:not(.delete)");

            if (readBtn) {

                readBtn.remove();

            }

        });

        updateUnreadCount();

    });

    // -------------------------
    // Filter Tabs
    // -------------------------

    tabs.forEach(tab => {

        tab.addEventListener("click", () => {

            tabs.forEach(btn => btn.classList.remove("active"));

            tab.classList.add("active");

            const filter = tab.textContent.trim().toLowerCase();

            cards.forEach(card => {

                if (filter.startsWith("all")) {

                    card.style.display = "flex";

                }

                else if (filter.startsWith("unread")) {

                    card.style.display =
                        card.classList.contains("unread")
                            ? "flex"
                            : "none";

                }

                else {

                    card.style.display =
                        card.classList.contains("unread")
                            ? "none"
                            : "flex";

                }

            });

        });

    });

});