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

}