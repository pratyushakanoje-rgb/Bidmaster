from flask import Flask, render_template, redirect, url_for, request, session
from flask_mysqldb import MySQL
from werkzeug.utils import secure_filename

import os
import uuid
from datetime import datetime,timedelta


app = Flask(__name__)


# =========================================================
# DATABASE CONNECTION
# =========================================================

app.secret_key = "loq"

# =========================================================
# SESSION CONFIGURATION
# =========================================================

app.permanent_session_lifetime = timedelta(days=7)


app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "root"
app.config["MYSQL_DB"] = "bidmaster_db"

mysql = MySQL(app)


# =========================================================
# PUBLIC PAGES
# =========================================================

@app.route("/")
def index():
    return render_template("index.html")


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        # ==========================================
        # GET LOGIN DETAILS
        # ==========================================

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        login_role = request.form.get("role")

        remember_me = request.form.get("remember_me")


        # ==========================================
        # CHECK SELECTED LOGIN PORTAL
        # ==========================================

        if login_role not in ["admin", "Seller", "Bidder"]:

            return render_template(
                "login.html",
                error="Invalid login portal."
            )


        # ==========================================
        # DATABASE CONNECTION
        # ==========================================

        cur = mysql.connection.cursor()


        # ==========================================
        # FIND USER USING EMAIL
        # ==========================================

        cur.execute("""
            SELECT
                id,
                role,
                name,
                mobile,
                email,
                password,
                status
            FROM user_registration
            WHERE email = %s
        """, (email,))

        user = cur.fetchone()


        # ==========================================
        # WRONG EMAIL
        # ==========================================

        if not user:

            cur.close()

            return render_template(
                "login.html",
                error="Your email or password is incorrect."
            )


        # ==========================================
        # WRONG PASSWORD
        # ==========================================

        if user[5] != password:

            cur.close()

            return render_template(
                "login.html",
                error="Your email or password is incorrect."
            )


        # ==========================================
        # CHECK LOGIN PORTAL WITH DATABASE ROLE
        # ==========================================

        if user[1] != login_role:

            cur.close()

            return render_template(
                "login.html",
                error="This account does not belong to the selected login portal."
            )


        # ==========================================
        # GET USER DATA
        # ==========================================

        user_id = user[0]
        role = user[1]
        name = user[2]
        email_db = user[4]
        status = user[6]


        # ==========================================
        # PENDING USER
        # ==========================================

        if status == "Pending":

            cur.close()

            return render_template(
                "login.html",
                error="Your account is pending admin approval."
            )


        # ==========================================
        # REJECTED USER
        # ==========================================

        if status == "Rejected":

            cur.close()

            return render_template(
                "login.html",
                error="Your account has been rejected by admin."
            )


        # ==========================================
        # ONLY VERIFIED USERS CAN LOGIN
        # ==========================================

        if status != "Verified":

            cur.close()

            return render_template(
                "login.html",
                error="Your account is not approved for login."
            )


        cur.close()


        # ==========================================
        # CREATE SESSION
        # ==========================================

        session.permanent = True

        session["user_id"] = user_id
        session["email"] = email_db
        session["role"] = role
        session["name"] = name


        # ==========================================
        # ADMIN
        # ==========================================

        if role == "admin":

            return redirect(
                url_for("dashboard")
            )


        # ==========================================
        # SELLER
        # ==========================================

        elif role == "Seller":

            return redirect(
                url_for("seller_dashboard")
            )


        # ==========================================
        # BIDDER
        # ==========================================

        elif role == "Bidder":

            return redirect(
                url_for("bidder_dashboard")
            )


        # ==========================================
        # FALLBACK
        # ==========================================

        return render_template(
            "login.html",
            error="Unable to login. Please try again."
        )


    # ==========================================
    # GET REQUEST
    # ==========================================

    return render_template("login.html")


# =========================================================
# OTHER PUBLIC PAGES
# =========================================================

@app.route("/register")
def register():
    return render_template("register.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/reset_passord")
def reset_passord():
    return render_template("reset_passord.html")


@app.route("/reset_successful")
def reset_successful():
    return render_template("reset_successful.html")


@app.route("/pass_Email")
def pass_Email():
    return render_template("pass_Email.html")


@app.route("/reset_Password")
def reset_Password():
    return render_template("reset_Password.html")


