// ===============================
// Search Notifications
// ===============================

const searchInput = document.getElementById("searchNotification");
const filterSelect = document.getElementById("notificationFilter");
const cards = document.querySelectorAll(".notification-card");

function filterNotifications() {

    const searchValue = searchInput.value.toLowerCase();
    const filterValue = filterSelect.value;

    cards.forEach(card => {

        const text = card.innerText.toLowerCase();

        let category = "all";

        if(card.classList.contains("bid"))
            category = "bid";

        else if(card.classList.contains("auction"))
            category = "auction";

        else if(card.classList.contains("seller"))
            category = "seller";

        else if(card.classList.contains("payment"))
            category = "payment";

        else if(card.classList.contains("report"))
            category = "report";

        else if(card.classList.contains("system"))
            category = "system";

        const matchSearch =
            text.includes(searchValue);

        const matchFilter =
            filterValue === "all" ||
            category === filterValue ||
            (filterValue === "unread" &&
             card.classList.contains("unread"));

        if(matchSearch && matchFilter){

            card.style.display = "flex";

        }
        else{

            card.style.display = "none";

        }

    });

}

searchInput.addEventListener("keyup", filterNotifications);
filterSelect.addEventListener("change", filterNotifications);

// ===============================
// Mark All as Read
// ===============================

const markBtn =
document.querySelector(".mark-read-btn");

markBtn.addEventListener("click", () => {

    document
    .querySelectorAll(".notification-card.unread")
    .forEach(card => {

        card.classList.remove("unread");

        const dot =
        card.querySelector(".unread-dot");

        if(dot){

            dot.style.display = "none";

        }

    });

    alert("All notifications marked as read.");

});

// ===============================
// View Buttons
// ===============================

document.querySelectorAll(".view-btn")
.forEach(button => {

    button.addEventListener("click", () => {

        alert("Open notification details.");

    });

});

// ===============================
// Approve Buttons
// ===============================

document.querySelectorAll(".approve-btn")
.forEach(button => {

    button.addEventListener("click", () => {

        alert("Seller approved successfully.");

    });

});

// ===============================
// Review Buttons
// ===============================

document.querySelectorAll(".review-btn")
.forEach(button => {

    button.addEventListener("click", () => {

        alert("Opening report details.");

    });

});

// ===============================
// Details Buttons
// ===============================

document.querySelectorAll(".details-btn")
.forEach(button => {

    button.addEventListener("click", () => {

        alert("Opening payment details.");

    });

});

// ===============================
// Pagination Demo
// ===============================

document.querySelectorAll(".page-number")
.forEach(button => {

    button.addEventListener("click", () => {

        document
        .querySelectorAll(".page-number")
        .forEach(btn => {

            btn.classList.remove("active");

        });

        button.classList.add("active");

    });

});