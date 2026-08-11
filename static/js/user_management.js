document.addEventListener("DOMContentLoaded", () => {

    // ===========================
    // Search Users
    // ===========================

    const searchInput = document.querySelector(".user-toolbar input");
    const tables = document.querySelectorAll(".user-table");

    searchInput.addEventListener("keyup", function () {

        const value = this.value.toLowerCase();

        tables.forEach(table => {

            const rows = table.querySelectorAll("tr");

            rows.forEach((row, index) => {

                if (index === 0) return; // Skip heading

                const text = row.innerText.toLowerCase();

                row.style.display =
                    text.includes(value) ? "" : "none";

            });

        });

    });

    // ===========================
    // Filter by Role
    // ===========================

    const roleFilter = document.querySelectorAll(".user-toolbar select")[0];

    roleFilter.addEventListener("change", function () {

        const role = this.value.toLowerCase();

        const pendingRows =
            document.querySelectorAll(".pending-panel .user-table tr");

        const recentRows =
            document.querySelectorAll(".recent-users .user-table tr");

        [...pendingRows, ...recentRows].forEach((row, index) => {

            if (index === 0) return;

            if (role === "all roles") {
                row.style.display = "";
                return;
            }

            const rowRole =
                row.cells[2].innerText.toLowerCase();

            row.style.display =
                rowRole.includes(role) ? "" : "none";

        });

    });

    // ===========================
    // Filter by Status
    // ===========================

    const statusFilter = document.querySelectorAll(".user-toolbar select")[1];

    statusFilter.addEventListener("change", function () {

        const status = this.value.toLowerCase();

        document.querySelectorAll(".user-table tr").forEach((row, index) => {

            if (index === 0) return;

            const badge = row.querySelector("span");

            if (!badge) return;

            const text = badge.innerText.toLowerCase();

            if (status === "all status") {

                row.style.display = "";

            } else {

                row.style.display =
                    text.includes(status) ? "" : "none";

            }

        });

    });

    // ===========================
    // Approve User
    // ===========================

    document.querySelectorAll(".approve-btn").forEach(button => {

        button.addEventListener("click", function () {

            const statusCell =
                this.closest("tr").querySelector("td:nth-child(5)");

            statusCell.innerHTML =
                '<span class="active-status">Approved</span>';

        });

    });

    // ===========================
    // Reject User
    // ===========================

    document.querySelectorAll(".reject-btn").forEach(button => {

        button.addEventListener("click", function () {

            const statusCell =
                this.closest("tr").querySelector("td:nth-child(5)");

            statusCell.innerHTML =
                '<span class="blocked-status">Rejected</span>';

        });

    });
// ===========================
// Seller View All Button
// ===========================

document.querySelectorAll(".add-btn")[0].addEventListener("click", () => {

    alert("Showing all sellers...");

});

// ===========================
// Bidder View All Button
// ===========================

document.querySelectorAll(".add-btn")[1].addEventListener("click", () => {

    alert("Showing all bidders...");

});

// ===========================
// Pending Users View All
// ===========================
function approveAllUsers() {
    if (confirm("Are you sure you want to approve all pending users?")) {
        window.location.href = "/approve_all_users";
    }
}

// ===========================
// Recently Registered Users View All
// ===========================






});