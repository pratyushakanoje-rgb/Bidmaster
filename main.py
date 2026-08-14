from flask import Flask, render_template, redirect, url_for, request, session,flash
from flask_mysqldb import MySQL
from werkzeug.utils import secure_filename

import os
import uuid
from datetime import datetime,timedelta
# =========================================================
# TIME LEFT HELPER
# =========================================================

def get_time_left(ending_date):

    # No ending date
    if ending_date is None:
        return "Unknown"

    # ==========================================
    # CONVERT STRING TO DATETIME
    # ==========================================

    if isinstance(ending_date, str):

        try:
            ending_date = datetime.strptime(
                ending_date,
                "%Y-%m-%d %H:%M:%S"
            )

        except ValueError:

            try:
                ending_date = datetime.strptime(
                    ending_date,
                    "%Y-%m-%d %H:%M"
                )

            except ValueError:
                return "Unknown"

    # ==========================================
    # CALCULATE REMAINING TIME
    # ==========================================

    now = datetime.now()

    if ending_date <= now:
        return "Ended"

    difference = ending_date - now

    total_seconds = int(
        difference.total_seconds()
    )

    # ==========================================
    # DAYS
    # ==========================================

    days = total_seconds // 86400

    # ==========================================
    # HOURS
    # ==========================================

    remaining = total_seconds % 86400

    hours = remaining // 3600

    # ==========================================
    # MINUTES
    # ==========================================

    remaining = remaining % 3600

    minutes = remaining // 60

    # ==========================================
    # SECONDS
    # ==========================================

    seconds = remaining % 60

    # ==========================================
    # FORMAT RESULT
    # ==========================================

    if days > 0:

        return (
            f"{days}d "
            f"{hours}h "
            f"{minutes}m"
        )

    if hours > 0:

        return (
            f"{hours}h "
            f"{minutes}m "
            f"{seconds}s"
        )

    if minutes > 0:

        return (
            f"{minutes}m "
            f"{seconds}s"
        )

    return f"{seconds}s"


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

    cur = None

    try:

        cur = mysql.connection.cursor()

        # ==========================================
        # INSERT USER
        # ==========================================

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
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                %s,
                %s
            )
        """, (
            role,
            name,
            mobile,
            email,
            password,
            "Pending"
        ))

        # ==========================================
        # GET NEW USER ID
        # ==========================================

        new_user_id = cur.lastrowid

        # ==========================================
        # GET ALL ADMINS
        # ==========================================

        cur.execute("""
            SELECT id
            FROM user_registration
            WHERE role = 'admin'
        """)

        admins = cur.fetchall()

        # ==========================================
        # CREATE ADMIN NOTIFICATION
        # ==========================================

        message = (
            f"New bidder registered: "
            f"{name} ({email}). "
            f"The account is currently pending approval."
        )

        for admin in admins:

            admin_id = admin[0]

            cur.execute("""
                INSERT INTO notifications
                (
                    recipient_id,
                    recipient_role,
                    sender_id,
                    sender_role,
                    notification_type,
                    message,
                    auction_id,
                    bid_id,
                    is_read
                )
                VALUES
                (
                    %s,
                    'admin',
                    %s,
                    'bidder',
                    'user_registered',
                    %s,
                    NULL,
                    NULL,
                    0
                )
            """, (
                admin_id,
                new_user_id,
                message
            ))

        # ==========================================
        # COMMIT EVERYTHING
        # ==========================================

        mysql.connection.commit()

        cur.close()

        return render_template(
            "bidder_successful.html"
        )

    except Exception as e:

        if cur:
            mysql.connection.rollback()
            cur.close()

        print(
            "Bidder Registration Error:",
            e
        )

        return (
            f"Registration failed: {str(e)}"
        ), 500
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

    cur = None

    try:

        cur = mysql.connection.cursor()

        # ==========================================
        # INSERT SELLER
        # ==========================================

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
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                %s,
                %s
            )
        """, (
            role,
            name,
            mobile,
            email,
            password,
            "Pending"
        ))

        # ==========================================
        # NEW SELLER ID
        # ==========================================

        new_user_id = cur.lastrowid

        # ==========================================
        # GET ALL ADMINS
        # ==========================================

        cur.execute("""
            SELECT id
            FROM user_registration
            WHERE role = 'admin'
        """)

        admins = cur.fetchall()

        # ==========================================
        # ADMIN NOTIFICATION
        # ==========================================

        message = (
            f"New seller registered: "
            f"{name} ({email}). "
            f"The seller account is currently pending approval."
        )

        for admin in admins:

            admin_id = admin[0]

            cur.execute("""
                INSERT INTO notifications
                (
                    recipient_id,
                    recipient_role,
                    sender_id,
                    sender_role,
                    notification_type,
                    message,
                    auction_id,
                    bid_id,
                    is_read
                )
                VALUES
                (
                    %s,
                    'admin',
                    %s,
                    'seller',
                    'user_registered',
                    %s,
                    NULL,
                    NULL,
                    0
                )
            """, (
                admin_id,
                new_user_id,
                message
            ))

        # ==========================================
        # COMMIT
        # ==========================================

        mysql.connection.commit()

        cur.close()

        return render_template(
            "seller_successful.html"
        )

    except Exception as e:

        if cur:
            mysql.connection.rollback()
            cur.close()

        print(
            "Seller Registration Error:",
            e
        )

        return (
            f"Registration failed: {str(e)}"
        ), 500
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

