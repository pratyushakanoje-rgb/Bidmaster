// ===========================
// BidMaster Settings JS
// ===========================

document.addEventListener("DOMContentLoaded", function () {

    console.log("Settings JS Loaded Successfully");

    // ===========================
    // Save Changes
    // ===========================
    const saveBtn = document.querySelector(".save-btn");

    if (saveBtn) {
        saveBtn.addEventListener("click", function () {
            alert("Settings saved successfully!");
        });
    }

    // ===========================
    // Reset Settings
    // ===========================
    const resetBtn = document.querySelector(".reset-btn");

    if (resetBtn) {
        resetBtn.addEventListener("click", function () {

            if (confirm("Reset all settings?")) {
                location.reload();
            }

        });
    }

    // ===========================
    // Cancel
    // ===========================
    const cancelBtn = document.querySelector(".cancel-btn");

    if (cancelBtn) {
        cancelBtn.addEventListener("click", function () {
            history.back();
        });
    }

    // ===========================
    // Edit Profile
    // ===========================
    const editProfileBtn =
        document.querySelector(".profile-details .primary-btn");

    if (editProfileBtn) {

        editProfileBtn.addEventListener("click", function () {

            const inputs =
                document.querySelectorAll(".profile-details input");

            if (this.innerText === "Edit Profile") {

                inputs.forEach(input => {
                    input.removeAttribute("readonly");
                    input.removeAttribute("disabled");
                });

                this.innerText = "Save Profile";

            } else {

                alert("Profile updated successfully!");

                inputs.forEach(input => {
                    input.setAttribute("readonly", true);
                });

                this.innerText = "Edit Profile";

            }

        });

    }

    // ===========================
    // Change Password
    // ===========================
    const passwordBtn =
        document.querySelectorAll(".primary-btn")[1];

    if (passwordBtn) {

        passwordBtn.addEventListener("click", function () {

            const passwords =
                document.querySelectorAll("input[type='password']");

            const current = passwords[0].value.trim();
            const newPass = passwords[1].value.trim();
            const confirmPass = passwords[2].value.trim();

            if (current === "" ||
                newPass === "" ||
                confirmPass === "") {

                alert("Please fill all password fields.");
                return;
            }

            if (newPass.length < 6) {

                alert("Password must be at least 6 characters.");
                return;
            }

            if (newPass !== confirmPass) {

                alert("Passwords do not match.");
                return;
            }

            alert("Password changed successfully!");

            passwords.forEach(input => input.value = "");

        });

    }

    // ===========================
    // Backup Buttons
    // ===========================
    const backupBtns =
        document.querySelectorAll(".secondary-btn");

    if (backupBtns.length >= 3) {

        backupBtns[0].addEventListener("click", function () {
            alert("Downloading database backup...");
        });

        backupBtns[1].addEventListener("click", function () {
            alert("Restore backup feature coming soon.");
        });

        backupBtns[2].addEventListener("click", function () {
            alert("Database synchronized successfully.");
        });

    }
// ===========================
// Theme Color Changer
// ===========================

const colors = document.querySelectorAll(".color");

colors.forEach(color => {

    color.addEventListener("click", function () {

        // Remove active class
        colors.forEach(c => c.classList.remove("active"));
        this.classList.add("active");

        // Change theme color
        let theme = "#3b82f6"; // Default Blue

        if(this.classList.contains("cyan"))
            theme = "#06b6d4";

        if(this.classList.contains("purple"))
            theme = "#8b5cf6";

        if(this.classList.contains("pink"))
            theme = "#ec4899";

        if(this.classList.contains("orange"))
            theme = "#f97316";

        // Apply to buttons
        document.querySelectorAll(".primary-btn, .save-btn")
            .forEach(btn => btn.style.background = theme);

        // Apply to icons
        document.querySelectorAll(".settings-card h2 i")
            .forEach(icon => icon.style.background = theme);

       

    });

});

    // ===========================
    // Theme Mode
    // ===========================

    const themeMode =
        document.querySelector(".settings-card:nth-child(3) select");

    if (themeMode) {

        themeMode.addEventListener("change", function () {

            alert("Theme Mode changed to: " + this.value);

        });

    }

    // ===========================
    // Sidebar Style
    // ===========================

    const sidebarStyle =
        document.querySelectorAll(".settings-card:nth-child(3) select")[1];

    if (sidebarStyle) {

        sidebarStyle.addEventListener("change", function () {

            alert("Sidebar Style: " + this.value);

        });

    }

    // ===========================
    // Font Family
    // ===========================

    const fontFamily =
        document.querySelectorAll(".settings-card:nth-child(3) select")[2];

    if (fontFamily) {

        fontFamily.addEventListener("change", function () {

            document.body.style.fontFamily = this.value;

            alert("Font changed to " + this.value);

        });

    }

    // ===========================
    // Notification Switches
    // ===========================

    const switches = document.querySelectorAll(".switch input");

    switches.forEach(toggle => {

        toggle.addEventListener("change", function () {

            console.log(
                this.parentElement.parentElement.querySelector("span").innerText +
                " : " +
                (this.checked ? "Enabled" : "Disabled")
            );

        });

    });

    // ===========================
    // Danger Zone
    // ===========================

    const dangerBtns = document.querySelectorAll(".danger-btn");

    dangerBtns.forEach(btn => {

        btn.addEventListener("click", function () {

            let action = this.innerText.trim();

            if (confirm("Are you sure you want to " + action + "?")) {

                alert(action + " completed successfully.");

            }

        });

    });

});