@app.route("/pass_otp")
def pass_otp():
    return render_template("pass_otp.html")


# =========================================================
# BIDDER REGISTRATION
# =========================================================

@app.route("/bidder_successful", methods=["POST"])
def bidder_successful():

    role = request.form["role"]
    name = request.form["name"]
    mobile = request.form["mobile"]
    email = request.form["email"]
    password = request.form["password"]

    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO user_registration
        (
            role,
            name,
            mobile,
            email,
            password,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        role,
        name,
        mobile,
        email,
        password,
        "Pending"
    ))

    mysql.connection.commit()
    cur.close()

    return render_template("bidder_successful.html")


# =========================================================
# SELLER REGISTRATION
# =========================================================

@app.route("/seller_successful", methods=["POST"])
def seller_successful():

    role = request.form["role"]
    name = request.form["name"]
    mobile = request.form["mobile"]
    email = request.form["email"]
    password = request.form["password"]

    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO user_registration
        (
            role,
            name,
            mobile,
            email,
            password,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        role,
        name,
        mobile,
        email,
        password,
        "Pending"
    ))

    mysql.connection.commit()
    cur.close()

    return render_template("seller_successful.html")


# =========================================================
# ADMIN PAGES
# =========================================================

@app.route("/dashboard")
def dashboard():
    return render_template("admin/dashboard.html")


# =========================================================
# USER MANAGEMENT
# =========================================================

@app.route("/user_management")
def user_management():

    cur = mysql.connection.cursor()

    # ==========================================
    # STATISTICS
    # ==========================================

    cur.execute("""
        SELECT COUNT(*)
        FROM user_registration
        WHERE role IN ('Seller', 'Bidder')
    """)

    total_users = cur.fetchone()[0]


    cur.execute("""
        SELECT COUNT(*)
        FROM user_registration
        WHERE role = 'Seller'
    """)

    total_sellers = cur.fetchone()[0]


    cur.execute("""
        SELECT COUNT(*)
        FROM user_registration
        WHERE role = 'Bidder'
    """)

    total_bidders = cur.fetchone()[0]


    cur.execute("""
        SELECT COUNT(*)
        FROM user_registration
        WHERE role IN ('Seller', 'Bidder')
        AND status = 'Pending'
    """)

    pending_count = cur.fetchone()[0]


    # ==========================================
    # RECENT USERS
    # ==========================================

    cur.execute("""
        SELECT
            name,
            role,
            email,
            status
        FROM user_registration
        WHERE role IN ('Seller', 'Bidder')
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_users = cur.fetchall()


    # ==========================================
    # PENDING APPROVALS
    # ==========================================

    cur.execute("""
        SELECT
            id,
            name,
            role,
            created_at
        FROM user_registration
        WHERE role IN ('Seller', 'Bidder')
        AND status = 'Pending'
        ORDER BY created_at DESC
    """)

    pending_users = cur.fetchall()


    # ==========================================
    # SELLER MANAGEMENT
    # ==========================================

    cur.execute("""
        SELECT
            id,
            name,
            status
        FROM user_registration
        WHERE role = 'Seller'
        ORDER BY id DESC
        LIMIT 3
    """)

    seller_rows = cur.fetchall()

    sellers = []

    for seller in seller_rows:

        sellers.append({
            "id": seller[0],
            "name": seller[1],
            "products": 0,
            "status": seller[2]
        })


    # ==========================================
    # BIDDER MANAGEMENT
    # ==========================================

    cur.execute("""
        SELECT
            id,
            name,
            status
        FROM user_registration
        WHERE role = 'Bidder'
        ORDER BY id DESC
        LIMIT 3
    """)

    bidder_rows = cur.fetchall()

    bidders = []

    for bidder in bidder_rows:

        bidders.append({
            "id": bidder[0],
            "name": bidder[1],
            "bids": 0,
            "status": bidder[2]
        })


    cur.close()

    return render_template(
        "admin/user_management.html",
        total_users=total_users,
        total_sellers=total_sellers,
        total_bidders=total_bidders,
        pending_count=pending_count,
        recent_users=recent_users,
        pending_users=pending_users,
        sellers=sellers,
        bidders=bidders
    )


# =========================================================
# APPROVE USER
# =========================================================

@app.route("/approve_user/<int:user_id>")
def approve_user(user_id):

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE user_registration
        SET status = 'Verified'
        WHERE id = %s
    """, (user_id,))

    mysql.connection.commit()
    cur.close()

    return redirect(
        url_for("user_management")
    )