@app.route('/auctions')
def auctions():

    cursor = mysql.connection.cursor()

    # ==========================================
    # AUCTIONS + SELLER + CURRENT/HIGHEST BID
    # ==========================================

    cursor.execute("""
        SELECT
            a.auction_id,
            a.seller_id,
            a.title,
            a.description,
            a.category,
            a.image_path,
            a.starting_price,
            a.reserve_price,
            a.starting_date,
            a.ending_date,
            a.status,
            a.created_at,

            u.name AS seller_name,
            u.profile_pic AS seller_pic,

            (
                SELECT MAX(b.bid_amount)
                FROM bids b
                WHERE b.auction_id = a.auction_id
            ) AS current_bid,

            (
                SELECT b.bidder_id
                FROM bids b
                WHERE b.auction_id = a.auction_id
                ORDER BY b.bid_amount DESC, b.created_at DESC
                LIMIT 1
            ) AS highest_bidder_id,

            (
                SELECT u2.name
                FROM user_registration u2
                WHERE u2.id = (
                    SELECT b2.bidder_id
                    FROM bids b2
                    WHERE b2.auction_id = a.auction_id
                    ORDER BY b2.bid_amount DESC, b2.created_at DESC
                    LIMIT 1
                )
                LIMIT 1
            ) AS highest_bidder_name

        FROM auctions a

        LEFT JOIN user_registration u
            ON a.seller_id = u.id

        ORDER BY a.created_at DESC
    """)

    auctions = cursor.fetchall()

    # ==========================================
    # STATISTICS
    # ==========================================

    cursor.execute("SELECT COUNT(*) FROM auctions")
    total_auctions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM auctions
        WHERE status = 'Live'
    """)
    live_auctions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM auctions
        WHERE status = 'Ended'
    """)
    completed_auctions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM auctions
        WHERE status = 'Draft'
    """)
    pending_auctions = cursor.fetchone()[0]

    cursor.close()

    return render_template(
        'admin/auctions.html',
        auctions=auctions,
        total_auctions=total_auctions,
        live_auctions=live_auctions,
        completed_auctions=completed_auctions,
        pending_auctions=pending_auctions
    )




@app.route("/payments")
def payments():
    return render_template("admin/payments.html")


@app.route("/reports")
def reports():
    return render_template("admin/reports.html")


# =========================================================
# ADMIN NOTIFICATIONS
# =========================================================

@app.route("/notifications")
def notifications():

    # ==========================================
    # CHECK ADMIN LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    # ==========================================
    # CHECK ADMIN ROLE
    # ==========================================

    if session.get("role") != "admin":
        return redirect(
            url_for("login")
        )

    cur = None

    try:

        cur = mysql.connection.cursor()

        # ==========================================
        # GET ADMIN NOTIFICATIONS
        # ==========================================

        cur.execute("""
            SELECT
                notification_id,
                recipient_id,
                recipient_role,
                sender_id,
                sender_role,
                notification_type,
                message,
                auction_id,
                bid_id,
                is_read,
                created_at
            FROM notifications
            WHERE recipient_id = %s
              AND recipient_role = 'admin'
            ORDER BY created_at DESC
        """, (
            session["user_id"],
        ))

        notifications = cur.fetchall()

        # ==========================================
        # GET UNREAD COUNT
        # ==========================================

        cur.execute("""
            SELECT COUNT(*)
            FROM notifications
            WHERE recipient_id = %s
              AND recipient_role = 'admin'
              AND is_read = 0
        """, (
            session["user_id"],
        ))

        unread_count = cur.fetchone()[0]

        cur.close()

        return render_template(
            "admin/notifications.html",
            notifications=notifications,
            unread_count=unread_count
        )

    except Exception as e:

        if cur:
            cur.close()

        print("====================================")
        print("ADMIN NOTIFICATION ERROR")
        print("====================================")
        print("ERROR:", str(e))
        print("====================================")

        return (
            "Something went wrong while loading admin notifications."
        ), 500



# =========================================================
# MARK ADMIN NOTIFICATION AS READ
# =========================================================

@app.route(
    "/admin_notifications/mark-read/<int:notification_id>",
    methods=["POST"]
)
def mark_admin_notification_read(notification_id):

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    # ==========================================
    # CHECK ADMIN
    # ==========================================

    if session.get("role") != "admin":
        return redirect(
            url_for("login")
        )

    cur = None

    try:

        cur = mysql.connection.cursor()

        cur.execute("""
            UPDATE notifications
            SET is_read = 1
            WHERE notification_id = %s
              AND recipient_id = %s
              AND recipient_role = 'admin'
        """, (
            notification_id,
            session["user_id"]
        ))

        mysql.connection.commit()

        cur.close()

        return redirect(
            url_for("notifications")
        )

    except Exception as e:

        if cur:
            mysql.connection.rollback()
            cur.close()

        print(
            "Admin Mark Notification Read Error:",
            e
        )

        return (
            "Something went wrong."
        ), 500



# =========================================================
# MARK ALL ADMIN NOTIFICATIONS AS READ
# =========================================================

@app.route(
    "/admin_notifications/mark-all-read",
    methods=["POST"]
)
def mark_all_admin_notifications_read():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    # ==========================================
    # CHECK ADMIN
    # ==========================================

    if session.get("role") != "admin":
        return redirect(
            url_for("login")
        )

    cur = None

    try:

        cur = mysql.connection.cursor()

        cur.execute("""
            UPDATE notifications
            SET is_read = 1
            WHERE recipient_id = %s
              AND recipient_role = 'admin'
              AND is_read = 0
        """, (
            session["user_id"],
        ))

        mysql.connection.commit()

        cur.close()

        return redirect(
            url_for("notifications")
        )

    except Exception as e:

        if cur:
            mysql.connection.rollback()
            cur.close()

        print(
            "Admin Mark All Notifications Error:",
            e
        )

        return (
            "Something went wrong."
        ), 500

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
        return redirect(url_for("login"))

    # ==========================================
    # CHECK BIDDER ROLE
    # ==========================================

    if session.get("role") != "Bidder":
        return redirect(url_for("login"))

    bidder_id = session["user_id"]

    # ==========================================
    # DATABASE
    # ==========================================

    cur = mysql.connection.cursor()

    # ==========================================
    # ACTIVE BIDS COUNT
    # ==========================================

    cur.execute("""
        SELECT COUNT(DISTINCT auction_id)
        FROM bids
        WHERE bidder_id = %s
    """, (bidder_id,))

    active_bids = cur.fetchone()[0]

    # ==========================================
    # WON AUCTIONS COUNT
    # ==========================================

    cur.execute("""
        SELECT COUNT(*)
        FROM bids
        WHERE bidder_id = %s
        AND bid_status = 'Won'
    """, (bidder_id,))

    won_auctions = cur.fetchone()[0]

    # ==========================================
    # TOTAL BIDS COUNT
    # ==========================================

    cur.execute("""
        SELECT COUNT(*)
        FROM bids
        WHERE bidder_id = %s
    """, (bidder_id,))

    total_bids = cur.fetchone()[0]

    # ==========================================
    # UNREAD NOTIFICATIONS COUNT
    # ==========================================

    cur.execute("""
        SELECT COUNT(*)
        FROM notifications
        WHERE recipient_id = %s
        AND recipient_role = 'bidder'
        AND is_read = 0
    """, (bidder_id,))

    unread_notifications = cur.fetchone()[0]

    # ==========================================
    # ACTIVE BIDS TABLE
    # ==========================================

    cur.execute("""
        SELECT
            a.title,

            COALESCE(
                MAX(b2.bid_amount),
                a.starting_price
            ) AS current_bid,

            b.bid_amount,

            a.ending_date

        FROM bids b

        INNER JOIN auctions a
            ON b.auction_id = a.auction_id

        LEFT JOIN bids b2
            ON a.auction_id = b2.auction_id

        WHERE b.bidder_id = %s
        AND a.status = 'Live'

        GROUP BY
            a.auction_id,
            a.title,
            b.bid_amount,
            a.ending_date

        ORDER BY a.ending_date ASC
        LIMIT 5
    """, (bidder_id,))

    active_bid_rows = cur.fetchall()

    # ==========================================
    # RECENT ACTIVITY
    # ==========================================

    cur.execute("""
        SELECT
            notification_type,
            message,
            created_at

        FROM notifications

        WHERE recipient_id = %s
        AND recipient_role = 'bidder'

        ORDER BY created_at DESC
        LIMIT 2
    """, (bidder_id,))

    recent_activity_rows = cur.fetchall()

    # ==========================================
    # GET PROFILE PICTURE
    # ==========================================

    cur.execute("""
        SELECT profile_pic
        FROM user_registration
        WHERE id = %s
    """, (bidder_id,))

    profile_row = cur.fetchone()

    profile_pic = None

    if profile_row and profile_row[0]:
        profile_pic = profile_row[0]

    # ==========================================
    # CONVERT ACTIVE BIDS
    # ==========================================

    active_bid_list = []

    for row in active_bid_rows:

        active_bid_list.append({

            "title": row[0],

            "current_bid": row[1],

            "your_bid": row[2],

            "time_left": get_time_left(row[3])

        })

    # ==========================================
    # CONVERT RECENT ACTIVITIES
    # ==========================================

    recent_activities = []

    for row in recent_activity_rows:

        recent_activities.append({

            "type": row[0],

            "message": row[1],

            "created_at": row[2]

        })

    # ==========================================
    # CLOSE DATABASE
    # ==========================================

    cur.close()

    # ==========================================
    # DISPLAY DASHBOARD
    # ==========================================

    return render_template(
        "bidder/bidder_dash.html",

        active_bids=active_bids,

        won_auctions=won_auctions,

        total_bids=total_bids,

        unread_notifications=unread_notifications,

        bidder_name=session.get("name"),

        active_bid_list=active_bid_list,

        recent_activities=recent_activities,

        profile_pic=profile_pic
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


    # ==========================================
    # GET TOTAL AUCTIONS
    # ==========================================

    cur.execute("""
        SELECT COUNT(*)
        FROM auctions
        WHERE status = 'Live'
    """)

    total_auctions = cur.fetchone()[0]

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
        auctions=auctions,
        total_auctions=total_auctions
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

    bidder_id = session["user_id"]

    cur = mysql.connection.cursor()

    # ==========================================
    # UPDATE EXPIRED AUCTION
    # ==========================================

    cur.execute("""
        UPDATE auctions
        SET status = 'Ended'
        WHERE auction_id = %s
        AND status = 'Live'
        AND ending_date <= NOW()
    """, (auction_id,))

    mysql.connection.commit()

    # ==========================================
    # GET AUCTION
    # ==========================================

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

    # ==========================================
    # GET CURRENT HIGHEST BID
    # ==========================================

    cur.execute("""
        SELECT
            MAX(bid_amount)
        FROM bids
        WHERE auction_id = %s
    """, (auction_id,))

    highest_bid_row = cur.fetchone()

    current_bid = highest_bid_row[0]

    # ==========================================
    # GET LOGGED-IN BIDDER'S LATEST BID
    # ==========================================

    cur.execute("""
        SELECT
            bid_id,
            bid_amount,
            bid_status,
            created_at
        FROM bids
        WHERE auction_id = %s
        AND bidder_id = %s
        ORDER BY created_at DESC, bid_id DESC
        LIMIT 1
    """, (
        auction_id,
        bidder_id
    ))

    bidder_bid = cur.fetchone()

    cur.close()

    # ==========================================
    # AUCTION NOT FOUND
    # ==========================================

    if not row:
        return redirect(
            url_for("browse_auction")
        )

    # ==========================================
    # CONVERT AUCTION TO DICTIONARY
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

        "created_at": row[11],

        "current_bid": current_bid

    }

    # ==========================================
    # BIDDER'S BID
    # ==========================================

    my_bid = None

    if bidder_bid:

        my_bid = {

            "bid_id": bidder_bid[0],

            "bid_amount": bidder_bid[1],

            "bid_status": bidder_bid[2],

            "created_at": bidder_bid[3]

        }

    # ==========================================
    # MINIMUM NEXT BID
    # ==========================================

    if current_bid is not None:

        minimum_bid = float(current_bid) + 1

    else:

        minimum_bid = float(row[6])

    # ==========================================
    # DISPLAY DETAILS
    # ==========================================

    return render_template(
        "bidder/bidder_auction_details.html",
        auction=auction,
        my_bid=my_bid,
        minimum_bid=minimum_bid
    )

# =========================================================
# GET AUCTION IMAGE
# =========================================================

@app.route("/auction_image/<int:auction_id>")
def auction_image(auction_id):

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT image_path
        FROM auctions
        WHERE auction_id = %s
    """, (auction_id,))

    row = cur.fetchone()

    cur.close()

    if not row or not row[0]:
        return redirect(
            url_for(
                "static",
                filename="image/default-auction.png"
            )
        )

    return redirect(
        url_for(
            "static",
            filename=row[0]
        )
    )
