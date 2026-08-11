// ==============================
// Search Function
// ==============================

const searchInput = document.querySelector(".search-box input");
const rows = document.querySelectorAll(".payment-table tbody tr");

searchInput.addEventListener("keyup", function () {

    const value = this.value.toLowerCase();

    rows.forEach(row => {

        const text = row.innerText.toLowerCase();

        row.style.display = text.includes(value)
            ? ""
            : "none";

    });

});

// ==============================
// Status Filter
// ==============================

const statusFilter = document.querySelectorAll(".payment-filters select")[0];

statusFilter.addEventListener("change", function () {

    const status = this.value.toLowerCase();

    rows.forEach(row => {

        const rowStatus = row.querySelector(".status").innerText.toLowerCase();

        if (status === "all status" || rowStatus === status) {

            row.style.display = "";

        } else {

            row.style.display = "none";

        }

    });

});

// ==============================
// Method Filter
// ==============================

const methodFilter = document.querySelectorAll(".payment-filters select")[1];

methodFilter.addEventListener("change", function () {

    const method = this.value.toLowerCase();

    rows.forEach(row => {

        const rowMethod = row.querySelector(".method-badge").innerText.toLowerCase();

        if (method === "all methods" || rowMethod.includes(method)) {

            row.style.display = "";

        } else {

            row.style.display = "none";

        }

    });

});

// ==============================
// Payment Details Modal
// ==============================

const modal = document.getElementById("paymentModal");

const viewButtons = document.querySelectorAll(".view-btn");

const closeButtons = document.querySelectorAll(".close-modal, .close-btn");

viewButtons.forEach(button => {

    button.addEventListener("click", () => {

        modal.classList.add("active");

    });

});

closeButtons.forEach(button => {

    button.addEventListener("click", () => {

        modal.classList.remove("active");

    });

});

window.addEventListener("click", function (e) {

    if (e.target === modal) {

        modal.classList.remove("active");

    }

});

// ==============================
// Export Button
// ==============================

const exportBtn = document.querySelector(".export-btn");

exportBtn.addEventListener("click", function () {

    alert("Payment report exported successfully!");

});

// ==============================
// Pagination Buttons
// ==============================

const pageButtons = document.querySelectorAll(".page-btn");

pageButtons.forEach(button => {

    button.addEventListener("click", function () {

        pageButtons.forEach(btn => btn.classList.remove("active"));

        if (
            this.innerText !== "Previous" &&
            this.innerText !== "Next"
        ) {

            this.classList.add("active");

        }

    });

});