// =========================================================
// BIDDER PROFILE EDIT PANEL
// =========================================================

const editBtn = document.getElementById("editProfileBtn");

const editOverlay = document.getElementById("editOverlay");

const closePanel = document.getElementById("closePanel");

const cancelEdit = document.getElementById("cancelEdit");


// =========================================================
// OPEN EDIT PANEL
// =========================================================

if (editBtn) {

    editBtn.addEventListener("click", function () {

        editOverlay.classList.add("active");

    });

}


// =========================================================
// CLOSE EDIT PANEL
// =========================================================

function closeEditPanel() {

    if (editOverlay) {

        editOverlay.classList.remove("active");

    }

}


// CLOSE BUTTON

if (closePanel) {

    closePanel.addEventListener(
        "click",
        closeEditPanel
    );

}


// CANCEL BUTTON

if (cancelEdit) {

    cancelEdit.addEventListener(
        "click",
        closeEditPanel
    );

}


// =========================================================
// CLOSE WHEN CLICKING OUTSIDE
// =========================================================

if (editOverlay) {

    editOverlay.addEventListener("click", function (event) {

        if (event.target === editOverlay) {

            closeEditPanel();

        }

    });

}


// =========================================================
// ESCAPE KEY
// =========================================================

document.addEventListener("keydown", function (event) {

    if (event.key === "Escape") {

        closeEditPanel();

    }

const profileInput = document.getElementById('profilePicInput');
const profilePreview = document.getElementById('profilePreview');

if (profileInput) {
    profileInput.addEventListener('change', function () {
        const file = this.files[0];

        if (file) {
            profilePreview.src = URL.createObjectURL(file);
        }
    });
}

});