@app.route("/place_bid/<int:auction_id>", methods=["POST"])
def place_bid(auction_id):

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

    bidder_id = session["user_id"]

    # ==========================================
    # GET BID AMOUNT
    # ==========================================

    bid_amount_text = request.form.get(
        "bid_amount",
        ""
    ).strip()

    if not bid_amount_text:
        return redirect(
            url_for(
                "bidder_auction_details",
                auction_id=auction_id
            )
        )

    # ==========================================
    # CONVERT BID AMOUNT
    # ==========================================

    try:

        bid_amount = float(
            bid_amount_text
        )

    except ValueError:

        return redirect(
            url_for(
                "bidder_auction_details",
                auction_id=auction_id
            )
        )

    # ==========================================
    # BID MUST BE POSITIVE
    # ==========================================

    if bid_amount <= 0:

        return redirect(
            url_for(
                "bidder_auction_details",
                auction_id=auction_id
            )
        )

    cur = mysql.connection.cursor()

    try:

        # ==========================================
        # GET AUCTION
        # ==========================================

        cur.execute("""
            SELECT
                auction_id,
                seller_id,
                title,
                starting_price,
                reserve_price,
                starting_date,
                ending_date,
                status
            FROM auctions
            WHERE auction_id = %s
        """, (
            auction_id,
        ))

        auction = cur.fetchone()

        # ==========================================
        # AUCTION NOT FOUND
        # ==========================================

        if not auction:

            return redirect(
                url_for("browse_auction")
            )

        seller_id = auction[1]
        auction_title = auction[2]
        starting_price = auction[3]
        ending_date = auction[6]
        auction_status = auction[7]

        # ==========================================
        # SELLER CANNOT BID ON OWN AUCTION
        # ==========================================

        if int(seller_id) == int(bidder_id):

            return redirect(
                url_for(
                    "bidder_auction_details",
                    auction_id=auction_id
                )
            )

        # ==========================================
        # AUCTION MUST BE LIVE
        # ==========================================

        if auction_status != "Live":

            return redirect(
                url_for(
                    "bidder_auction_details",
                    auction_id=auction_id
                )
            )

        # ==========================================
        # CHECK ENDING DATE
        # ==========================================

        if ending_date <= datetime.now():

            cur.execute("""
                UPDATE auctions
                SET status = 'Ended'
                WHERE auction_id = %s
                AND status = 'Live'
            """, (
                auction_id,
            ))

            mysql.connection.commit()

            return redirect(
                url_for(
                    "bidder_auction_details",
                    auction_id=auction_id
                )
            )

        # ==========================================
        # GET CURRENT HIGHEST BID
        # ==========================================

        cur.execute("""
            SELECT
                MAX(bid_amount)
            FROM bids
            WHERE auction_id = %s
        """, (
            auction_id,
        ))

        highest_bid = cur.fetchone()[0]

        # ==========================================
        # DETERMINE MINIMUM BID
        # ==========================================

        if highest_bid is None:

            minimum_bid = float(
                starting_price
            )

        else:

            minimum_bid = float(
                highest_bid
            ) + 1

        # ==========================================
        # BID MUST BE HIGHER
        # ==========================================

        if bid_amount < minimum_bid:

            return redirect(
                url_for(
                    "bidder_auction_details",
                    auction_id=auction_id
                )
            )

        # ==========================================
        # INSERT BID
        # ==========================================

        cur.execute("""
            INSERT INTO bids
            (
                auction_id,
                bidder_id,
                bid_amount,
                bid_status,
                created_at
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                NOW()
            )
        """, (
            auction_id,
            bidder_id,
            bid_amount,
            "Pending"
        ))

        # ==========================================
        # GET NEW BID ID
        # ==========================================

        bid_id = cur.lastrowid

        # ==========================================
        # CREATE SELLER NOTIFICATION
        # ==========================================

        seller_message = (
            f'New bid of ₹{bid_amount:,.2f} has been placed '
            f'on your auction "{auction_title}".'
        )

        cur.execute("""
            INSERT INTO notifications
            (
                recipient_id,
                recipient_role,
                sender_id,
                sender_role,
                notification_type,
                message,
                auction_id,
                bid_id,
                is_read
            )
            VALUES
            (
                %s,
                'seller',
                %s,
                'bidder',
                %s,
                %s,
                %s,
                %s,
                0
            )
        """, (
            seller_id,
            bidder_id,
            "new_bid",
            seller_message,
            auction_id,
            bid_id
        ))

        # ==========================================
        # SAVE BID
        # ==========================================

        mysql.connection.commit()

    except Exception:

        mysql.connection.rollback()

        raise

    finally:

        cur.close()

    # ==========================================
    # RETURN TO AUCTION DETAILS
    # ==========================================

    return redirect(
        url_for(
            "bidder_auction_details",
            auction_id=auction_id
        )
    )
