// =========================================================
// BIDMASTER ADMIN AUCTIONS PAGE
// =========================================================

document.addEventListener("DOMContentLoaded", function () {


    // =====================================================
    // ELEMENTS
    // =====================================================

    const searchInput =
        document.getElementById("auctionSearch");

    const categoryFilter =
        document.getElementById("categoryFilter");

    const statusFilter =
        document.getElementById("statusFilter");

    const sortFilter =
        document.getElementById("sortFilter");

    const tableBody =
        document.getElementById("auctionTableBody");

    const detailsPanel =
        document.querySelector(".product-details");

    const closeDetails =
        document.querySelector(".close-details");

    const noAuctionsRow =
        document.getElementById("noAuctionsRow");



    // =====================================================
    // GET REAL AUCTION ROWS
    // =====================================================

    function getAuctionRows() {

        return Array.from(
            tableBody.querySelectorAll(
                "tr[data-auction-id]"
            )
        );

    }



    // =====================================================
    // DATABASE IMAGE PATH HANDLER
    //
    // DB examples:
    //
    // image/abc123.jpg
    //
    // Browser needs:
    //
    // /static/image/abc123.jpg
    // =====================================================

    function getImageUrl(imagePath) {

        if (!imagePath) {
            return "";
        }

        let path =
            String(imagePath).trim();

        if (!path) {
            return "";
        }


        // Already complete URL

        if (
            path.startsWith("http://") ||
            path.startsWith("https://")
        ) {

            return path;

        }


        // Already /static/...

        if (
            path.startsWith("/static/")
        ) {

            return path;

        }


        // static/...

        if (
            path.startsWith("static/")
        ) {

            return "/" + path;

        }


        // Remove starting slash

        if (
            path.startsWith("/")
        ) {

            path =
                path.substring(1);

        }


        return "/static/" + path;

    }



    // =====================================================
    // LOAD ALL DATABASE IMAGES
    // =====================================================

    function loadDatabaseImages() {

        const rows =
            getAuctionRows();


        rows.forEach(function (row) {


            // ---------------------------------------------
            // PRODUCT IMAGE
            // ---------------------------------------------

            const productImage =
                row.querySelector(
                    ".auction-product-image"
                );

            if (productImage) {

                const imagePath =
                    productImage.dataset.dbImage;

                const imageUrl =
                    getImageUrl(imagePath);

                if (imageUrl) {

                    productImage.src =
                        imageUrl;

                }

            }



            // ---------------------------------------------
            // SELLER IMAGE
            // ---------------------------------------------

            const sellerImage =
                row.querySelector(
                    ".seller-profile-image"
                );

            if (sellerImage) {

                const imagePath =
                    sellerImage.dataset.dbImage;

                const imageUrl =
                    getImageUrl(imagePath);

                if (imageUrl) {

                    sellerImage.src =
                        imageUrl;

                }

            }

        });

    }



    // =====================================================
    // FORMAT CURRENCY
    // =====================================================

    function formatCurrency(value) {

        if (
            value === null ||
            value === undefined ||
            value === "" ||
            value === "—"
        ) {

            return "—";

        }


        const number =
            parseFloat(
                String(value)
                    .replace(/[₹,\s]/g, "")
            );


        if (isNaN(number)) {

            return "—";

        }


        return "₹" +
            number.toLocaleString(
                "en-IN",
                {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2
                }
            );

    }



    // =====================================================
    // NORMALIZE STATUS
    //
    // DATABASE:
    //
    // Live
    // Ended
    // Draft
    // Cancelled
    //
    // UI:
    //
    // Live
    // Completed
    // Pending
    // =====================================================

    function normalizeStatus(status) {

        const value =
            String(status || "")
                .trim()
                .toLowerCase();


        if (value === "live") {

            return "live";

        }


        if (value === "ended") {

            return "completed";

        }


        if (value === "draft") {

            return "pending";

        }


        return value;

    }



    // =====================================================
    // GET BID AMOUNT
    // =====================================================

    function getBidAmount(row) {

        const dataBid =
            row.dataset.currentBid;


        if (
            dataBid &&
            dataBid !== "None"
        ) {

            const value =
                parseFloat(
                    String(dataBid)
                        .replace(/[₹,\s]/g, "")
                );


            if (!isNaN(value)) {

                return value;

            }

        }


        // Fallback to table cell

        if (row.cells[4]) {

            const value =
                parseFloat(
                    row.cells[4]
                        .innerText
                        .replace(/[₹,\s—-]/g, "")
                );


            if (!isNaN(value)) {

                return value;

            }

        }


        return 0;

    }



    // =====================================================
    // SEARCH + FILTER + SORT
    // =====================================================

    function filterAuctions() {

        const rows =
            getAuctionRows();


        const searchValue =
            searchInput
                ? searchInput.value
                    .trim()
                    .toLowerCase()
                : "";


        const categoryValue =
            categoryFilter
                ? categoryFilter.value
                    .trim()
                    .toLowerCase()
                : "all categories";


        const statusValue =
            statusFilter
                ? statusFilter.value
                    .trim()
                    .toLowerCase()
                : "all status";


        const sortValue =
            sortFilter
                ? sortFilter.value
                    .trim()
                : "Sort By";


        // =================================================
        // FILTER
        // =================================================

        rows.forEach(function (row) {

            let show =
                true;


            // ---------------------------------------------
            // SEARCH
            // ---------------------------------------------

            if (searchValue) {

                const title =
                    String(
                        row.dataset.title || ""
                    ).toLowerCase();

                const seller =
                    String(
                        row.dataset.seller || ""
                    ).toLowerCase();

                const auctionId =
                    String(
                        row.dataset.auctionId || ""
                    ).toLowerCase();

                const category =
                    String(
                        row.dataset.category || ""
                    ).toLowerCase();


                const searchableText =
                    title +
                    " " +
                    seller +
                    " " +
                    auctionId +
                    " " +
                    category;


                if (
                    !searchableText.includes(
                        searchValue
                    )
                ) {

                    show = false;

                }

            }



            // ---------------------------------------------
            // CATEGORY
            // ---------------------------------------------

            const rowCategory =
                String(
                    row.dataset.category || ""
                ).toLowerCase();


            if (
                categoryValue !==
                "all categories"
            ) {

                if (
                    rowCategory !==
                    categoryValue
                ) {

                    show = false;

                }

            }



            // ---------------------------------------------
            // STATUS
            // ---------------------------------------------

            const rowStatus =
                normalizeStatus(
                    row.dataset.status
                );


            if (
                statusValue !==
                "all status"
            ) {

                if (
                    rowStatus !==
                    statusValue
                ) {

                    show = false;

                }

            }


            row.dataset.filtered =
                show ? "true" : "false";

            row.style.display =
                show ? "" : "none";

        });



        // =================================================
        // SORT
        // =================================================

        sortRows(sortValue);


        // =================================================
        // UPDATE COUNT
        // =================================================

        updateShowingCount();

    }



    // =====================================================
    // SORT ROWS
    // =====================================================

    function sortRows(sortValue) {

        const rows =
            getAuctionRows();


        let visibleRows =
            rows.filter(function (row) {

                return (
                    row.dataset.filtered !==
                    "false"
                );

            });


        // ---------------------------------------------
        // NEWEST
        // ---------------------------------------------

        if (
            sortValue === "Newest"
        ) {

            visibleRows.sort(
                function (a, b) {

                    return (
                        new Date(
                            b.dataset.created ||
                            "1970-01-01"
                        )
                        -
                        new Date(
                            a.dataset.created ||
                            "1970-01-01"
                        )
                    );

                }
            );

        }


        // ---------------------------------------------
        // OLDEST
        // ---------------------------------------------

        else if (
            sortValue === "Oldest"
        ) {

            visibleRows.sort(
                function (a, b) {

                    return (
                        new Date(
                            a.dataset.created ||
                            "1970-01-01"
                        )
                        -
                        new Date(
                            b.dataset.created ||
                            "1970-01-01"
                        )
                    );

                }
            );

        }


        // ---------------------------------------------
        // HIGHEST BID
        // ---------------------------------------------

        else if (
            sortValue === "Highest Bid"
        ) {

            visibleRows.sort(
                function (a, b) {

                    return (
                        getBidAmount(b)
                        -
                        getBidAmount(a)
                    );

                }
            );

        }


        // ---------------------------------------------
        // ENDING SOON
        // ---------------------------------------------

        else if (
            sortValue === "Ending Soon"
        ) {

            visibleRows.sort(
                function (a, b) {

                    return (
                        new Date(
                            a.dataset.endingDate ||
                            "9999-12-31"
                        )
                        -
                        new Date(
                            b.dataset.endingDate ||
                            "9999-12-31"
                        )
                    );

                }
            );

        }


        // =================================================
        // RE-INSERT ONLY VISIBLE ROWS
        // =================================================

        visibleRows.forEach(
            function (row) {

                tableBody.appendChild(row);

            }
        );


        // =================================================
        // PUT HIDDEN ROWS AFTER VISIBLE ROWS
        // =================================================

        rows
            .filter(function (row) {

                return (
                    row.dataset.filtered ===
                    "false"
                );

            })
            .forEach(function (row) {

                tableBody.appendChild(row);

            });


        // Keep no-results row at bottom

        if (noAuctionsRow) {

            tableBody.appendChild(
                noAuctionsRow
            );

        }

    }



    // =====================================================
    // UPDATE SHOWING COUNT
    // =====================================================

    function updateShowingCount() {

        const rows =
            getAuctionRows();


        const visibleRows =
            rows.filter(function (row) {

                return (
                    row.style.display !==
                    "none"
                );

            });


        const countElement =
            document.querySelector(
                ".showing-count"
            );


        const totalElement =
            document.querySelector(
                ".total-count"
            );


        if (countElement) {

            countElement.innerText =
                visibleRows.length;

        }


        if (totalElement) {

            totalElement.innerText =
                rows.length;

        }


        if (noAuctionsRow) {

            if (
                visibleRows.length === 0
            ) {

                noAuctionsRow.style.display =
                    "";

            } else {

                noAuctionsRow.style.display =
                    "none";

            }

        }

    }



    // =====================================================
    // VIEW AUCTION DETAILS
    // =====================================================

    document
        .querySelectorAll(".view-btn")
        .forEach(function (button) {


            button.addEventListener(
                "click",
                function () {


                    const row =
                        this.closest("tr");


                    if (
                        !row ||
                        !detailsPanel
                    ) {

                        return;

                    }


                    // -------------------------------------
                    // GET DATABASE DATA
                    // -------------------------------------

                    const auctionId =
                        row.dataset.auctionId ||
                        "";

                    const title =
                        row.dataset.title ||
                        "Unknown Auction";

                    const seller =
                        row.dataset.seller ||
                        "Unknown Seller";

                    const category =
                        row.dataset.category ||
                        "Other";

                    const description =
                        row.dataset.description ||
                        "No description available.";

                    const imagePath =
                        row.dataset.image ||
                        "";

                    const startPrice =
                        row.dataset.startPrice ||
                        0;

                    const currentBid =
                        row.dataset.currentBid ||
                        0;

                    const endingDate =
                        row.dataset.endingDate ||
                        "";

                    const highestBidder =
                        row.dataset.highestBidder ||
                        "";

                    const status =
                        row.dataset.status ||
                        "";



                    // -------------------------------------
                    // DETAILS IMAGE
                    // -------------------------------------

                    const detailsImage =
                        detailsPanel.querySelector(
                            ".details-product-image"
                        );


                    if (detailsImage) {

                        const imageUrl =
                            getImageUrl(
                                imagePath
                            );


                        if (imageUrl) {

                            detailsImage.src =
                                imageUrl;

                        } else {

                            detailsImage.removeAttribute(
                                "src"
                            );

                        }


                        detailsImage.alt =
                            title;

                    }



                    // -------------------------------------
                    // TITLE
                    // -------------------------------------

                    const titleElement =
                        detailsPanel.querySelector(
                            ".details-product-name"
                        );


                    if (titleElement) {

                        titleElement.innerText =
                            title;

                    }



                    // -------------------------------------
                    // AUCTION ID
                    // -------------------------------------

                    const idElement =
                        detailsPanel.querySelector(
                            ".details-product-id"
                        );


                    if (idElement) {

                        idElement.innerText =
                            "#AUC-" +
                            auctionId;

                    }



                    // -------------------------------------
                    // SELLER
                    // -------------------------------------

                    const sellerElement =
                        detailsPanel.querySelector(
                            ".details-seller"
                        );


                    if (sellerElement) {

                        sellerElement.innerText =
                            seller;

                    }



                    // -------------------------------------
                    // CATEGORY
                    // -------------------------------------

                    const categoryElement =
                        detailsPanel.querySelector(
                            ".details-category"
                        );


                    if (categoryElement) {

                        categoryElement.innerText =
                            category;

                    }



                    // -------------------------------------
                    // DESCRIPTION
                    // -------------------------------------

                    const descriptionElement =
                        detailsPanel.querySelector(
                            ".details-description"
                        );


                    if (descriptionElement) {

                        descriptionElement.innerText =
                            description;

                    }



                    // -------------------------------------
                    // START PRICE
                    // -------------------------------------

                    const startPriceElement =
                        detailsPanel.querySelector(
                            ".details-start-price"
                        );


                    if (startPriceElement) {

                        startPriceElement.innerText =
                            formatCurrency(
                                startPrice
                            );

                    }



                    // -------------------------------------
                    // CURRENT BID
                    // -------------------------------------

                    const currentBidElement =
                        detailsPanel.querySelector(
                            ".details-current-bid"
                        );


                    if (currentBidElement) {

                        if (
                            !currentBid ||
                            currentBid === "0" ||
                            currentBid === "None"
                        ) {

                            currentBidElement.innerText =
                                "—";

                        } else {

                            currentBidElement.innerText =
                                formatCurrency(
                                    currentBid
                                );

                        }

                    }



                    // -------------------------------------
                    // END DATE
                    // -------------------------------------

                    const endingElement =
                        detailsPanel.querySelector(
                            ".details-ending-date"
                        );


                    if (endingElement) {

                        endingElement.innerText =
                            formatDate(
                                endingDate
                            );

                    }



                    // -------------------------------------
                    // HIGHEST BIDDER
                    // -------------------------------------

                    const highestBidderElement =
                        detailsPanel.querySelector(
                            ".details-highest-bidder"
                        );


                    if (highestBidderElement) {

                        highestBidderElement.innerText =
                            highestBidder ||
                            "No bids yet";

                    }



                    // -------------------------------------
                    // STATUS BADGE
                    // -------------------------------------

                    const statusElement =
                        detailsPanel.querySelector(
                            ".details-status"
                        );


                    if (statusElement) {

                        let displayStatus =
                            status;


                        if (
                            status === "Ended"
                        ) {

                            displayStatus =
                                "Completed";

                        }

                        else if (
                            status === "Draft"
                        ) {

                            displayStatus =
                                "Pending";

                        }


                        statusElement.innerText =
                            displayStatus;


                        statusElement.className =
                            "status details-status";


                        const normalized =
                            normalizeStatus(
                                status
                            );


                        if (
                            normalized ===
                            "live"
                        ) {

                            statusElement.classList.add(
                                "active"
                            );

                        }

                        else if (
                            normalized ===
                            "completed"
                        ) {

                            statusElement.classList.add(
                                "sold"
                            );

                        }

                        else if (
                            normalized ===
                            "pending"
                        ) {

                            statusElement.classList.add(
                                "pending"
                            );

                        }

                        else {

                            statusElement.classList.add(
                                "expired"
                            );

                        }

                    }



                    // -------------------------------------
                    // OPEN PANEL
                    // -------------------------------------

                    detailsPanel.classList.add(
                        "active"
                    );

                }
            );

        });



    // =====================================================
    // FORMAT DATE
    // =====================================================

    function formatDate(dateValue) {

        if (
            !dateValue ||
            dateValue === "None"
        ) {

            return "—";

        }


        const date =
            new Date(dateValue);


        if (
            isNaN(date.getTime())
        ) {

            return String(dateValue);

        }


        return date.toLocaleString(
            "en-IN",
            {
                day: "2-digit",
                month: "short",
                year: "numeric",
                hour: "2-digit",
                minute: "2-digit"
            }
        );

    }



    // =====================================================
    // CLOSE DETAILS PANEL
    // =====================================================

    if (
        closeDetails &&
        detailsPanel
    ) {

        closeDetails.addEventListener(
            "click",
            function () {

                detailsPanel.classList.remove(
                    "active"
                );

            }
        );

    }



    // =====================================================
    // CLOSE PANEL WITH ESCAPE
    // =====================================================

    document.addEventListener(
        "keydown",
        function (event) {

            if (
                event.key === "Escape" &&
                detailsPanel
            ) {

                detailsPanel.classList.remove(
                    "active"
                );

            }

        }
    );



    // =====================================================
    // EDIT AUCTION
    //
    // UI ONLY FOR NOW
    // =====================================================

    document
        .querySelectorAll(".edit-btn")
        .forEach(function (button) {


            button.addEventListener(
                "click",
                function () {


                    const row =
                        this.closest("tr");


                    if (!row) {
                        return;
                    }


                    const auctionId =
                        row.dataset.auctionId;


                    alert(
                        "Edit Auction feature for Auction #" +
                        auctionId +
                        " will be connected next."
                    );

                }
            );

        });




    // =====================================================
    // PAGINATION BUTTONS
    //
    // VISUAL ONLY
    // =====================================================

    document
        .querySelectorAll(".page-btn")
        .forEach(function (button) {


            button.addEventListener(
                "click",
                function () {


                    const text =
                        this.innerText
                            .trim();


                    if (
                        text.includes("Previous") ||
                        text.includes("Next")
                    ) {

                        return;

                    }


                    document
                        .querySelectorAll(".page-btn")
                        .forEach(
                            function (btn) {

                                btn.classList.remove(
                                    "active"
                                );

                            }
                        );


                    this.classList.add(
                        "active"
                    );

                }
            );

        });



    // =====================================================
    // SEARCH EVENT
    // =====================================================

    if (searchInput) {

        searchInput.addEventListener(
            "input",
            filterAuctions
        );

    }



    // =====================================================
    // CATEGORY EVENT
    // =====================================================

    if (categoryFilter) {

        categoryFilter.addEventListener(
            "change",
            filterAuctions
        );

    }



    // =====================================================
    // STATUS EVENT
    // =====================================================

    if (statusFilter) {

        statusFilter.addEventListener(
            "change",
            filterAuctions
        );

    }



    // =====================================================
    // SORT EVENT
    // =====================================================

    if (sortFilter) {

        sortFilter.addEventListener(
            "change",
            filterAuctions
        );

    }



    // =====================================================
    // INITIAL LOAD
    // =====================================================

    loadDatabaseImages();

    filterAuctions();


});

