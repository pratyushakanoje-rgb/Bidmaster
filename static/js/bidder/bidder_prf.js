// ===============================
// PROFILE EDIT PANEL
// ===============================

const editBtn = document.getElementById("editProfileBtn");
const editOverlay = document.getElementById("editOverlay");
const closePanel = document.getElementById("closePanel");
const cancelEdit = document.getElementById("cancelEdit");
const saveProfile = document.getElementById("saveProfile");

// Open Panel
editBtn.addEventListener("click", () => {
    editOverlay.classList.add("active");
});

// Close Panel
function closeEditPanel() {
    editOverlay.classList.remove("active");
}

closePanel.addEventListener("click", closeEditPanel);
cancelEdit.addEventListener("click", closeEditPanel);

// Close when clicking outside panel
editOverlay.addEventListener("click", function (e) {

    if (e.target === editOverlay) {
        closeEditPanel();
    }

});

// ===============================
// SAVE PROFILE
// ===============================

saveProfile.addEventListener("click", function () {

    // Read values

    const name = document.getElementById("editName").value;
    const email = document.getElementById("editEmail").value;
    const phone = document.getElementById("editPhone").value;
    const location = document.getElementById("editLocation").value;
    const address = document.getElementById("editAddress").value;
    const occupation = document.getElementById("editOccupation").value;
    const bio = document.getElementById("editBio").value;

    // Update profile

    document.getElementById("profileName").textContent = name;
    document.getElementById("emailText").textContent = email;
    document.getElementById("phoneText").textContent = phone;
    document.getElementById("locationText").textContent = location;
    document.getElementById("addressText").textContent = address;
    document.getElementById("occupationText").textContent = occupation;
    document.getElementById("profileBio").textContent = bio;

    // Update top-right profile name

    const miniName = document.querySelector(".profile-mini h4");

    if (miniName) {
        miniName.textContent = name;
    }

    // Close panel

    closeEditPanel();

    // Success message

    alert("Profile updated successfully!");

});