# =========================================================
# REJECT USER
# =========================================================

@app.route("/reject_user/<int:user_id>")
def reject_user(user_id):

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE user_registration
        SET status = 'Rejected'
        WHERE id = %s
    """, (user_id,))

    mysql.connection.commit()
    cur.close()

    return redirect(
        url_for("user_management")
    )


# =========================================================
# OTHER ADMIN PAGES
# =========================================================

@app.route("/auctions")
def auctions():
    return render_template("admin/auctions.html")


@app.route("/products")
def products():
    return render_template("admin/products.html")


@app.route("/bids")
def bids():
    return render_template("admin/bids.html")


@app.route("/payments")
def payments():
    return render_template("admin/payments.html")


@app.route("/reports")
def reports():
    return render_template("admin/reports.html")


@app.route("/notifications")
def notifications():
    return render_template("admin/notifications.html")


@app.route("/feedback")
def feedback():
    return render_template("admin/feedback.html")


# =========================================================
# ADMIN SETTINGS
# =========================================================

@app.route("/settings", methods=["GET", "POST"])
def settings():

    cur = mysql.connection.cursor()

    # ==========================================
    # SAVE SETTINGS
    # ==========================================

    if request.method == "POST":

        email_notifications = (
            1 if request.form.get("email_notifications") else 0
        )

        sms_notifications = (
            1 if request.form.get("sms_notifications") else 0
        )

        new_user_alerts = (
            1 if request.form.get("new_user_alerts") else 0
        )

        new_seller_alerts = (
            1 if request.form.get("new_seller_alerts") else 0
        )

        payment_alerts = (
            1 if request.form.get("payment_alerts") else 0
        )

        login_alerts = (
            1 if request.form.get("login_alerts") else 0
        )

        cur.execute("""
            UPDATE admin_settings
            SET
                email_notifications = %s,
                sms_notifications = %s,
                new_user_alerts = %s,
                new_seller_alerts = %s,
                payment_alerts = %s,
                login_alerts = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
        """, (
            email_notifications,
            sms_notifications,
            new_user_alerts,
            new_seller_alerts,
            payment_alerts,
            login_alerts
        ))

        mysql.connection.commit()
        cur.close()

        return redirect(
            url_for("settings")
        )


    # ==========================================
    # GET SETTINGS
    # ==========================================

    cur.execute("""
        SELECT
            id,
            email_notifications,
            sms_notifications,
            new_user_alerts,
            new_seller_alerts,
            payment_alerts,
            login_alerts,
            updated_at
        FROM admin_settings
        WHERE id = 1
    """)

    row = cur.fetchone()

    cur.close()


    if row is None:

        return (
            "Settings record not found. "
            "Please insert admin_settings record with ID 1."
        )


    settings_data = {
        "id": row[0],
        "email_notifications": row[1],
        "sms_notifications": row[2],
        "new_user_alerts": row[3],
        "new_seller_alerts": row[4],
        "payment_alerts": row[5],
        "login_alerts": row[6],
        "updated_at": row[7]
    }


    return render_template(
        "admin/settings.html",
        settings=settings_data
    )


# =========================================================
# ADMIN LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# =========================================================
# APPROVE ALL USERS
# =========================================================

@app.route("/approve_all_users")
def approve_all_users():

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE user_registration
        SET status = 'Verified'
        WHERE status = 'Pending'
    """)

    mysql.connection.commit()
    cur.close()

    return redirect(
        url_for("user_management")
    )


# =========================================================
# RECENT USERS
# =========================================================

@app.route("/recent_users")
def recent_users():

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            name,
            role,
            email,
            status
        FROM user_registration
        ORDER BY id DESC
        LIMIT 20
    """)

    users = cur.fetchall()

    cur.close()

    return render_template(
        "admin/recent_users.html",
        users=users
    )


# =========================================================
# SELLER MANAGEMENT
# =========================================================

@app.route("/a_seller_management")
def a_seller_management():

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            status
        FROM user_registration
        WHERE role = 'Seller'
        AND status = 'Verified'
        ORDER BY id DESC
    """)

    seller_rows = cur.fetchall()

    cur.close()

    sellers = []

    for seller in seller_rows:

        sellers.append({
            "id": seller[0],
            "name": seller[1],
            "products": 0,
            "status": seller[2]
        })

    return render_template(
        "admin/a_seller_management.html",
        sellers=sellers
    )


