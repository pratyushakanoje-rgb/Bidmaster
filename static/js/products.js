// ===============================
// PRODUCTS PAGE JAVASCRIPT
// ===============================

document.addEventListener("DOMContentLoaded", () => {

    // ===============================
    // Search Products
    // ===============================

    const searchInput = document.querySelector(".search-box input");
    const tableRows = document.querySelectorAll(".products-table tbody tr");

    if (searchInput) {

        searchInput.addEventListener("keyup", function () {

            const value = this.value.toLowerCase();

            tableRows.forEach(row => {

                row.style.display =
                    row.innerText.toLowerCase().includes(value)
                        ? ""
                        : "none";

            });

        });

    }

    // ===============================
    // Category Filter
    // ===============================

    const categoryFilter = document.querySelectorAll(".product-filters select")[0];

    if (categoryFilter) {

        categoryFilter.addEventListener("change", function () {

            const value = this.value.toLowerCase();

            tableRows.forEach(row => {

                const category =
                    row.cells[2].innerText.toLowerCase();

                if (
                    value === "all categories" ||
                    category === value
                ) {

                    row.style.display = "";

                } else {

                    row.style.display = "none";

                }

            });

        });

    }

    // ===============================
    // Status Filter
    // ===============================

    const statusFilter = document.querySelectorAll(".product-filters select")[1];

    if (statusFilter) {

        statusFilter.addEventListener("change", function () {

            const value = this.value.toLowerCase();

            tableRows.forEach(row => {

                const status =
                    row.querySelector(".status").innerText.toLowerCase();

                if (
                    value === "all status" ||
                    status === value
                ) {

                    row.style.display = "";

                } else {

                    row.style.display = "none";

                }

            });

        });

    }

    // ===============================
    // Product Details Panel
    // ===============================

    const detailsPanel = document.querySelector(".product-details");

    document.querySelectorAll(".view-btn").forEach(button => {

        button.addEventListener("click", () => {

            detailsPanel.classList.add("active");

        });

    });

    const closeBtn = document.querySelector(".close-details");

    if (closeBtn) {

        closeBtn.addEventListener("click", () => {

            detailsPanel.classList.remove("active");

        });

    }

    // ===============================
    // Add Product
    // ===============================

    const addBtn = document.querySelector(".add-product-btn");

    if (addBtn) {

        addBtn.addEventListener("click", () => {

            alert("Add Product feature coming soon.");

        });

    }

    // ===============================
    // Edit Product
    // ===============================

    document.querySelectorAll(".edit-btn").forEach(button => {

        button.addEventListener("click", () => {

            alert("Edit Product feature coming soon.");

        });

    });

    // ===============================
    // Delete Product
    // ===============================

    document.querySelectorAll(".delete-btn").forEach(button => {

        button.addEventListener("click", () => {

            if (confirm("Are you sure you want to delete this product?")) {

                button.closest("tr").remove();

            }

        });

    });

    // ===============================
    // Reset Filters
    // ===============================

    const resetBtn = document.querySelector(".reset-btn");

    if (resetBtn) {

        resetBtn.addEventListener("click", () => {

            searchInput.value = "";

            categoryFilter.selectedIndex = 0;

            statusFilter.selectedIndex = 0;

            tableRows.forEach(row => {

                row.style.display = "";

            });

        });

    }

    // ===============================
    // Filter Button
    // ===============================

    const filterBtn = document.querySelector(".filter-btn");

    if (filterBtn) {

        filterBtn.addEventListener("click", () => {

            alert("Filters applied.");

        });

    }

    // ===============================
    // Pagination
    // ===============================

    document.querySelectorAll(".page-btn").forEach(btn => {

        btn.addEventListener("click", function () {

            if (
                this.innerText.includes("Previous") ||
                this.innerText.includes("Next")
            ) return;

            document.querySelectorAll(".page-btn").forEach(b => {

                b.classList.remove("active");

            });

            this.classList.add("active");

        });

    });

});