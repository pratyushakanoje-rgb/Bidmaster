document.getElementById("registerForm").addEventListener("submit", function () {

    const role = document.querySelector('input[name="role"]:checked').value;

    if (role === "Bidder") {
        this.action = "/bidder_successful";
    } else if (role === "Seller") {
        this.action = "/seller_successful";
    }

});