# =========================================================
# SELLER DETAILS
# =========================================================

@app.route("/a_seller_details")
def a_seller_details():

    user_id = request.args.get("user_id")

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            role,
            mobile,
            email,
            status,
            created_at
        FROM user_registration
        WHERE id = %s
    """, (user_id,))

    seller = cur.fetchone()

    cur.close()


    if seller is None:
        return "Seller not found"


    seller = {
        "id": seller[0],
        "name": seller[1],
        "role": seller[2],
        "mobile": seller[3],
        "email": seller[4],
        "status": seller[5],
        "created_at": seller[6],
        "products": 0
    }


    return render_template(
        "admin/a_seller_details.html",
        seller=seller
    )


# =========================================================
# DELETE SELLER
# =========================================================

@app.route("/delete_seller")
def delete_seller():

    user_id = request.args.get("user_id")

    cur = mysql.connection.cursor()

    cur.execute("""
        DELETE FROM user_registration
        WHERE id = %s
        AND role = 'Seller'
    """, (user_id,))

    mysql.connection.commit()
    cur.close()

    return redirect(
        url_for("a_seller_management")
    )


# =========================================================
# BIDDER DETAILS
# =========================================================

@app.route("/a_bidder_details")
def a_bidder_details():

    user_id = request.args.get("id")

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            role,
            mobile,
            email,
            status,
            created_at
        FROM user_registration
        WHERE id = %s
    """, (user_id,))

    row = cur.fetchone()

    cur.close()


    if not row:
        return "Bidder not found"


    bidder = {
        "id": row[0],
        "name": row[1],
        "role": row[2],
        "mobile": row[3],
        "email": row[4],
        "status": row[5],
        "created_at": row[6]
    }


    return render_template(
        "admin/a_bidder_details.html",
        bidder=bidder
    )


# =========================================================
# BIDDER MANAGEMENT
# =========================================================

@app.route("/a_bidder_management")
def a_bidder_management():

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            status
        FROM user_registration
        WHERE role = 'Bidder'
        ORDER BY id DESC
    """)

    bidder_rows = cur.fetchall()

    cur.close()

    bidders = []

    for bidder in bidder_rows:

        bidders.append({
            "id": bidder[0],
            "name": bidder[1],
            "bids": 0,
            "status": bidder[2]
        })

    return render_template(
        "admin/a_bidder_management.html",
        bidders=bidders
    )


# =========================================================
# DELETE BIDDER
# =========================================================

@app.route("/delete_bidder", methods=["POST"])
def delete_bidder():

    user_id = request.form.get("user_id")

    cur = mysql.connection.cursor()

    cur.execute("""
        DELETE FROM user_registration
        WHERE id = %s
        AND role = 'Bidder'
    """, (user_id,))

    mysql.connection.commit()
    cur.close()

    return redirect(
        url_for("a_bidder_management")
    )


# =========================================================
# BIDDER DASHBOARD
# =========================================================

@app.route("/bidder_dash")
def bidder_dashboard():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK BIDDER ROLE
    # ==========================================

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )


    # ==========================================
    # DISPLAY BIDDER DASHBOARD
    # ==========================================

    return render_template(
        "bidder/bidder_dash.html"
    )


# =========================================================
# BIDDER BROWSE AUCTIONS
# =========================================================

@app.route("/bidder_browse")
def browse_auction():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK BIDDER ROLE
    # ==========================================

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )


    # ==========================================
    # GET LIVE AUCTIONS
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            auction_id,
            seller_id,
            title,
            description,
            category,
            image_path,
            starting_price,
            reserve_price,
            starting_date,
            ending_date,
            status,
            created_at
        FROM auctions
        WHERE status = 'Live'
        ORDER BY created_at DESC
    """)

    rows = cur.fetchall()

    cur.close()


    # ==========================================
    # CONVERT DATABASE ROWS TO DICTIONARIES
    # ==========================================

    auctions = []

    for row in rows:

        auctions.append({

            "auction_id": row[0],

            "seller_id": row[1],

            "title": row[2],

            "description": row[3],

            "category": row[4],

            "image_path": row[5],

            "starting_price": row[6],

            "reserve_price": row[7],

            "starting_date": row[8],

            "ending_date": row[9],

            "status": row[10],

            "created_at": row[11]

        })


    # ==========================================
    # DISPLAY BROWSE AUCTION PAGE
    # ==========================================

    return render_template(
        "bidder/browse_auction.html",
        auctions=auctions
    )


