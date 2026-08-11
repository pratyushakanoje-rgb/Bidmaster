document.addEventListener("DOMContentLoaded", () => {

    const searchInput = document.getElementById("searchFeedback");
    const ratingFilter = document.getElementById("ratingFilter");
    const statusFilter = document.getElementById("statusFilter");
    const dateFilter = document.getElementById("dateFilter");

    const rows = document.querySelectorAll(".feedback-table tbody tr");

    function filterTable() {

        const search = searchInput.value.toLowerCase();
        const rating = ratingFilter.value;
        const status = statusFilter.value;

        rows.forEach(row => {

            const text = row.innerText.toLowerCase();

            const stars = row.querySelector(".stars").textContent.trim();
            const statusText = row.querySelector(".status").textContent.trim().toLowerCase();
            const dateText = row.cells[4].textContent.trim();

            let rowRating = "5";

            if (stars.includes("★★★★☆")) rowRating = "4";
            if (stars.includes("★★★☆☆")) rowRating = "3";
            if (stars.includes("★★☆☆☆")) rowRating = "2";
            if (stars.includes("★☆☆☆☆")) rowRating = "1";

            const searchMatch = text.includes(search);
            const ratingMatch = rating === "all" || rowRating === rating;
            const statusMatch = status === "all" || statusText === status;

            let dateMatch = true;

            if (dateFilter.value !== "") {

                const selected = new Date(dateFilter.value);
                const rowDate = new Date(dateText);

                dateMatch =
                    selected.toDateString() === rowDate.toDateString();
            }

            row.style.display =
                searchMatch && ratingMatch && statusMatch && dateMatch
                    ? ""
                    : "none";

        });

    }

    searchInput.addEventListener("keyup", filterTable);
    ratingFilter.addEventListener("change", filterTable);
    statusFilter.addEventListener("change", filterTable);
    dateFilter.addEventListener("change", filterTable);

    // View button

    document.querySelectorAll(".view-btn").forEach(btn => {

        btn.addEventListener("click", function () {

            const row = this.closest("tr");

            const user = row.querySelector("h4").innerText;
            const product = row.cells[1].innerText;
            const feedback = row.cells[3].innerText;

            alert(
                "Customer : " + user +
                "\n\nProduct : " + product +
                "\n\nFeedback :\n" + feedback
            );

        });

    });

    // Delete button

    document.querySelectorAll(".delete-btn").forEach(btn => {

        btn.addEventListener("click", function () {

            if (confirm("Delete this feedback?")) {

                this.closest("tr").remove();

            }

        });

    });

    // Export button

    document.querySelector(".export-btn").addEventListener("click", () => {

        alert("Feedback exported successfully.");

    });

    // Pagination

    document.querySelectorAll(".page-number").forEach(btn => {

        btn.addEventListener("click", () => {

            document
                .querySelectorAll(".page-number")
                .forEach(b => b.classList.remove("active"));

            btn.classList.add("active");

        });

    });

});