/* =====================================================
   AUCTION TABLE PAGINATION
   Maximum 5 auctions per page
===================================================== */

document.addEventListener("DOMContentLoaded", function () {

    const table = document.querySelector(".products-table");
    const tableBody = table ? table.querySelector("tbody") : null;

    const pagination = document.querySelector(".pagination");
    const showingCount = document.querySelector(".showing-count");
    const totalCount = document.querySelector(".total-count");

    if (!tableBody || !pagination) {
        console.log("Pagination: table or pagination not found.");
        return;
    }

    // Maximum number of auctions on one page
    const rowsPerPage = 5;

    // Get all auction rows
    const allRows = Array.from(tableBody.querySelectorAll("tr"));

    const totalRows = allRows.length;

    // Calculate number of pages
    const totalPages = Math.ceil(totalRows / rowsPerPage);

    let currentPage = 1;


    /* =====================================================
       SHOW REQUIRED ROWS
    ===================================================== */

    function showPage(page) {

        currentPage = page;

        // Make sure page stays within valid range
        if (currentPage < 1) {
            currentPage = 1;
        }

        if (currentPage > totalPages) {
            currentPage = totalPages;
        }

        // Hide all rows first
        allRows.forEach(function (row) {
            row.style.display = "none";
        });


        // Calculate starting and ending row
        const startIndex = (currentPage - 1) * rowsPerPage;
        const endIndex = Math.min(
            startIndex + rowsPerPage,
            totalRows
        );


        // Show only 5 rows
        for (let i = startIndex; i < endIndex; i++) {
            allRows[i].style.display = "";
        }


        /* =====================================================
           UPDATE SHOWING COUNT
        ===================================================== */

        if (showingCount) {

            const showingStart = totalRows === 0
                ? 0
                : startIndex + 1;

            const showingEnd = endIndex;

            showingCount.textContent =
                showingStart === 0
                    ? 0
                    : showingEnd - showingStart + 1;
        }


        if (totalCount) {
            totalCount.textContent = totalRows;
        }


        // Rebuild pagination buttons
        createPagination();
    }


    /* =====================================================
       CREATE PAGINATION BUTTONS
    ===================================================== */

    function createPagination() {

        pagination.innerHTML = "";


        /* -----------------------------
           PREVIOUS BUTTON
        ----------------------------- */

        const previousButton = document.createElement("button");

        previousButton.type = "button";
        previousButton.className = "page-btn";
        previousButton.innerHTML =
            '<i class="fas fa-angle-left"></i> Previous';

        previousButton.disabled = currentPage === 1;

        previousButton.addEventListener("click", function () {

            if (currentPage > 1) {
                showPage(currentPage - 1);
            }

        });

        pagination.appendChild(previousButton);


        /* -----------------------------
           PAGE NUMBERS
        ----------------------------- */

        for (let page = 1; page <= totalPages; page++) {

            const pageButton = document.createElement("button");

            pageButton.type = "button";
            pageButton.className = "page-btn";

            pageButton.textContent = page;


            if (page === currentPage) {
                pageButton.classList.add("active");
            }


            pageButton.addEventListener("click", function () {

                showPage(page);

            });


            pagination.appendChild(pageButton);
        }


        /* -----------------------------
           NEXT BUTTON
        ----------------------------- */

        const nextButton = document.createElement("button");

        nextButton.type = "button";
        nextButton.className = "page-btn";

        nextButton.innerHTML =
            'Next <i class="fas fa-angle-right"></i>';

        nextButton.disabled = currentPage === totalPages;


        nextButton.addEventListener("click", function () {

            if (currentPage < totalPages) {
                showPage(currentPage + 1);
            }

        });


        pagination.appendChild(nextButton);
    }


    /* =====================================================
       INITIAL LOAD
    ===================================================== */

    if (totalRows > 0) {
        showPage(1);
    } else {

        // No auctions
        if (showingCount) {
            showingCount.textContent = "0";
        }

        if (totalCount) {
            totalCount.textContent = "0";
        }

        pagination.innerHTML = "";
    }

});