# =========================================================
# BIDDER MY BIDS
# =========================================================
@app.route("/bidder_mybids")
def bidder_mybids():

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

    bidder_id = session["user_id"]

    # ==========================================
    # DATABASE
    # ==========================================

    cur = mysql.connection.cursor()

    # ==========================================
    # GET ONLY HIGHEST BID OF BIDDER
    # FOR EACH AUCTION
    # ==========================================

    cur.execute("""
        SELECT
            b.bid_id,
            b.auction_id,
            b.bidder_id,
            b.bid_amount,
            b.bid_status,
            b.created_at,

            a.seller_id,
            a.title,
            a.description,
            a.category,
            a.image_path,
            a.starting_price,
            a.reserve_price,
            a.starting_date,
            a.ending_date,
            a.status,
            a.created_at

        FROM bids b

        INNER JOIN auctions a
            ON b.auction_id = a.auction_id

        INNER JOIN (
            SELECT
                auction_id,
                MAX(bid_amount) AS max_bid

            FROM bids

            WHERE bidder_id = %s

            GROUP BY auction_id

        ) highest

            ON b.auction_id = highest.auction_id
            AND b.bid_amount = highest.max_bid

        WHERE b.bidder_id = %s

        ORDER BY b.created_at DESC, b.bid_id DESC

    """, (bidder_id, bidder_id))

    bid_rows = cur.fetchall()

    # ==========================================
    # BID DATA
    # ==========================================

    bid_data = []

    for row in bid_rows:

        # ======================================
        # BID INFORMATION
        # ======================================

        bid_id = row[0]
        auction_id = row[1]
        bid_bidder_id = row[2]
        bid_amount = row[3]
        bid_status = row[4]
        bid_created_at = row[5]

        # ======================================
        # AUCTION INFORMATION
        # ======================================

        seller_id = row[6]
        title = row[7]
        description = row[8]
        category = row[9]
        image_path = row[10]
        starting_price = row[11]
        reserve_price = row[12]
        starting_date = row[13]
        ending_date = row[14]
        auction_status = row[15]
        auction_created_at = row[16]

        # ==========================================
        # GET CURRENT HIGHEST BID
        # ==========================================

        cur.execute("""
            SELECT
                bid_id,
                bidder_id,
                bid_amount,
                bid_status,
                created_at

            FROM bids

            WHERE auction_id = %s

            ORDER BY
                bid_amount DESC,
                created_at ASC,
                bid_id ASC

            LIMIT 1

        """, (auction_id,))

        highest_bid_row = cur.fetchone()

        # ==========================================
        # CURRENT BID
        # ==========================================

        if highest_bid_row:

            highest_bid_id = highest_bid_row[0]
            highest_bidder_id = highest_bid_row[1]
            current_bid = highest_bid_row[2]

        else:

            highest_bid_id = None
            highest_bidder_id = None
            current_bid = starting_price

        # ==========================================
        # CHECK CURRENT HIGHEST BIDDER
        # ==========================================

        is_highest_bidder = (

            highest_bidder_id is not None

            and

            int(highest_bidder_id) == int(bidder_id)

        )

        # ==========================================
        # TIME LEFT
        # ==========================================

        time_left = get_time_left(
            ending_date
        )

        # ==========================================
        # AUCTION DICTIONARY
        # ==========================================

        auction = {

            "auction_id": auction_id,
            "seller_id": seller_id,
            "title": title,
            "description": description,
            "category": category,
            "image_path": image_path,
            "starting_price": starting_price,
            "reserve_price": reserve_price,
            "starting_date": starting_date,
            "ending_date": ending_date,
            "status": auction_status,
            "created_at": auction_created_at,
            "current_bid": current_bid

        }

        # ==========================================
        # BID DICTIONARY
        # ==========================================

        bid = {

            "bid_id": bid_id,
            "auction_id": auction_id,
            "bidder_id": bid_bidder_id,
            "bid_amount": bid_amount,
            "bid_status": bid_status,
            "created_at": bid_created_at

        }

        # ==========================================
        # ADD BID DATA
        # ==========================================

        bid_data.append({

            "bid": bid,
            "auction": auction,
            "bid_amount": bid_amount,
            "current_bid": current_bid,
            "is_highest_bidder": is_highest_bidder,
            "time_left": time_left

        })

    # ==========================================
    # CLOSE DATABASE
    # ==========================================

    cur.close()

    # ==========================================
    # DISPLAY PAGE
    # ==========================================

    return render_template(
        "bidder/bidder_mybids.html",
        my_bids=bid_data
    )

# =========================================================
# BIDDER WATCHLIST
# =========================================================

@app.route("/bidder_watchlist")
def bidder_watchlist():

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
    # DISPLAY WATCHLIST PAGE
    # ==========================================

    return render_template(
        "bidder/bidder_watchlist.html"
    )

@app.route("/check_watchlist_auctions", methods=["POST"])
def check_watchlist_auctions():

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return {
            "success": False,
            "message": "Not logged in"
        }, 401

    # ==========================================
    # CHECK BIDDER ROLE
    # ==========================================

    if session.get("role") != "Bidder":
        return {
            "success": False,
            "message": "Unauthorized"
        }, 403

    # ==========================================
    # GET AUCTION IDS FROM REQUEST
    # ==========================================

    data = request.get_json(silent=True) or {}

    auction_ids = data.get("auction_ids", [])

    if not isinstance(auction_ids, list):
        return {
            "success": False,
            "message": "Invalid auction IDs"
        }, 400

    # ==========================================
    # CLEAN AUCTION IDS
    # ==========================================

    clean_ids = []

    for auction_id in auction_ids:

        try:
            clean_ids.append(int(auction_id))
        except (ValueError, TypeError):
            continue

    # ==========================================
    # NOTHING TO CHECK
    # ==========================================

    if not clean_ids:
        return {
            "success": True,
            "active_ids": []
        }

    # ==========================================
    # CREATE SQL PLACEHOLDERS
    # ==========================================

    placeholders = ",".join(
        ["%s"] * len(clean_ids)
    )

    # ==========================================
    # CHECK ACTIVE AUCTIONS
    # ==========================================

    cursor = mysql.connection.cursor()

    query = f"""
        SELECT auction_id
        FROM auctions
        WHERE auction_id IN ({placeholders})
        AND ending_date > NOW()
        AND status = 'Live'
    """

    cursor.execute(
        query,
        tuple(clean_ids)
    )

    rows = cursor.fetchall()

    cursor.close()

    # ==========================================
    # GET ACTIVE IDS
    # ==========================================

    active_ids = [
        str(row[0])
        for row in rows
    ]

    # ==========================================
    # RETURN ACTIVE AUCTIONS
    # ==========================================

    return {
        "success": True,
        "active_ids": active_ids
    }

# =========================================================
# BIDDER FEEDBACK PAGE
# =========================================================