# =========================================================
# BIDDER AUCTION DETAILS
# =========================================================

@app.route("/bidder_auction_details/<int:auction_id>")
def bidder_auction_details(auction_id):

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK BIDDER ROLE
    # ==========================================

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )


    # ==========================================
    # GET AUCTION
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            auction_id,
            seller_id,
            title,
            description,
            category,
            image_path,
            starting_price,
            reserve_price,
            starting_date,
            ending_date,
            status,
            created_at
        FROM auctions
        WHERE auction_id = %s
    """, (auction_id,))

    row = cur.fetchone()

    cur.close()


    # ==========================================
    # AUCTION NOT FOUND
    # ==========================================

    if not row:

        return redirect(
            url_for("browse_auction")
        )


    # ==========================================
    # CONVERT DATABASE ROW TO DICTIONARY
    # ==========================================

    auction = {

        "auction_id": row[0],

        "seller_id": row[1],

        "title": row[2],

        "description": row[3],

        "category": row[4],

        "image_path": row[5],

        "starting_price": row[6],

        "reserve_price": row[7],

        "starting_date": row[8],

        "ending_date": row[9],

        "status": row[10],

        "created_at": row[11]

    }


    # ==========================================
    # DISPLAY DETAILS
    # ==========================================

    return render_template(
        "bidder/bidder_auction_details.html",
        auction=auction
    )


# =========================================================
# BIDDER MY BIDS
# =========================================================

@app.route("/bidder_mybids")
def bidder_mybids():

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )

    return render_template(
        "bidder/bidder_mybids.html"
    )


# =========================================================
# BIDDER WATCHLIST
# =========================================================

@app.route("/bidder_watchlist")
def bidder_watchlist():

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )

    return render_template(
        "bidder/bidder_watchlist.html"
    )


# =========================================================
# BIDDER FEEDBACK
# =========================================================

@app.route("/bidder_feedback")
def bidder_feedback():

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )

    return render_template(
        "bidder/bidder_feedback.html"
    )


# =========================================================
# BIDDER NOTIFICATIONS
# =========================================================

@app.route("/bidder_notifications")
def bidder_notifications():

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )

    return render_template(
        "bidder/bidder_notifications.html"
    )


# =========================================================
# BIDDER PROFILE
# =========================================================

@app.route("/bidder_profile", methods=["GET", "POST"])
def bidder_profile():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK BIDDER ROLE
    # ==========================================

    if session.get("role") != "Bidder":
        return redirect(
            url_for("login")
        )


    # ==========================================
    # GET LOGGED-IN USER ID
    # ==========================================

    user_id = session["user_id"]

    cur = mysql.connection.cursor()


    # ==========================================
    # UPDATE PROFILE
    # ==========================================

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        mobile = request.form.get(
            "mobile",
            ""
        ).strip()

        address = request.form.get(
            "address",
            ""
        ).strip()


        cur.execute("""
            UPDATE user_registration
            SET
                name = %s,
                mobile = %s,
                address = %s
            WHERE id = %s
            AND role = 'Bidder'
        """, (
            name,
            mobile,
            address,
            user_id
        ))


        mysql.connection.commit()

        cur.close()


        return redirect(
            url_for("bidder_profile")
        )


    # ==========================================
    # GET PROFILE
    # ==========================================

    cur.execute("""
        SELECT
            id,
            role,
            name,
            mobile,
            email,
            address,
            created_at,
            status
        FROM user_registration
        WHERE id = %s
        AND role = 'Bidder'
    """, (user_id,))

    user = cur.fetchone()

    cur.close()


    # ==========================================
    # USER NOT FOUND
    # ==========================================

    if not user:

        return (
            "Bidder profile not found. "
            "Please login again."
        )


    # ==========================================
    # CONVERT DATABASE ROW TO DICTIONARY
    # ==========================================

    bidder = {

        "id": user[0],

        "role": user[1],

        "name": user[2],

        "mobile": user[3],

        "email": user[4],

        "address": user[5],

        "created_at": user[6],

        "status": user[7]

    }


    # ==========================================
    # DISPLAY PROFILE
    # ==========================================

    return render_template(
        "bidder/bidder_prf.html",
        bidder=bidder
    )


# =========================================================
# BIDDER LOGOUT
# =========================================================

@app.route("/bidder_logout")
def bidder_logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# =========================================================
# SELLER DASHBOARD
# =========================================================

@app.route("/seller_dashboard")
def seller_dashboard():

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    if session.get("role") != "Seller":
        return redirect(
            url_for("login")
        )

    return render_template(
        "seller/seller_dashboard.html"
    )


# =========================================================
# SELLER MY AUCTIONS
# =========================================================

@app.route("/seller_my_auctions")
def seller_my_auctions():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK SELLER
    # ==========================================

    if session.get("role") != "Seller":
        return redirect(
            url_for("login")
        )


    seller_id = session["user_id"]


    # ==========================================
    # GET SELLER AUCTIONS
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            auction_id,
            seller_id,
            title,
            description,
            category,
            image_path,
            starting_price,
            reserve_price,
            starting_date,
            ending_date,
            status,
            created_at
        FROM auctions
        WHERE seller_id = %s
        ORDER BY created_at DESC
    """, (seller_id,))

    auctions = cur.fetchall()

    cur.close()


    return render_template(
        "seller/seller_my_auctions.html",
        auctions=auctions
    )


