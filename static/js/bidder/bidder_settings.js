console.log("JavaScript Loaded!");

const currentPassword = document.getElementById("currentPassword");
const newPassword = document.getElementById("newPassword");
const confirmPassword = document.getElementById("confirmPassword");
const button = document.getElementById("changePasswordBtn");
const message = document.getElementById("passwordMessage");

console.log(currentPassword);
console.log(newPassword);
console.log(confirmPassword);
console.log(button);
console.log(message);
if(button){

    button.addEventListener("click", function(e){

        e.preventDefault();

        message.style.display = "block";

        if(currentPassword.value === newPassword.value){

            message.style.color = "#ef4444";
            message.innerHTML = "New password cannot be the same as the current password.";
            return;
        }

        if(newPassword.value !== confirmPassword.value){

            message.style.color = "#ef4444";
            message.innerHTML = "Passwords do not match.";
            return;
        }

        message.style.color = "#22c55e";
        message.innerHTML = "Password is successfully changed.";
        // Clear the fields
currentPassword.value = "";
newPassword.value = "";
confirmPassword.value = "";
setTimeout(() => {
    message.style.display = "none";
    message.innerHTML = "";
}, 3000);

    });
// ==========================================
// DELETE ACCOUNT
// ==========================================

const deleteAccountBtn =
    document.getElementById("deleteAccountBtn");


if (deleteAccountBtn) {

    deleteAccountBtn.addEventListener("click", async function () {

        // First confirmation
        const firstConfirm = confirm(
            "Are you sure you want to delete your BidMaster account?"
        );

        if (!firstConfirm) {
            return;
        }


        // Second confirmation
        const secondConfirm = confirm(
            "This action cannot be undone. Your BidMaster account will be permanently deleted. Do you want to continue?"
        );

        if (!secondConfirm) {
            return;
        }


        // Disable button
        deleteAccountBtn.disabled = true;

        deleteAccountBtn.innerHTML =
            '<i class="fa-solid fa-spinner fa-spin"></i> Deleting...';


        try {

            const response = await fetch(
                "/bidder/delete-account",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    }
                }
            );


            const data = await response.json();


            if (data.success) {

                alert(data.message);

                // Session has been cleared on Flask side
                window.location.href = "/login";

            } else {

                alert(data.message);

                deleteAccountBtn.disabled = false;

                deleteAccountBtn.innerHTML =
                    '<i class="fa-solid fa-trash"></i> Delete Account';
            }


        } catch (error) {

            console.error("Delete account error:", error);

            alert(
                "Unable to delete your account. Please try again."
            );

            deleteAccountBtn.disabled = false;

            deleteAccountBtn.innerHTML =
                '<i class="fa-solid fa-trash"></i> Delete Account';
        }

    });

}
}