@app.route("/bidder_feedback", methods=["GET", "POST"])
def bidder_feedback():

    # ------------------------------
    # LOGIN CHECK
    # ------------------------------
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "Bidder":
        return redirect(url_for("login"))

    bidder_id = session["user_id"]

    cur = mysql.connection.cursor()

    # =====================================================
    # SUBMIT REVIEW
    # =====================================================
    if request.method == "POST":

        auction_id = request.form.get("auction_id")
        rating = request.form.get("rating")
        review_text = request.form.get("review_text")

        # Selected auction
        cur.execute("""
            SELECT seller_id, title
            FROM auctions
            WHERE auction_id = %s
        """, (auction_id,))

        auction = cur.fetchone()

        if auction:
            seller_id = auction[0]
            auction_title = auction[1]

            # seller_reviews table मध्ये save करा
            cur.execute("""
                INSERT INTO seller_reviews
                (seller_id, bidder_id, auction_title, rating, review_text)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                seller_id,
                bidder_id,
                auction_title,
                rating,
                review_text
            ))

            mysql.connection.commit()
            flash("Review submitted successfully!", "success")

        return redirect(url_for("bidder_feedback"))

    # =====================================================
    # DROPDOWN
    # =====================================================
    cur.execute("""
        SELECT DISTINCT
            a.auction_id,
            a.title
        FROM bids b
        JOIN auctions a
            ON b.auction_id = a.auction_id
        WHERE b.bidder_id = %s
        ORDER BY a.title ASC
    """, (bidder_id,))

    auctions = cur.fetchall()

    # =====================================================
    # COMMUNITY REVIEWS
    # =====================================================
    cur.execute("""
        SELECT
            u.name,
            sr.auction_title,
            sr.rating,
            sr.review_text,
            sr.created_at
        FROM seller_reviews sr
        JOIN user_registration u
            ON sr.bidder_id = u.id
        ORDER BY sr.created_at DESC
    """)

    reviews = cur.fetchall()

    # =====================================================
    # SUMMARY STATS
    # =====================================================
    cur.execute("""
        SELECT AVG(rating), COUNT(*)
        FROM seller_reviews
    """)

    stats = cur.fetchone()

    average_rating = round(stats[0], 1) if stats[0] else 0
    total_reviews = stats[1] if stats[1] else 0

    cur.execute("""
        SELECT COUNT(*)
        FROM seller_reviews
        WHERE rating >= 4
    """)

    positive = cur.fetchone()[0]

    positive_feedback = (
        int((positive / total_reviews) * 100)
        if total_reviews else 0
    )

    cur.close()

    return render_template(
        "bidder/bidder_feedback.html",
        auctions=auctions,
        reviews=reviews,
        average_rating=average_rating,
        total_reviews=total_reviews,
        positive_feedback=positive_feedback
    )
# =========================================================
# BIDDER NOTIFICATIONS
# =========================================================
@app.route("/bidder_notifications")
def bidder_notifications():

    # =====================================================
    # CHECK LOGIN
    # =====================================================

    if "user_id" not in session:
        return redirect(url_for("login"))

    # =====================================================
    # CHECK ROLE
    # =====================================================

    if session.get("role") != "Bidder":
        return redirect(url_for("login"))

    bidder_id = session["user_id"]

    cur = None

    try:

        cur = mysql.connection.cursor()

        print("====================================")
        print("BIDDER NOTIFICATION DEBUG")
        print("Logged-in bidder ID:", bidder_id)
        print("Logged-in role:", session.get("role"))
        print("====================================")

        # =================================================
        # GET NOTIFICATIONS
        # =================================================

        cur.execute("""
            SELECT
                notification_id,
                recipient_id,
                recipient_role,
                sender_id,
                sender_role,
                notification_type,
                message,
                auction_id,
                bid_id,
                is_read,
                created_at
            FROM notifications
            WHERE recipient_id = %s
              AND recipient_role = 'bidder'
            ORDER BY created_at DESC
        """, (bidder_id,))

        notifications = cur.fetchall()

        print("Notifications found:", len(notifications))
        print("Notification data:", notifications)

        # =================================================
        # GET UNREAD COUNT
        # =================================================

        cur.execute("""
            SELECT COUNT(*)
            FROM notifications
            WHERE recipient_id = %s
              AND recipient_role = 'bidder'
              AND is_read = 0
        """, (bidder_id,))

        result = cur.fetchone()

        print("Unread query result:", result)

        unread_count = result[0] if result else 0

        print("Unread count:", unread_count)

        # =================================================
        # CLOSE
        # =================================================

        cur.close()

        # =================================================
        # SEND TO TEMPLATE
        # =================================================

        return render_template(
            "bidder/bidder_notifications.html",
            notifications=notifications,
            unread_count=unread_count
        )

    except Exception as e:

        print("====================================")
        print("BIDDER NOTIFICATION ERROR")
        print(type(e).__name__)
        print(str(e))
        print("====================================")

        if cur:
            cur.close()

        return (
            "Bidder notification database error: "
            + str(e)
        ), 500


# =========================================================
# BIDDER mark-notification
# =========================================================
@app.route(
        "/mark-bidder-notification-read/<int:notification_id>",
        methods=["POST"]
 )
def mark_bidder_notification_read(notification_id):

        # -----------------------------------------------------
        # CHECK LOGIN
        # -----------------------------------------------------

        if "user_id" not in session:
            return redirect(url_for("login"))

        # -----------------------------------------------------
        # CHECK ROLE
        # -----------------------------------------------------

        if session.get("role") != "Bidder":
            return redirect(url_for("login"))

        bidder_id = session["user_id"]

        cur = None

        try:

            cur = mysql.connection.cursor()

            # -------------------------------------------------
            # MARK ONLY THIS BIDDER'S NOTIFICATION AS READ
            # -------------------------------------------------

            cur.execute("""
                UPDATE notifications
                SET is_read = 1
                WHERE notification_id = %s
                  AND recipient_id = %s
                  AND recipient_role = 'bidder'
            """, (
                notification_id,
                bidder_id
            ))

            mysql.connection.commit()

            cur.close()

            # -------------------------------------------------
            # RETURN TO NOTIFICATIONS
            # -------------------------------------------------

            return redirect(
                url_for("bidder_notifications")
            )

        except Exception as e:

            if cur:
                mysql.connection.rollback()
                cur.close()

            print("Mark Bidder Notification Read Error:", e)

            return (
                "Something went wrong while marking notification as read."
            ), 500
# =========================================================
# MARK ALL BIDDER NOTIFICATIONS AS READ
# =========================================================

@app.route(
    "/bidder_notifications/mark-all-read",
    methods=["POST"]
)
def mark_all_bidder_notifications_read():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "Bidder":
        return redirect(url_for("login"))

    bidder_id = session["user_id"]

    cur = mysql.connection.cursor()

    try:

        cur.execute("""
            UPDATE notifications

            SET is_read = 1

            WHERE recipient_id = %s
            AND recipient_role = 'bidder'
            AND is_read = 0
        """, (bidder_id,))

        mysql.connection.commit()

        cur.close()

        return redirect(
            url_for("bidder_notifications")
        )

    except Exception as e:

        mysql.connection.rollback()

        cur.close()

        print(
            "Mark All Notifications Error:",
            e
        )

        return "Something went wrong.", 500

# =========================================================
    # DELETE BIDDER NOTIFICATION
    # =========================================================

@app.route(
        "/bidder_notifications/delete/<int:notification_id>",
        methods=["POST"]
)
def delete_bidder_notification(notification_id):

        if "user_id" not in session:
            return redirect(url_for("login"))

        if session.get("role") != "Bidder":
            return redirect(url_for("login"))

        bidder_id = session["user_id"]

        cur = mysql.connection.cursor()

        try:

            cur.execute("""
                DELETE FROM notifications

                WHERE notification_id = %s
                AND recipient_id = %s
                AND recipient_role = 'bidder'
            """, (
                notification_id,
                bidder_id
            ))

            mysql.connection.commit()

            cur.close()

            return redirect(
                url_for("bidder_notifications")
            )

        except Exception as e:

            mysql.connection.rollback()

            cur.close()

            print(
                "Delete Notification Error:",
                e
            )

            return "Something went wrong.", 500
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


        # --------------------------------------
        # PROFILE IMAGE UPLOAD
        # --------------------------------------

        profile_pic = None

        image = request.files.get("profile_pic")

        if image and image.filename:

            original_filename = secure_filename(image.filename)

            if original_filename:

                extension = os.path.splitext(
                    original_filename
                )[1].lower()

                filename = (
                    f"profile_{user_id}_{uuid.uuid4().hex}{extension}"
                )

                upload_folder = os.path.join(
                    app.root_path,
                    "static",
                    "image"
                )

                os.makedirs(upload_folder, exist_ok=True)

                image.save(
                    os.path.join(upload_folder, filename)
                )

                # Path stored in MySQL
                profile_pic = "image/" + filename


        # --------------------------------------
        # UPDATE DATABASE
        # --------------------------------------

        if profile_pic:

            cur.execute("""
                UPDATE user_registration
                SET
                    name = %s,
                    mobile = %s,
                    address = %s,
                    profile_pic = %s
                WHERE id = %s
                AND role = 'Bidder'
            """, (
                name,
                mobile,
                address,
                profile_pic,
                user_id
            ))

        else:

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
            status,
            profile_pic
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

        "status": user[7],

        "profile_pic": user[8]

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

    # ==========================================
    # UPDATE EXPIRED AUCTIONS
    # ==========================================

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE auctions
        SET status = 'Ended'
        WHERE seller_id = %s
        AND status = 'Live'
        AND ending_date <= NOW()
    """, (seller_id,))

    mysql.connection.commit()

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

    # =========================================
    # image - REQUIRED
    # =========================================

    image = request.files.get("image")

    if not image or not image.filename:
        return render_template(
            "seller/seller_add_auctions.html",
            error="Please upload the image."
        )

    original_filename = secure_filename(
        image.filename
    )

    if not original_filename:
        return render_template(
            "seller/seller_add_auctions.html",
            error="Please upload a valid image."
        )

    extension = os.path.splitext(
        original_filename
    )[1].lower()

    allowed_extensions = {
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".webp"
    }

    if extension not in allowed_extensions:
        return render_template(
            "seller/seller_add_auctions.html",
              error="Please upload a valid image (JPG, JPEG, PNG, GIF or WEBP)."
        )

    filename = uuid.uuid4().hex + extension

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
    # GET NEW AUCTION ID
    # ==========================================

    auction_id = cur.lastrowid

    # ==========================================
    # GET ALL ADMINS
    # ==========================================

    cur.execute("""
        SELECT id
        FROM user_registration
        WHERE role = 'admin'
    """)

    admins = cur.fetchall()

    # ==========================================
    # ADMIN AUCTION NOTIFICATION
    # ==========================================

    message = (
        f'New auction "{title}" has been added '
        f'by seller {session.get("name", "Unknown")}. '
        f'Starting price: ₹{starting_price_value:,.2f}.'
    )

    for admin in admins:
        admin_id = admin[0]

        cur.execute("""
            INSERT INTO notifications
            (
                recipient_id,
                recipient_role,
                sender_id,
                sender_role,
                notification_type,
                message,
                auction_id,
                bid_id,
                is_read
            )
            VALUES
            (
                %s,
                'admin',
                %s,
                'seller',
                'auction_added',
                %s,
                %s,
                NULL,
                0
            )
        """, (
            admin_id,
            seller_id,
            message,
            auction_id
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

# =========================================================
# SELLER BIDS
# =========================================================

@app.route("/seller_bids")
def seller_bids():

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
    # DATABASE
    # ==========================================

    cur = mysql.connection.cursor()

    # ==========================================
    # GET SELLER'S AUCTIONS WITH CURRENT BID
    # ==========================================

    cur.execute("""
        SELECT
            a.auction_id,
            a.title,
            a.image_path,
            a.status,

            COALESCE(
                MAX(b.bid_amount),
                0
            ) AS current_bid

        FROM auctions a

        LEFT JOIN bids b
            ON a.auction_id = b.auction_id

        WHERE a.seller_id = %s

        GROUP BY
            a.auction_id,
            a.title,
            a.image_path,
            a.status

        ORDER BY a.auction_id DESC
    """, (seller_id,))

    rows = cur.fetchall()

    # ==========================================
    # CONVERT TUPLES TO DICTIONARIES
    # ==========================================

    auctions = []

    for row in rows:

        auctions.append({
            "auction_id": row[0],
            "title": row[1],
            "image_path": row[2],
            "status": row[3],
            "current_bid": row[4]
        })

    # ==========================================
    # CLOSE DATABASE
    # ==========================================

    cur.close()

    # ==========================================
    # DISPLAY SELLER BIDS
    # ==========================================

    return render_template(
        "seller/seller_bids.html",
        auctions=auctions
    )
# =========================================================
# SELLER REVIEWS
# =========================================================

@app.route("/seller_reviews")
def seller_reviews():

    # ------------------------------------------
    # LOGIN CHECK
    # ------------------------------------------
    if "user_id" not in session:
        return redirect(url_for("login"))

    # ------------------------------------------
    # ROLE CHECK
    # ------------------------------------------
    if session.get("role") != "Seller":
        return redirect(url_for("login"))

    seller_id = session["user_id"]

    cur = mysql.connection.cursor()

    # ------------------------------------------
    # GET ALL REVIEWS OF THIS SELLER
    # ------------------------------------------
    cur.execute("""
        SELECT
            sr.review_id,
            u.name,
            sr.auction_title,
            sr.rating,
            sr.review_text,
            sr.created_at
        FROM seller_reviews sr
        JOIN user_registration u
            ON sr.bidder_id = u.id
        WHERE sr.seller_id = %s
        ORDER BY sr.created_at DESC
    """, (seller_id,))

    review_rows = cur.fetchall()

    # ------------------------------------------
    # AVERAGE RATING
    # ------------------------------------------
    cur.execute("""
        SELECT AVG(rating), COUNT(*)
        FROM seller_reviews
        WHERE seller_id = %s
    """, (seller_id,))

    stats = cur.fetchone()

    average_rating = round(stats[0], 1) if stats[0] else 0
    total_reviews = stats[1] if stats[1] else 0

    # ------------------------------------------
    # POSITIVE FEEDBACK %
    # ------------------------------------------
    cur.execute("""
        SELECT COUNT(*)
        FROM seller_reviews
        WHERE seller_id = %s
        AND rating >= 4
    """, (seller_id,))

    positive_count = cur.fetchone()[0]

    if total_reviews > 0:
        positive_feedback = int((positive_count / total_reviews) * 100)
    else:
        positive_feedback = 0

    cur.close()

    return render_template(
        "seller/seller_reviews.html",
        reviews=review_rows,
        average_rating=average_rating,
        total_reviews=total_reviews,
        positive_feedback=positive_feedback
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

    # CHECK LOGIN
    if "user_id" not in session:
        return redirect(url_for("login"))

    # CHECK ROLE
    if session.get("role") != "Seller":
        return redirect(url_for("login"))

    user_id = session["user_id"]
    cur = mysql.connection.cursor()

    # =====================================================
    # UPDATE PROFILE
    # =====================================================
    if request.method == "POST":

        name = request.form.get("name", "").strip()
        mobile = request.form.get("mobile", "").strip()
        address = request.form.get("address", "").strip()

        profile_pic = None

        # GET IMAGE FROM FORM
        image = request.files.get("profile_pic")

        if image and image.filename != "":

            filename = secure_filename(image.filename)

            extension = os.path.splitext(filename)[1].lower()

            unique_name = (
                f"seller_{user_id}_{uuid.uuid4().hex}{extension}"
            )

            upload_path = os.path.join(
                app.root_path,
                "static",
                "image"
            )

            os.makedirs(upload_path, exist_ok=True)

            image.save(os.path.join(upload_path, unique_name))

            # VALUE STORED IN DATABASE
            profile_pic = f"image/{unique_name}"

        # UPDATE WITH IMAGE
        if profile_pic:

            cur.execute("""
                UPDATE user_registration
                SET
                    name = %s,
                    mobile = %s,
                    address = %s,
                    profile_pic = %s
                WHERE id = %s
                AND role = 'Seller'
            """, (
                name,
                mobile,
                address,
                profile_pic,
                user_id
            ))

        # UPDATE WITHOUT IMAGE
        else:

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
        cur.close()

        return redirect(url_for("seller_profile"))

    # =====================================================
    # GET PROFILE
    # =====================================================
    cur.execute("""
        SELECT
            id,
            role,
            name,
            mobile,
            email,
            address,
            created_at,
            status,
            profile_pic
        FROM user_registration
        WHERE id = %s
        AND role = 'Seller'
    """, (user_id,))

    user = cur.fetchone()

    # =====================================================
    # GET TOTAL AUCTIONS LISTED BY THIS SELLER
    # =====================================================

    cur.execute("""
        SELECT COUNT(*)
        FROM auctions
        WHERE seller_id = %s
    """, (user_id,))

    total_auctions = cur.fetchone()[0]

    # =====================================================
    # GET TOTAL ACTIVE / LIVE AUCTIONS
    # =====================================================

    cur.execute("""
        SELECT COUNT(*)
        FROM auctions
        WHERE seller_id = %s
        AND status = 'Live'
    """, (user_id,))

    active_auctions = cur.fetchone()[0]

    # =====================================================
    # GET TOTAL ENDED / CLOSED AUCTIONS
    # =====================================================

    cur.execute("""
        SELECT COUNT(*)
        FROM auctions
        WHERE seller_id = %s
        AND status = 'ended'
    """, (user_id,))

    ended_auctions = cur.fetchone()[0]

    # =====================================================
    # GET TOTAL BIDS ON ALL AUCTIONS OF THIS SELLER
    # =====================================================

    cur.execute("""
        SELECT COUNT(*)
        FROM bids b
        INNER JOIN auctions a
            ON b.auction_id = a.auction_id
        WHERE a.seller_id = %s
    """, (user_id,))

    total_bids = cur.fetchone()[0]

    cur.close()

    seller = {
        "id": user[0],
        "role": user[1],
        "name": user[2],
        "mobile": user[3],
        "email": user[4],
        "address": user[5],
        "created_at": user[6],
        "status": user[7],
        "profile_pic": user[8],

        "total_auctions": total_auctions,
        "active_auctions": active_auctions,
        "ended_auctions": ended_auctions,
        "total_bids": total_bids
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

    # ==========================================
    # CHECK LOGIN
    # ==========================================

    if "user_id" not in session:
        return redirect(url_for("login"))

    # ==========================================
    # CHECK SELLER ROLE
    # ==========================================

    if session.get("role") != "Seller":
        return redirect(url_for("login"))

    seller_id = session["user_id"]

    cur = mysql.connection.cursor()

    try:

        # ==========================================
        # GET SELLER NOTIFICATIONS
        # ==========================================

        cur.execute("""
            SELECT
                notification_id,
                notification_type,
                message,
                auction_id,
                bid_id,
                is_read,
                created_at

            FROM notifications

            WHERE recipient_id = %s
            AND recipient_role = 'seller'

            ORDER BY created_at DESC
        """, (seller_id,))

        notifications = cur.fetchall()


        # ==========================================
        # UNREAD COUNT
        # ==========================================

        cur.execute("""
            SELECT COUNT(*)
            FROM notifications
            WHERE recipient_id = %s
            AND recipient_role = 'seller'
            AND is_read = 0
        """, (seller_id,))

        unread_count = cur.fetchone()[0]


        cur.close()


        return render_template(
            "seller/seller_notification.html",
            notifications=notifications,
            unread_count=unread_count
        )


    except Exception as e:

        if cur:
            cur.close()

        print("Seller Notification Error:", e)

        return (
            "Something went wrong while loading seller notifications."
        ), 500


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

    # ==========================================
    # UPDATE EXPIRED AUCTION
    # ==========================================

    cur.execute("""
        UPDATE auctions
        SET status = 'Ended'
        WHERE auction_id = %s
        AND seller_id = %s
        AND status = 'Live'
        AND ending_date <= NOW()
    """, (
        auction_id,
        seller_id
    ))

    mysql.connection.commit()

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


@app.route("/seller_view_bids/<int:auction_id>")
def seller_view_bids(auction_id):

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
    # DATABASE
    # ==========================================

    cur = mysql.connection.cursor()

    # ==========================================
    # GET SELLER'S AUCTION
    # ==========================================

    cur.execute("""
        SELECT
            auction_id,
            title,
            image_path,
            status
        FROM auctions
        WHERE auction_id = %s
        AND seller_id = %s
    """, (
        auction_id,
        seller_id
    ))

    auction_row = cur.fetchone()

    # ==========================================
    # AUCTION NOT FOUND
    # ==========================================

    if auction_row is None:

        cur.close()

        return "Auction not found", 404

    # ==========================================
    # CONVERT AUCTION TO DICTIONARY
    # ==========================================

    auction = {
        "auction_id": auction_row[0],
        "title": auction_row[1],
        "image_path": auction_row[2],
        "status": auction_row[3]
    }

    # ==========================================
    # GET BIDS
    # ==========================================

    cur.execute("""
        SELECT
            b.bid_id,
            b.bid_amount,
            b.bid_status,
            b.created_at,

            u.name,
            u.email

        FROM bids b

        INNER JOIN user_registration u
            ON b.bidder_id = u.id

        WHERE b.auction_id = %s

        ORDER BY
            b.bid_amount DESC,
            b.created_at ASC,
            b.bid_id ASC
    """, (
        auction_id,
    ))

    bid_rows = cur.fetchall()

    # ==========================================
    # CONVERT BIDS TO DICTIONARIES
    # ==========================================

    bids = []

    for row in bid_rows:

        bids.append({

            "bid_id": row[0],

            "bid_amount": row[1],

            "bid_status": row[2],

            "created_at": row[3],

            "name": row[4],

            "email": row[5]

        })

    # ==========================================
    # CLOSE DATABASE
    # ==========================================

    cur.close()

    # ==========================================
    # DISPLAY PAGE
    # ==========================================

    return render_template(
        "seller/seller_view_bids.html",
        auction=auction,
        bids=bids
    )

# =========================================================
# SELLER LIVE AUCTIONS
# =========================================================

@app.route("/seller_live_auctions")
def seller_live_auctions():

    return render_template(
        "seller/seller_live_auctions.html"
    )

@app.route('/accept-bid/<int:bid_id>', methods=['POST'])
def accept_bid(bid_id):

    cur = None

    try:

        # =====================================================
        # CHECK SELLER LOGIN
        # =====================================================

        if "user_id" not in session:
            return redirect(url_for("login"))

        if session.get("role") != "Seller":
            return redirect(url_for("login"))

        seller_id = session["user_id"]


        # =====================================================
        # DATABASE CURSOR
        # =====================================================

        cur = mysql.connection.cursor()


        # =====================================================
        # GET BID + AUCTION INFORMATION
        # =====================================================

        cur.execute("""
            SELECT
                b.bid_id,
                b.auction_id,
                b.bidder_id,
                b.bid_amount,
                b.bid_status,

                a.title,
                a.status,
                a.seller_id

            FROM bids b

            INNER JOIN auctions a
                ON b.auction_id = a.auction_id

            WHERE b.bid_id = %s

            FOR UPDATE
        """, (bid_id,))

        bid = cur.fetchone()


        # =====================================================
        # BID NOT FOUND
        # =====================================================

        if not bid:

            cur.close()

            return "Bid not found", 404


        # =====================================================
        # GET DATA
        # =====================================================

        selected_bid_id = bid[0]
        auction_id = bid[1]
        winner_bidder_id = bid[2]
        bid_amount = bid[3]
        current_bid_status = bid[4]

        auction_title = bid[5]
        auction_status = bid[6]
        auction_seller_id = bid[7]


        # =====================================================
        # SECURITY CHECK
        # SELLER MUST OWN THE AUCTION
        # =====================================================

        if auction_seller_id != seller_id:

            cur.close()

            return "Unauthorized", 403


        # =====================================================
        # AUCTION MUST BE LIVE
        # =====================================================

        if auction_status != "Live":

            cur.close()

            return (
                "This auction is no longer live. "
                "A bid cannot be accepted."
            ), 400


        # =====================================================
        # BID MUST BE PENDING
        # =====================================================

        if current_bid_status != "Pending":

            cur.close()

            return (
                "This bid has already been processed."
            ), 400


        # =====================================================
        # 1. ACCEPT SELECTED BID
        # =====================================================

        cur.execute("""
            UPDATE bids

            SET bid_status = 'won'

            WHERE bid_id = %s
        """, (selected_bid_id,))


        # =====================================================
        # 2. GET ALL OTHER BIDDERS
        # =====================================================

        cur.execute("""
            SELECT
                bid_id,
                bidder_id

            FROM bids

            WHERE auction_id = %s
            AND bid_id != %s
        """, (
            auction_id,
            selected_bid_id
        ))

        other_bids = cur.fetchall()


        # =====================================================
        # 3. REJECT ALL OTHER BIDS
        # =====================================================

        cur.execute("""
            UPDATE bids

            SET bid_status = 'Lost'

            WHERE auction_id = %s
            AND bid_id != %s
        """, (
            auction_id,
            selected_bid_id
        ))


        # =====================================================
        # 4. END AUCTION
        # =====================================================

        cur.execute("""
            UPDATE auctions

            SET status = 'Ended'

            WHERE auction_id = %s
        """, (auction_id,))


        # =====================================================
        # 5. NOTIFICATION FOR WINNING BIDDER
        # =====================================================

        winner_message = (
            f"Congratulations! Your bid of "
            f"₹{float(bid_amount):,.2f} for "
            f"'{auction_title}' has been accepted. "
            f"You are the winner!"
        )


        cur.execute("""
            INSERT INTO notifications
            (
                recipient_id,
                recipient_role,
                sender_id,
                sender_role,
                notification_type,
                message,
                auction_id,
                bid_id,
                is_read
            )

            VALUES
            (
                %s,
                'bidder',
                %s,
                'seller',
                %s,
                %s,
                %s,
                %s,
                0
            )
        """, (
            winner_bidder_id,
            seller_id,
            "bid_accepted",
            winner_message,
            auction_id,
            selected_bid_id
        ))


        # =====================================================
        # 6. NOTIFICATION FOR OTHER BIDDERS
        # =====================================================

        for other_bid in other_bids:

            other_bid_id = other_bid[0]
            other_bidder_id = other_bid[1]


            rejected_message = (
                f"Your bid for '{auction_title}' "
                f"was not accepted. "
                f"Another bidder has won this auction."
            )


            cur.execute("""
                INSERT INTO notifications
                (
                    recipient_id,
                    recipient_role,
                    sender_id,
                    sender_role,
                    notification_type,
                    message,
                    auction_id,
                    bid_id,
                    is_read
                )

                VALUES
                (
                    %s,
                    'bidder',
                    %s,
                    'seller',
                    %s,
                    %s,
                    %s,
                    %s,
                    0
                )
            """, (
                other_bidder_id,
                seller_id,
                "bid_rejected",
                rejected_message,
                auction_id,
                other_bid_id
            ))


        # =====================================================
        # COMMIT EVERYTHING
        # =====================================================

        mysql.connection.commit()


        # =====================================================
        # CLOSE CURSOR
        # =====================================================

        cur.close()


        # =====================================================
        # RETURN TO VIEW BIDS
        # =====================================================

        return redirect(
            url_for(
                "seller_view_bids",
                auction_id=auction_id
            )
        )



    except Exception as e:

        if cur:

            try:

                mysql.connection.rollback()

            except:

                pass

            try:

                cur.close()

            except:

                pass

        print("\n==========================================")

        print("ACCEPT BID ERROR")

        print("==========================================")

        print("ERROR TYPE:", type(e).__name__)

        print("ERROR:", str(e))

        print("==========================================\n")

        return f"Accept Bid Error: {str(e)}", 500

def check_auction_notifications():

        cur = mysql.connection.cursor()

        try:

            # =====================================================
            # GET ALL LIVE AUCTIONS
            # =====================================================

            cur.execute("""
                SELECT
                    auction_id,
                    seller_id,
                    title,
                    ending_date
                FROM auctions
                WHERE status = 'Live'
            """)

            auctions = cur.fetchall()

            now = datetime.now()

            for auction in auctions:

                auction_id = auction[0]
                seller_id = auction[1]
                auction_title = auction[2]
                ending_date = auction[3]

                # =================================================
                # TIME REMAINING
                # =================================================

                time_remaining = ending_date - now

                # =================================================
                # AUCTION ENDED
                # =================================================

                if time_remaining.total_seconds() <= 0:

                    # ==========================================
                    # FIND HIGHEST BID
                    # ==========================================

                    cur.execute("""
                        SELECT
                            b.bid_id,
                            b.bidder_id,
                            b.bid_amount,
                            u.name,
                            u.email
                        FROM bids b
                        INNER JOIN user_registration u
                            ON b.bidder_id = u.id
                        WHERE b.auction_id = %s
                        ORDER BY
                            b.bid_amount DESC,
                            b.created_at ASC,
                            b.bid_id ASC
                        LIMIT 1
                    """, (
                        auction_id,
                    ))

                    winner = cur.fetchone()

                    # ==========================================
                    # WINNER INFORMATION
                    # ==========================================

                    winner_bid_id = None
                    winner_bidder_id = None
                    winner_name = "No winner"
                    winner_email = ""
                    winning_amount = None

                    if winner:
                        winner_bid_id = winner[0]
                        winner_bidder_id = winner[1]
                        winning_amount = winner[2]
                        winner_name = winner[3]
                        winner_email = winner[4]

                    # ==========================================
                    # MARK WINNING BID
                    # ==========================================

                    if winner_bid_id:
                        cur.execute("""
                            UPDATE bids
                            SET bid_status = 'Won'
                            WHERE bid_id = %s
                        """, (
                            winner_bid_id,
                        ))

                        cur.execute("""
                            UPDATE bids
                            SET bid_status = 'Lost'
                            WHERE auction_id = %s
                              AND bid_id != %s
                        """, (
                            auction_id,
                            winner_bid_id
                        ))

                        # ==========================================
                        # ADMIN AUCTION ENDED NOTIFICATION
                        # ==========================================

                        if winner:

                            admin_message = (
                                f'Auction "{auction_title}" has ended. '
                                f'Winner: {winner_name}. '
                                f'Winning bid: ₹{float(winning_amount):,.2f}.'
                            )

                        else:

                            admin_message = (
                                f'Auction "{auction_title}" has ended '
                                f'with no bids.'
                            )

                        # ==========================================
                        # GET ALL ADMINS
                        # ==========================================

                        cur.execute("""
                            SELECT id
                            FROM user_registration
                            WHERE role = 'admin'
                        """)

                        admins = cur.fetchall()

                        # ==========================================
                        # CREATE ADMIN NOTIFICATION
                        # ==========================================

                        for admin in admins:

                            admin_id = admin[0]

                            # ------------------------------------------
                            # PREVENT DUPLICATE
                            # ------------------------------------------

                            cur.execute("""
                                SELECT notification_id
                                FROM notifications
                                WHERE recipient_id = %s
                                  AND recipient_role = 'admin'
                                  AND auction_id = %s
                                  AND notification_type = 'auction_ended'
                                LIMIT 1
                            """, (
                                admin_id,
                                auction_id
                            ))

                            already_exists = cur.fetchone()

                            if not already_exists:
                                cur.execute("""
                                    INSERT INTO notifications
                                    (
                                        recipient_id,
                                        recipient_role,
                                        sender_id,
                                        sender_role,
                                        notification_type,
                                        message,
                                        auction_id,
                                        bid_id,
                                        is_read,
                                        created_at
                                    )
                                    VALUES
                                    (
                                        %s,
                                        'admin',
                                        NULL,
                                        'system',
                                        'auction_ended',
                                        %s,
                                        %s,
                                        %s,
                                        0,
                                        NOW()
                                    )
                                """, (
                                    admin_id,
                                    admin_message,
                                    auction_id,
                                    winner_bid_id
                                ))

                    # ---------------------------------------------
                    # CHANGE STATUS TO ENDED
                    # ---------------------------------------------

                    cur.execute("""
                        UPDATE auctions
                        SET status = 'Ended'
                        WHERE auction_id = %s
                        AND status = 'Live'
                    """, (
                        auction_id,
                    ))

                    # ---------------------------------------------
                    # CHECK IF END NOTIFICATION ALREADY EXISTS
                    # ---------------------------------------------

                    cur.execute("""
                        SELECT notification_id
                        FROM notifications
                        WHERE recipient_id = %s
                        AND recipient_role = 'seller'
                        AND auction_id = %s
                        AND notification_type = 'auction_ended'
                        LIMIT 1
                    """, (
                        seller_id,
                        auction_id
                    ))

                    existing_notification = cur.fetchone()

                    # ---------------------------------------------
                    # CREATE END NOTIFICATION
                    # ---------------------------------------------

                    if not existing_notification:
                        message = (
                            f'Your auction "{auction_title}" '
                            f'has ended.'
                        )

                        cur.execute("""
                            INSERT INTO notifications
                            (
                                recipient_id,
                                recipient_role,
                                sender_id,
                                sender_role,
                                notification_type,
                                message,
                                auction_id,
                                bid_id,
                                is_read,
                                created_at
                            )
                            VALUES
                            (
                                %s,
                                'seller',
                                NULL,
                                'system',
                                'auction_ended',
                                %s,
                                %s,
                                NULL,
                                0,
                                NOW()
                            )
                        """, (
                            seller_id,
                            message,
                            auction_id
                        ))


                # =================================================
                # AUCTION ENDING SOON
                # =================================================

                elif time_remaining <= timedelta(minutes=10):

                    # ---------------------------------------------
                    # CHECK IF ENDING SOON NOTIFICATION EXISTS
                    # ---------------------------------------------

                    cur.execute("""
                        SELECT notification_id
                        FROM notifications
                        WHERE recipient_id = %s
                        AND recipient_role = 'seller'
                        AND auction_id = %s
                        AND notification_type = 'auction_ending'
                        LIMIT 1
                    """, (
                        seller_id,
                        auction_id
                    ))

                    existing_notification = cur.fetchone()

                    # ---------------------------------------------
                    # CREATE ENDING SOON NOTIFICATION
                    # ---------------------------------------------

                    if not existing_notification:
                        minutes_left = max(
                            1,
                            int(
                                time_remaining.total_seconds() // 60
                            )
                        )

                        message = (
                            f'Your auction "{auction_title}" '
                            f'is ending soon. '
                            f'Only {minutes_left} minute(s) remaining.'
                        )

                        cur.execute("""
                            INSERT INTO notifications
                            (
                                recipient_id,
                                recipient_role,
                                sender_id,
                                sender_role,
                                notification_type,
                                message,
                                auction_id,
                                bid_id,
                                is_read,
                                created_at
                            )
                            VALUES
                            (
                                %s,
                                'seller',
                                NULL,
                                'system',
                                'auction_ending',
                                %s,
                                %s,
                                NULL,
                                0,
                                NOW()
                            )
                        """, (
                            seller_id,
                            message,
                            auction_id
                        ))

            # =====================================================
            # SAVE CHANGES
            # =====================================================

            mysql.connection.commit()

        except Exception as e:

            mysql.connection.rollback()

            print(
                "Auction Notification Checker Error:",
                e
            )

        finally:

            cur.close()

@app.route("/admin/notification-status")
def admin_notification_status():

    if "user_id" not in session:
        return {
            "unread": False
        }

    if session.get("role") != "admin":
        return {
            "unread": False
        }

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT COUNT(*)
        FROM notifications
        WHERE recipient_id = %s
        AND recipient_role = 'admin'
        AND is_read = 0
    """, (
        session["user_id"],
    ))

    count = cur.fetchone()[0]

    cur.close()

    return {
        "unread": count > 0
    }

# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)