# =========================================================
# SELLER ADD AUCTION
# =========================================================

@app.route("/seller_add_auctions", methods=["GET", "POST"])
def seller_add_auctions():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK SELLER ROLE
    # ==========================================

    if session.get("role") != "Seller":
        return redirect(
            url_for("login")
        )


    # ==========================================
    # GET REQUEST
    # ==========================================

    if request.method == "GET":

        return render_template(
            "seller/seller_add_auctions.html"
        )


    # ==========================================
    # SELLER ID
    # ==========================================

    seller_id = session["user_id"]


    # ==========================================
    # GET FORM DATA
    # ==========================================

    title = request.form.get(
        "title",
        ""
    ).strip()

    description = request.form.get(
        "description",
        ""
    ).strip()

    category = request.form.get(
        "category",
        ""
    ).strip()

    starting_price = request.form.get(
        "starting_price",
        ""
    ).strip()

    reserve_price = request.form.get(
        "reserve_price",
        ""
    ).strip()

    start_date = request.form.get(
        "start_date",
        ""
    ).strip()

    end_date = request.form.get(
        "end_date",
        ""
    ).strip()


    # ==========================================
    # VALIDATION
    # ==========================================

    if not title:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Please enter the item title."
        )


    if not category:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Please select a category."
        )


    if not starting_price:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Please enter the starting price."
        )


    if not start_date:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Please select the starting date."
        )


    if not end_date:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Please select the finishing date."
        )


    # ==========================================
    # PRICE VALIDATION
    # ==========================================

    try:

        starting_price_value = float(
            starting_price
        )

        if starting_price_value < 0:

            return render_template(
                "seller/seller_add_auctions.html",
                error="Starting price cannot be negative."
            )

    except ValueError:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Please enter a valid starting price."
        )


    # ==========================================
    # RESERVE PRICE
    # ==========================================

    reserve_price_value = None

    if reserve_price:

        try:

            reserve_price_value = float(
                reserve_price
            )

            if reserve_price_value < 0:

                return render_template(
                    "seller/seller_add_auctions.html",
                    error="Reserve price cannot be negative."
                )

        except ValueError:

            return render_template(
                "seller/seller_add_auctions.html",
                error="Please enter a valid reserve price."
            )


    # ==========================================
    # DATE VALIDATION
    # ==========================================

    try:

        start_datetime = datetime.strptime(
            start_date,
            "%Y-%m-%dT%H:%M"
        )

        end_datetime = datetime.strptime(
            end_date,
            "%Y-%m-%dT%H:%M"
        )

    except ValueError:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Invalid auction date or time."
        )


    # ==========================================
    # END DATE MUST BE AFTER START DATE
    # ==========================================

    if end_datetime <= start_datetime:

        return render_template(
            "seller/seller_add_auctions.html",
            error="Finishing date must be after starting date."
        )


    # ==========================================
    # CONVERT FOR MYSQL
    # ==========================================

    start_date_mysql = start_datetime.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    end_date_mysql = end_datetime.strftime(
        "%Y-%m-%d %H:%M:%S"
    )


    # ==========================================
    # IMAGE UPLOAD
    # ==========================================

    image_path = None

    image = request.files.get("image")

    if image and image.filename:

        original_filename = secure_filename(
            image.filename
        )

        if original_filename:

            extension = os.path.splitext(
                original_filename
            )[1].lower()

            filename = (
                uuid.uuid4().hex +
                extension
            )

            upload_folder = os.path.join(
                app.root_path,
                "static",
                "image"
            )

            os.makedirs(
                upload_folder,
                exist_ok=True
            )

            image.save(
                os.path.join(
                    upload_folder,
                    filename
                )
            )

            # Path stored in MySQL
            image_path = "image/" + filename


    # ==========================================
    # DATABASE INSERT
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO auctions
        (
            seller_id,
            title,
            description,
            category,
            image_path,
            starting_price,
            reserve_price,
            starting_date,
            ending_date,
            status
        )
        VALUES
        (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s
        )
    """, (
        seller_id,
        title,
        description,
        category,
        image_path,
        starting_price_value,
        reserve_price_value,
        start_date_mysql,
        end_date_mysql,
        "Live"
    ))


    # ==========================================
    # SAVE
    # ==========================================

    mysql.connection.commit()

    cur.close()


    # ==========================================
    # REDIRECT TO MY AUCTIONS
    # ==========================================

    return redirect(
        url_for("seller_my_auctions")
    )


# =========================================================
# SELLER OTHER PAGES
# =========================================================

@app.route("/seller_bids")
def seller_bids():
    return render_template(
        "seller/seller_bids.html"
    )


@app.route("/seller_reviews")
def seller_reviews():
    return render_template(
        "seller/seller_reviews.html"
    )


@app.route("/seller_earnings")
def seller_earnings():
    return render_template(
        "seller/seller_earnings.html"
    )


# =========================================================
# SELLER PROFILE
# =========================================================

@app.route("/seller_profile", methods=["GET", "POST"])
def seller_profile():

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    if session.get("role") != "Seller":
        return redirect(
            url_for("login")
        )

    user_id = session["user_id"]

    cur = mysql.connection.cursor()


    # ==========================================
    # UPDATE PROFILE
    # ==========================================

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        mobile = request.form.get(
            "mobile",
            ""
        ).strip()

        address = request.form.get(
            "address",
            ""
        ).strip()


        cur.execute("""
            UPDATE user_registration
            SET
                name = %s,
                mobile = %s,
                address = %s
            WHERE id = %s
            AND role = 'Seller'
        """, (
            name,
            mobile,
            address,
            user_id
        ))

        mysql.connection.commit()


    # ==========================================
    # GET SELLER DATA
    # ==========================================

    cur.execute("""
        SELECT
            id,
            role,
            name,
            mobile,
            email,
            address,
            created_at,
            status
        FROM user_registration
        WHERE id = %s
        AND role = 'Seller'
    """, (user_id,))

    user = cur.fetchone()

    cur.close()


    if not user:

        session.clear()

        return redirect(
            url_for("login")
        )


    seller = {

        "id": user[0],

        "role": user[1],

        "name": user[2],

        "mobile": user[3],

        "email": user[4],

        "address": user[5],

        "created_at": user[6],

        "status": user[7]

    }


    return render_template(
        "seller/seller_profile.html",
        seller=seller
    )


# =========================================================
# SELLER NOTIFICATIONS
# =========================================================

@app.route("/seller_notifications")
def seller_notifications():

    return render_template(
        "seller/seller_notification.html"
    )


# =========================================================
# SELLER VIEW DETAILS
# =========================================================

@app.route("/seller_view_details")
def seller_view_details():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK SELLER ROLE
    # ==========================================

    if session.get("role") != "Seller":
        return redirect(
            url_for("login")
        )


    # ==========================================
    # GET AUCTION ID
    # ==========================================

    auction_id = request.args.get(
        "auction_id",
        type=int
    )

    if not auction_id:

        return redirect(
            url_for("seller_my_auctions")
        )


    # ==========================================
    # GET SOURCE
    # ==========================================

    source = request.args.get(
        "source",
        "my_auctions"
    )


    # ==========================================
    # GET LOGGED-IN SELLER
    # ==========================================

    seller_id = session["user_id"]


    # ==========================================
    # GET AUCTION FROM DATABASE
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            auction_id,
            seller_id,
            title,
            description,
            category,
            image_path,
            starting_price,
            reserve_price,
            starting_date,
            ending_date,
            status,
            created_at
        FROM auctions
        WHERE auction_id = %s
        AND seller_id = %s
    """, (
        auction_id,
        seller_id
    ))

    row = cur.fetchone()

    cur.close()


    # ==========================================
    # AUCTION NOT FOUND
    # ==========================================

    if not row:

        return redirect(
            url_for("seller_my_auctions")
        )


    # ==========================================
    # CONVERT DATABASE ROW TO DICTIONARY
    # ==========================================

    auction = {

        "auction_id": row[0],

        "seller_id": row[1],

        "title": row[2],

        "description": row[3],

        "category": row[4],

        "image_path": row[5],

        "starting_price": row[6],

        "reserve_price": row[7],

        "starting_date": row[8],

        "ending_date": row[9],

        "status": row[10],

        "created_at": row[11]

    }


    # ==========================================
    # DISPLAY DETAILS PAGE
    # ==========================================

    return render_template(
        "seller/seller_view_details.html",
        auction=auction,
        source=source
    )


