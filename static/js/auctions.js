document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.querySelector(".search-auction input");
    const selects = document.querySelectorAll(".auction-toolbar select");
    const tableRows = document.querySelectorAll(".auction-table-section tbody tr");
    const viewButtons = document.querySelectorAll(".view-btn");

    // =============================
    // SEARCH + FILTER
    // =============================

    function filterAuctions() {

        const searchText = searchInput.value.toLowerCase();

        const category = selects[0].value.toLowerCase();
        const status = selects[1].value.toLowerCase();
        const sort = selects[2].value;

        let rows = Array.from(tableRows);

        rows.forEach(row => {

            const product = row.cells[1].textContent.toLowerCase();
            const seller = row.cells[2].textContent.toLowerCase();
            const id = row.cells[0].textContent.toLowerCase();

            const rowStatus = row.querySelector(".status")
                .textContent.toLowerCase();

            let show = true;

            // Search
            if (
                !product.includes(searchText) &&
                !seller.includes(searchText) &&
                !id.includes(searchText)
            ) {
                show = false;
            }

            // Category (simple text match)
            if (category !== "all categories") {

                if (!product.includes(category)) {
                    show = false;
                }

            }

            // Status
            if (status !== "all status") {

                if (rowStatus !== status) {
                    show = false;
                }

            }

            row.style.display = show ? "" : "none";

        });

        // =============================
        // SORTING
        // =============================

        const tbody = document.querySelector(".auction-table-section tbody");

        rows.sort((a, b) => {

            if (sort === "Newest") {

                return b.cells[0].textContent.localeCompare(a.cells[0].textContent);

            }

            if (sort === "Oldest") {

                return a.cells[0].textContent.localeCompare(b.cells[0].textContent);

            }

            if (sort === "Highest Bid") {

                const bidA = parseInt(a.cells[3].textContent.replace(/[₹,]/g, ""));
                const bidB = parseInt(b.cells[3].textContent.replace(/[₹,]/g, ""));

                return bidB - bidA;

            }

            return 0;

        });

        rows.forEach(row => tbody.appendChild(row));

    }

    searchInput.addEventListener("keyup", filterAuctions);

    selects.forEach(select => {

        select.addEventListener("change", filterAuctions);

    });

    // =============================
    // VIEW BUTTON
    // =============================

    viewButtons.forEach(btn => {

        btn.addEventListener("click", function () {

            const row = this.closest("tr");

            const id = row.cells[0].textContent;
            const product = row.cells[1].textContent;
            const seller = row.cells[2].textContent;
            const bid = row.cells[3].textContent;
            const endDate = row.cells[4].textContent;
            const status = row.cells[5].textContent;

            alert(
                "Auction Details\n\n" +
                "Auction ID : " + id +
                "\nProduct : " + product +
                "\nSeller : " + seller +
                "\nCurrent Bid : " + bid +
                "\nEnd Date : " + endDate +
                "\nStatus : " + status
            );

        });

    });

    // =============================
    // CARD ANIMATION
    // =============================

    const cards = document.querySelectorAll(".stats .card");

    cards.forEach((card, index) => {

        card.style.opacity = "0";
        card.style.transform = "translateY(20px)";

        setTimeout(() => {

            card.style.transition = "0.5s ease";
            card.style.opacity = "1";
            card.style.transform = "translateY(0)";

        }, index * 150);

    });

});