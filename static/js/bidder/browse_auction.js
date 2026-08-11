/* ==========================================
   SIDEBAR TOGGLE
========================================== */

const menuBtn = document.getElementById("menu-btn");
const sidebar = document.querySelector(".sidebar");

menuBtn.addEventListener("click", () => {
    sidebar.classList.toggle("active");
});

/* ==========================================
   SEARCH FUNCTION
========================================== */

const searchInput = document.querySelector(".search-box input");
const auctionCards = document.querySelectorAll(".auction-card");

searchInput.addEventListener("keyup", function () {

    const value = this.value.toLowerCase();

    auctionCards.forEach(card => {

        const title = card.querySelector("h3").textContent.toLowerCase();
        const category = card.querySelector(".category").textContent.toLowerCase();

        if (title.includes(value) || category.includes(value)) {
            card.style.display = "block";
        } else {
            card.style.display = "none";
        }

    });

});

/* ==========================================
   CATEGORY FILTER
========================================== */

const categoryCheckboxes = document.querySelectorAll(
    '.filter-group input[type="checkbox"]'
);

categoryCheckboxes.forEach(box => {

    box.addEventListener("change", filterCards);

});

function filterCards() {

    const selected = [];

    categoryCheckboxes.forEach(box => {

        if (box.checked) {
            selected.push(box.parentElement.textContent.trim().toLowerCase());
        }

    });

    auctionCards.forEach(card => {

        const category = card.querySelector(".category").textContent.toLowerCase();

        if (selected.length === 0) {

            card.style.display = "block";

        } else {

            let matched = false;

            selected.forEach(item => {

                if (category.includes(item.split(" ")[0])) {
                    matched = true;
                }

            });

            card.style.display = matched ? "block" : "none";

        }

    });

}

/* ==========================================
   SORT DROPDOWN
========================================== */

const sortSelect = document.querySelector("select");
const grid = document.querySelector(".auction-grid");

sortSelect.addEventListener("change", function () {

    const cards = [...document.querySelectorAll(".auction-card")];

    if (this.value === "Price Low to High") {

        cards.sort((a, b) => {

            const p1 = getPrice(a);
            const p2 = getPrice(b);

            return p1 - p2;

        });

    }

    if (this.value === "Price High to Low") {

        cards.sort((a, b) => {

            const p1 = getPrice(a);
            const p2 = getPrice(b);

            return p2 - p1;

        });

    }

    cards.forEach(card => grid.appendChild(card));

});

/* ==========================================
   PRICE CONVERTER
========================================== */

function getPrice(card) {

    const txt = card.querySelector("h4").textContent;

    return Number(
        txt.replace(/[₹,]/g, "")
    );

}

/* ==========================================
   RESET BUTTON
========================================== */

const resetBtn = document.querySelector(".reset-btn");

resetBtn.addEventListener("click", () => {

    searchInput.value = "";

    categoryCheckboxes.forEach(box => {
        box.checked = false;
    });

    document.querySelectorAll(
        '.filter-group input[type="radio"]'
    ).forEach(radio => {
        radio.checked = false;
    });

    document.querySelector("input[type='range']").value = 0;

    sortSelect.selectedIndex = 0;

    auctionCards.forEach(card => {
        card.style.display = "block";
    });

});

/* ==========================================
   APPLY FILTER BUTTON
========================================== */

const applyBtn = document.querySelector(".apply-btn");

applyBtn.addEventListener("click", () => {

    filterCards();

});

/* ==========================================
   VIEW DETAILS BUTTON
========================================== */

document.querySelectorAll(".auction-card button").forEach(btn => {

    btn.addEventListener("click", () => {

        alert("Auction Details Page Coming Soon!");

    });

});

/* ==========================================
   HOVER EFFECT
========================================== */

auctionCards.forEach(card => {

    card.addEventListener("mouseenter", () => {

        card.style.transition = ".3s";

    });

});

/* ==========================================
   ACTIVE MENU
========================================== */

document.querySelectorAll(".sidebar li").forEach(item => {

    item.addEventListener("click", () => {

        document.querySelectorAll(".sidebar li")
            .forEach(li => li.classList.remove("active"));

        item.classList.add("active");

    });

});

/* ==========================================
   END
========================================== */
const storageKey = "watchlist";

let watchlist = JSON.parse(localStorage.getItem(storageKey)) || [];

function saveWatchlist() {

    localStorage.setItem(storageKey, JSON.stringify(watchlist));

}

document.querySelectorAll(".auction-card").forEach(card=>{

    const button = card.querySelector(".heart-btn");

    const item = {

        id:card.dataset.id,

        title:card.dataset.title,

        price:card.dataset.price,

        image:card.dataset.image

    };

    if(watchlist.find(x=>x.id===item.id)){

        button.classList.add("active");

    }

    button.onclick=function(){

        const index=watchlist.findIndex(x=>x.id===item.id);

        if(index===-1){

            watchlist.push(item);

            button.classList.add("active");

        }

        else{

            watchlist.splice(index,1);

            button.classList.remove("active");

        }

        saveWatchlist();

    };

});