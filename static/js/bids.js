// ==========================
// BID DETAILS MODAL
// ==========================

const modal = document.getElementById("bidModal");
const closeBtn = document.querySelector(".close-btn");
const bidButtons = document.querySelectorAll(".bid-btn");

bidButtons.forEach((button) => {
    button.addEventListener("click", function () {

        if (this.innerText === "Place Bid") {
            modal.style.display = "flex";
        }

    });
});

closeBtn.addEventListener("click", function () {
    modal.style.display = "none";
});

window.addEventListener("click", function (e) {

    if (e.target == modal) {
        modal.style.display = "none";
    }

});


// ==========================
// PAGINATION
// ==========================

const pageNumbers = document.querySelectorAll(".page-number");

pageNumbers.forEach((page) => {

    page.addEventListener("click", function () {

        pageNumbers.forEach((p) => {
            p.classList.remove("active-page");
        });

        this.classList.add("active-page");

    });

});


// ==========================
// SEARCH FILTER
// ==========================

const searchInput = document.getElementById("searchInput");
const cards = document.querySelectorAll(".bid-card");

if (searchInput) {

    searchInput.addEventListener("keyup", function () {

        let value = this.value.toLowerCase();

        cards.forEach((card) => {

            let title = card.querySelector("h3").innerText.toLowerCase();

            if (title.includes(value)) {
                card.style.display = "block";
            } else {
                card.style.display = "none";
            }

        });

    });

}


// ==========================
// CATEGORY FILTER
// ==========================

const categoryFilter = document.getElementById("categoryFilter");

if (categoryFilter) {

    categoryFilter.addEventListener("change", function () {

        let category = this.value.toLowerCase();

        cards.forEach((card) => {

            let cardCategory =
                card.querySelector("span").innerText.toLowerCase();

            if (
                category === "all" ||
                cardCategory === category
            ) {

                card.style.display = "block";

            } else {

                card.style.display = "none";

            }

        });

    });

}


// ==========================
// STATUS FILTER
// ==========================

const statusFilter = document.getElementById("statusFilter");

if (statusFilter) {

    statusFilter.addEventListener("change", function () {

        let status = this.value.toLowerCase();

        cards.forEach((card) => {

            let cardStatus = card.querySelector(".active, .closed");

            if (!cardStatus) return;

            let text = cardStatus.innerText.toLowerCase();

            if (
                status === "all" ||
                text === status
            ) {

                card.style.display = "block";

            } else {

                card.style.display = "none";

            }

        });

    });

}