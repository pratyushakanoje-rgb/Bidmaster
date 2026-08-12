/* =========================================================
   BIDMASTER - BROWSE AUCTIONS
   Database Compatible
========================================================= */

document.addEventListener("DOMContentLoaded", function () {


    /* =====================================================
       SIDEBAR TOGGLE
    ===================================================== */

    const menuBtn = document.getElementById("menu-btn");
    const sidebar = document.querySelector(".sidebar");

    if (menuBtn && sidebar) {

        menuBtn.addEventListener("click", function () {

            sidebar.classList.toggle("active");

        });

    }



    /* =====================================================
       GET ELEMENTS
    ===================================================== */

    const searchInput =
        document.getElementById("auction-search");

    const auctionGrid =
        document.getElementById("auction-grid");

    const sortSelect =
        document.getElementById("sort-select");

    const priceRange =
        document.getElementById("price-range");

    const priceValue =
        document.getElementById("price-value");

    const applyBtn =
        document.querySelector(".apply-btn");

    const resetBtn =
        document.querySelector(".reset-btn");

    const auctionCards =
        Array.from(
            document.querySelectorAll(".auction-card")
        );

    const categoryCheckboxes =
        document.querySelectorAll(".category-filter");

    const statusRadios =
        document.querySelectorAll(
            'input[name="status"]'
        );



    /* =====================================================
       PRICE FORMATTER
    ===================================================== */

    function formatIndianCurrency(value) {

        value = Number(value) || 0;

        return new Intl.NumberFormat("en-IN", {
            maximumFractionDigits: 0
        }).format(value);

    }



    /* =====================================================
       PRICE RANGE DISPLAY
    ===================================================== */

    function updatePriceText() {

        if (!priceRange || !priceValue) {
            return;
        }

        const value =
            Number(priceRange.value);

        priceValue.textContent =
            "Up to ₹" + formatIndianCurrency(value);

    }


    if (priceRange) {

        priceRange.addEventListener(
            "input",
            updatePriceText
        );

        updatePriceText();

    }



    /* =====================================================
       GET SELECTED CATEGORIES
    ===================================================== */

    function getSelectedCategories() {

        const selected = [];

        categoryCheckboxes.forEach(function (checkbox) {

            if (checkbox.checked) {

                selected.push(
                    checkbox.value
                        .trim()
                        .toLowerCase()
                );

            }

        });

        return selected;

    }



    /* =====================================================
       GET SELECTED STATUS
    ===================================================== */

    function getSelectedStatus() {

        let selectedStatus = "";

        statusRadios.forEach(function (radio) {

            if (radio.checked) {

                selectedStatus =
                    radio.value
                        .trim()
                        .toLowerCase();

            }

        });

        return selectedStatus;

    }



    /* =====================================================
       SEARCH + FILTER
    ===================================================== */

    function filterAuctions() {

        const searchValue =
            searchInput
                ? searchInput.value
                    .trim()
                    .toLowerCase()
                : "";

        const selectedCategories =
            getSelectedCategories();

        const selectedStatus =
            getSelectedStatus();

        const maxPrice =
            priceRange
                ? Number(priceRange.value)
                : Infinity;


        auctionCards.forEach(function (card) {


            /* =============================================
               DATABASE VALUES
            ============================================= */

            const title =
                card.dataset.title || "";

            const category =
                card.dataset.category || "";

            const status =
                card.dataset.status || "";

            const price =
                Number(card.dataset.price) || 0;

            const ending =
                Number(card.dataset.ending) || 0;


            /* =============================================
               SEARCH MATCH
            ============================================= */

            const searchMatch =
                searchValue === "" ||
                title.includes(searchValue) ||
                category.includes(searchValue);


            /* =============================================
               CATEGORY MATCH
            ============================================= */

            let categoryMatch = true;

            if (selectedCategories.length > 0) {

                categoryMatch =
                    selectedCategories.some(function (selected) {

                        return category === selected ||
                               category.includes(selected) ||
                               selected.includes(category);

                    });

            }


            /* =============================================
               STATUS MATCH
            ============================================= */

            let statusMatch = true;

            if (selectedStatus !== "") {

                if (selectedStatus === "live") {

                    statusMatch =
                        status === "live";

                }

                else if (
                    selectedStatus === "upcoming"
                ) {

                    statusMatch =
                        status === "upcoming";

                }

                else if (
                    selectedStatus === "ending soon"
                ) {

                    /*
                     * Ending Soon:
                     * Auction must be live and
                     * end within the next 24 hours.
                     */

                    const now =
                        Date.now() / 1000;

                    const twentyFourHours =
                        now + (24 * 60 * 60);

                    statusMatch =
                        status === "live" &&
                        ending > now &&
                        ending <= twentyFourHours;

                }

            }


            /* =============================================
               PRICE MATCH
            ============================================= */

            const priceMatch =
                price <= maxPrice;


            /* =============================================
               FINAL RESULT
            ============================================= */

            if (
                searchMatch &&
                categoryMatch &&
                statusMatch &&
                priceMatch
            ) {

                card.style.display = "";

            }

            else {

                card.style.display = "none";

            }

        });

    }



    /* =====================================================
       SEARCH
    ===================================================== */

    if (searchInput) {

        searchInput.addEventListener(
            "input",
            filterAuctions
        );

    }



    /* =====================================================
       CATEGORY CHECKBOXES
    ===================================================== */

    categoryCheckboxes.forEach(function (checkbox) {

        checkbox.addEventListener(
            "change",
            filterAuctions
        );

    });



    /* =====================================================
       STATUS RADIO BUTTONS
    ===================================================== */

    statusRadios.forEach(function (radio) {

        radio.addEventListener(
            "change",
            filterAuctions
        );

    });



    /* =====================================================
       SORT AUCTIONS
    ===================================================== */

    if (sortSelect && auctionGrid) {

        sortSelect.addEventListener(
            "change",
            function () {

                const cards =
                    Array.from(
                        auctionGrid.querySelectorAll(
                            ".auction-card"
                        )
                    );


                const sortType =
                    this.value;


                cards.sort(function (a, b) {


                    /* =====================================
                       NEWEST
                    ===================================== */

                    if (sortType === "Newest") {

                        const dateA =
                            Number(a.dataset.created) || 0;

                        const dateB =
                            Number(b.dataset.created) || 0;

                        return dateB - dateA;

                    }


                    /* =====================================
                       PRICE LOW TO HIGH
                    ===================================== */

                    if (
                        sortType ===
                        "Price Low to High"
                    ) {

                        const priceA =
                            Number(a.dataset.price) || 0;

                        const priceB =
                            Number(b.dataset.price) || 0;

                        return priceA - priceB;

                    }


                    /* =====================================
                       PRICE HIGH TO LOW
                    ===================================== */

                    if (
                        sortType ===
                        "Price High to Low"
                    ) {

                        const priceA =
                            Number(a.dataset.price) || 0;

                        const priceB =
                            Number(b.dataset.price) || 0;

                        return priceB - priceA;

                    }


                    /* =====================================
                       ENDING SOON
                    ===================================== */

                    if (
                        sortType ===
                        "Ending Soon"
                    ) {

                        const endingA =
                            Number(a.dataset.ending) || Infinity;

                        const endingB =
                            Number(b.dataset.ending) || Infinity;

                        return endingA - endingB;

                    }


                    /* =====================================
                       HIGHEST BID

                       No current-bid field is present
                       in the supplied auctions table.

                       Therefore fall back to
                       starting price.
                    ===================================== */

                    if (
                        sortType ===
                        "Highest Bid"
                    ) {

                        const priceA =
                            Number(a.dataset.price) || 0;

                        const priceB =
                            Number(b.dataset.price) || 0;

                        return priceB - priceA;

                    }


                    return 0;

                });


                /* =========================================
                   PUT SORTED CARDS BACK INTO GRID
                ========================================= */

                cards.forEach(function (card) {

                    auctionGrid.appendChild(card);

                });

            }
        );

    }



    /* =====================================================
       APPLY FILTERS BUTTON
    ===================================================== */

    if (applyBtn) {

        applyBtn.addEventListener(
            "click",
            function () {

                filterAuctions();

                if (auctionGrid) {

                    auctionGrid.scrollIntoView({
                        behavior: "smooth",
                        block: "start"
                    });

                }

            }
        );

    }



    /* =====================================================
       RESET BUTTON
    ===================================================== */

    if (resetBtn) {

        resetBtn.addEventListener(
            "click",
            function () {


                /* =========================================
                   RESET SEARCH
                ========================================= */

                if (searchInput) {

                    searchInput.value = "";

                }


                /* =========================================
                   RESET CATEGORIES
                ========================================= */

                categoryCheckboxes.forEach(
                    function (checkbox) {

                        checkbox.checked = false;

                    }
                );


                /* =========================================
                   RESET STATUS
                ========================================= */

                statusRadios.forEach(
                    function (radio) {

                        radio.checked = false;

                    }
                );


                /* =========================================
                   RESET PRICE
                ========================================= */

                if (priceRange) {

                    priceRange.value =
                        priceRange.max;

                }


                updatePriceText();


                /* =========================================
                   RESET SORT
                ========================================= */

                if (sortSelect) {

                    sortSelect.value = "Newest";

                }


                /* =========================================
                   RESET CARD DISPLAY
                ========================================= */

                auctionCards.forEach(
                    function (card) {

                        card.style.display = "";

                    }
                );


                /* =========================================
                   RESTORE ORIGINAL ORDER
                ========================================= */

                if (auctionGrid) {

                    const cards =
                        Array.from(
                            auctionGrid.querySelectorAll(
                                ".auction-card"
                            )
                        );

                    cards.sort(function (a, b) {

                        const dateA =
                            Number(a.dataset.created) || 0;

                        const dateB =
                            Number(b.dataset.created) || 0;

                        return dateB - dateA;

                    });


                    cards.forEach(function (card) {

                        auctionGrid.appendChild(card);

                    });

                }

            }
        );

    }



    /* =====================================================
       WATCHLIST

       This only handles the heart buttons.
       View Details links are NOT affected.
    ===================================================== */

    const storageKey =
        "watchlist";

    let watchlist = [];

    try {

        watchlist =
            JSON.parse(
                localStorage.getItem(storageKey)
            ) || [];

    }

    catch (error) {

        watchlist = [];

    }



    /* =====================================================
       SAVE WATCHLIST
    ===================================================== */

    function saveWatchlist() {

        localStorage.setItem(
            storageKey,
            JSON.stringify(watchlist)
        );

    }



    /* =====================================================
       INITIALIZE HEART BUTTONS
    ===================================================== */

    auctionCards.forEach(function (card) {

        const button =
            card.querySelector(".heart-btn");

        if (!button) {
            return;
        }


        /* ================================================
           DATABASE AUCTION DATA
        ================================================ */

        const item = {

            id: card.dataset.id || "",

            title: card.dataset.title || "",

            category:
                card.dataset.category || "",

            price:
                card.dataset.price || "0",

            image:
                card.dataset.image || ""

        };


        /* ================================================
           CHECK EXISTING WATCHLIST
        ================================================ */

        const alreadySaved =
            watchlist.some(function (savedItem) {

                return String(savedItem.id) ===
                       String(item.id);

            });


        if (alreadySaved) {

            button.classList.add("active");

        }


        /* ================================================
           HEART CLICK
        ================================================ */

        button.addEventListener(
            "click",
            function (event) {

                /*
                 * Prevent the click from doing
                 * anything else.
                 */

                event.preventDefault();
                event.stopPropagation();


                const index =
                    watchlist.findIndex(
                        function (savedItem) {

                            return String(savedItem.id) ===
                                   String(item.id);

                        }
                    );


                /* =========================================
                   ADD
                ========================================= */

                if (index === -1) {

                    watchlist.push(item);

                    button.classList.add("active");

                }


                /* =========================================
                   REMOVE
                ========================================= */

                else {

                    watchlist.splice(index, 1);

                    button.classList.remove("active");

                }


                saveWatchlist();

            }
        );

    });



    /* =====================================================
       ACTIVE SIDEBAR MENU
    ===================================================== */

    const sidebarItems =
        document.querySelectorAll(
            ".sidebar li"
        );

    sidebarItems.forEach(function (item) {

        item.addEventListener(
            "click",
            function () {

                sidebarItems.forEach(
                    function (li) {

                        li.classList.remove("active");

                    }
                );

                item.classList.add("active");

            }
        );

    });



    /* =====================================================
       END
    ===================================================== */

});