# =========================================================
# SELLER START AUCTION
# =========================================================

@app.route(
    "/seller_start_auction/<int:auction_id>",
    methods=["POST"]
)
def seller_start_auction(auction_id):

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK SELLER ROLE
    # ==========================================

    if session.get("role") != "Seller":
        return redirect(
            url_for("login")
        )


    seller_id = session["user_id"]


    # ==========================================
    # CHECK AUCTION
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            auction_id,
            ending_date,
            status
        FROM auctions
        WHERE auction_id = %s
        AND seller_id = %s
    """, (
        auction_id,
        seller_id
    ))

    auction = cur.fetchone()


    if not auction:

        cur.close()

        return redirect(
            url_for("seller_my_auctions")
        )


    # ==========================================
    # CHECK IF ALREADY ENDED
    # ==========================================

    cur.execute("""
        SELECT ending_date > NOW()
        FROM auctions
        WHERE auction_id = %s
        AND seller_id = %s
    """, (
        auction_id,
        seller_id
    ))

    is_valid = cur.fetchone()[0]


    if not is_valid:

        cur.close()

        return redirect(
            url_for(
                "seller_view_details",
                auction_id=auction_id,
                source="my_auctions"
            )
        )


    # ==========================================
    # START AUCTION
    # ==========================================

    cur.execute("""
        UPDATE auctions
        SET status = 'Live'
        WHERE auction_id = %s
        AND seller_id = %s
    """, (
        auction_id,
        seller_id
    ))


    mysql.connection.commit()

    cur.close()


    # ==========================================
    # RETURN TO DETAILS
    # ==========================================

    return redirect(
        url_for(
            "seller_view_details",
            auction_id=auction_id,
            source="my_auctions"
        )
    )


# =========================================================
# SELLER DELETE AUCTION
# =========================================================

@app.route(
    "/seller_delete_auction/<int:auction_id>",
    methods=["POST"]
)
def seller_delete_auction(auction_id):

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )


    # ==========================================
    # CHECK SELLER ROLE
    # ==========================================

    if session.get("role") != "Seller":
        return redirect(
            url_for("login")
        )


    seller_id = session["user_id"]


    # ==========================================
    # DELETE ONLY SELLER'S OWN AUCTION
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        DELETE FROM auctions
        WHERE auction_id = %s
        AND seller_id = %s
    """, (
        auction_id,
        seller_id
    ))


    mysql.connection.commit()

    cur.close()


    # ==========================================
    # RETURN TO MY AUCTIONS
    # ==========================================

    return redirect(
        url_for("seller_my_auctions")
    )


# =========================================================
# SELLER VIEW BIDS
# =========================================================

@app.route("/seller_view_bids")
def seller_view_bids():

    return render_template(
        "seller/seller_view_bids.html"
    )


# =========================================================
# SELLER LIVE AUCTIONS
# =========================================================

@app.route("/seller_live_auctions")
def seller_live_auctions():

    return render_template(
        "seller/seller_live_auctions.html"
    )


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)