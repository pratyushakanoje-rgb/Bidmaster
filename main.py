from flask import Flask, render_template, redirect, url_for, request
from flask_mysqldb import MySQL

app = Flask(__name__)

#====Database connection ========
app.secret_key="loq"
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'bidmaster_db'

mysql = MySQL(app)

# =========================
# Public Pages
# =========================

@app.route('/')
def index():
    return render_template('index.html')


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cur = mysql.connection.cursor()

        cur.execute("""
            SELECT role, status
            FROM user_registration
            WHERE email = %s AND password = %s
        """, (email, password))

        user = cur.fetchone()

        cur.close()

        if user:

            role = user[0]
            status = user[1]

            # User is not approved yet
            if status == "Pending":
                return "<h2>Your account is waiting for admin approval.</h2>"

            # User was rejected
            if status == "Rejected":
                return "<h2>Your registration has been rejected by the admin.</h2>"

            # Only Verified users can login
            if status == "Verified":

                if role == "admin":
                    return redirect(url_for("dashboard"))

                elif role == "Seller":
                    return redirect(url_for("seller_dashboard"))

                elif role == "Bidder":
                    return redirect(url_for("bidder_dashboard"))

        else:
            return "<h2>Invalid email or password</h2>"

    return render_template("login.html")

@app.route('/register')
def register():
    return render_template('register.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/reset_passord')
def reset_passord():
    return render_template('reset_passord.html')


@app.route('/reset_successful')
def reset_successful():
    return render_template('reset_successful.html')

@app.route('/pass_Email')
def pass_Email():
    return render_template('pass_Email.html')

@app.route('/reset_Password')
def reset_Password():
    return render_template('reset_Password.html')


@app.route('/pass_otp')
def pass_otp():
    return render_template('pass_otp.html')

@app.route('/bidder_successful', methods=['POST'])
def bidder_successful():
    # Database code
    role = request.form['role']
    name = request.form['name']
    mobile = request.form['mobile']
    email = request.form['email']
    password = request.form['password']

    #===== database connection ====
    cur = mysql.connection.cursor()

    #==== query specification ====
    cur.execute(' INSERT INTO user_registration(role, name, mobile, email, password, status)  VALUES (%s, %s, %s, %s, %s, %s)',(role, name, mobile, email, password,"Pending"))
   #transaction save/commit
    mysql.connection.commit()
    # database close
    cur.close()
    return render_template('bidder_successful.html')

@app.route('/seller_successful', methods=['POST'])
def seller_successful():
    # Database code
    role = request.form['role']
    name = request.form['name']
    mobile = request.form['mobile']
    email = request.form['email']
    password = request.form['password']

    # ===== database connection ====
    cur = mysql.connection.cursor()

    # ==== query specification ====
    cur.execute(' INSERT INTO user_registration(role, name, mobile, email, password, status)  VALUES (%s, %s, %s, %s, %s, %s)',
                (role, name, mobile, email, password,"Pending"))
    # transaction save/commit
    mysql.connection.commit()
    # database close
    cur.close()

    return render_template('seller_successful.html')

# =========================
# Admin Pages
# =========================

@app.route('/dashboard')
def dashboard():
    return render_template('admin/dashboard.html')


@app.route('/user_management')
def user_management():
    cur = mysql.connection.cursor()
    # ================= STATISTICS =================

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
    # ================= RECENTLY REGISTERED USERS =================

    cur.execute("""
        SELECT name, role, email, status
        FROM user_registration
        WHERE role IN ('Seller', 'Bidder')
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_users = cur.fetchall()



    # ================= PENDING USER APPROVALS =================

    cur.execute("""
        SELECT id, name, role, created_at
        FROM user_registration
        WHERE role IN ('Seller', 'Bidder')
        AND status = 'Pending'
        ORDER BY created_at DESC
    """)

    pending_users = cur.fetchall()


    # ================= SELLER MANAGEMENT =================

    cur.execute("""
        SELECT id, name, status
        FROM user_registration
        WHERE role = 'Seller'
        ORDER BY id DESC
        LIMIT 3
    """)

    seller_rows = cur.fetchall()

    sellers = []

    for seller in seller_rows:

        sellers.append({
            'id': seller[0],
            'name': seller[1],
            'products': 0,
            'status': seller[2]
        })


    # ================= BIDDER MANAGEMENT =================

    cur.execute("""
        SELECT id, name, status
        FROM user_registration
        WHERE role = 'Bidder'
        ORDER BY id DESC
        LIMIT 3
    """)

    bidder_rows = cur.fetchall()

    bidders = []

    for bidder in bidder_rows:

        bidders.append({
            'id': bidder[0],
            'name': bidder[1],
            'bids':0,
            'status': bidder[2]
        })


    cur.close()

    return render_template(
        'admin/user_management.html',

        total_users=total_users,
        total_sellers=total_sellers,
        total_bidders=total_bidders,
        pending_count=pending_count,

        recent_users=recent_users,
        pending_users=pending_users,
        sellers=sellers,
        bidders=bidders
    )
@app.route('/approve_user/<int:user_id>')
def approve_user(user_id):

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE user_registration
        SET status = 'Verified'
        WHERE id = %s
    """, (user_id,))

    mysql.connection.commit()
    cur.close()

    return redirect(url_for('user_management'))

@app.route('/reject_user/<int:user_id>')
def reject_user(user_id):

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE user_registration
        SET status = 'Rejected'
        WHERE id = %s
    """, (user_id,))

    mysql.connection.commit()
    cur.close()

    return redirect(url_for('user_management'))



@app.route('/auctions')
def auctions():
    return render_template('admin/auctions.html')


@app.route('/products')
def products():
    return render_template('admin/products.html')


@app.route('/bids')
def bids():
    return render_template('admin/bids.html')


@app.route('/payments')
def payments():
    return render_template('admin/payments.html')


@app.route('/reports')
def reports():
    return render_template('admin/reports.html')


@app.route('/notifications')
def notifications():
    return render_template('admin/notifications.html')


@app.route('/feedback')
def feedback():
    return render_template('admin/feedback.html')


@app.route('/settings')
def settings():
    return render_template('admin/settings.html')


@app.route('/logout')
def logout():
    return redirect(url_for('login'))


@app.route('/approve_all_users')
def approve_all_users():
    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE user_registration
        SET status = 'Verified'
        WHERE status = 'Pending'
    """)

    mysql.connection.commit()
    cur.close()

    return redirect(url_for('user_management'))


@app.route('/recent_users')
def recent_users():

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT  name, role, email, status
        FROM user_registration
        ORDER BY id DESC
        LIMIT 20
    """)

    users = cur.fetchall()

    cur.close()

    return render_template(
        'admin/recent_users.html',
        users=users
    )


@app.route('/a_seller_management')
def a_seller_management():

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT id, name, status
        FROM user_registration
        WHERE role = 'Seller'
        AND status = 'Verified'
        ORDER BY id DESC
    """)

    seller_rows = cur.fetchall()

    sellers = []

    for seller in seller_rows:
        sellers.append({
            'id': seller[0],
            'name': seller[1],
            'products': 0,
            'status': seller[2]
        })

    cur.close()

    return render_template(
        'admin/a_seller_management.html',
        sellers=sellers
    )




@app.route('/a_seller_details')
def a_seller_details():

    user_id = request.args.get('user_id')

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT id, name, role, mobile, email, status, created_at
        FROM user_registration
        WHERE id = %s
    """, (user_id,))

    seller = cur.fetchone()

    cur.close()

    if seller is None:
        return "Seller not found"

    seller = {
        'id': seller[0],
        'name': seller[1],
        'role': seller[2],
        'mobile': seller[3],
        'email': seller[4],
        'status': seller[5],
        'created_at': seller[6],
        'products': 0
    }

    return render_template(
        'admin/a_seller_details.html',
        seller=seller
    )

@app.route('/delete_seller')
def delete_seller():

    user_id = request.args.get('user_id')

    cur = mysql.connection.cursor()

    cur.execute(
        "DELETE FROM user_registration WHERE id = %s AND role = 'Seller'",
        (user_id,)
    )

    mysql.connection.commit()

    cur.close()

    return redirect(url_for('a_seller_management'))


@app.route('/a_bidder_details')
def a_bidder_details():

    id = request.args.get('id')

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT id, name, role, mobile, email, status, created_at
        FROM user_registration
        WHERE id = %s
    """, (id,))

    row = cur.fetchone()

    cur.close()

    if not row:
        return "Bidder not found"

    bidder = {
        'id': row[0],
        'name': row[1],
        'role': row[2],
        'mobile': row[3],
        'email': row[4],
        'status': row[5],
        'created_at': row[6]
    }

    return render_template(
        'admin/a_bidder_details.html',
        bidder=bidder
    )

#===============bidder management===========
@app.route('/a_bidder_management')
def a_bidder_management():

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT id, name, status
        FROM user_registration
        WHERE role = 'Bidder'
        ORDER BY id DESC
    """)

    bidder_rows = cur.fetchall()
    cur.close()

    bidders = []

    for bidder in bidder_rows:
        bidders.append({
            'id': bidder[0],
            'name': bidder[1],
            'bids':0,
            'status': bidder[2]
        })

    return render_template(
        'admin/a_bidder_management.html',
        bidders=bidders
    )



@app.route('/delete_bidder', methods=['POST'])
def delete_bidder():

    user_id = request.form.get('user_id')

    cur = mysql.connection.cursor()

    cur.execute(
        "DELETE FROM user_registration WHERE id = %s AND role = 'Bidder'",
        (user_id,)
    )

    mysql.connection.commit()

    cur.close()

    return redirect(url_for('a_bidder_management'))




#============================
# bidder Pages
#============================

@app.route("/bidder_dash")
def bidder_dashboard():
    return render_template("bidder/bidder_dash.html")

@app.route("/bidder_browse")
def browse_auction():
    return render_template("bidder/browse_auction.html")

@app.route("/bidder_mybids")
def bidder_mybids():
    return render_template("bidder/bidder_mybids.html")

@app.route("/bidder_watchlist")
def bidder_watchlist():
    return render_template("bidder/bidder_watchlist.html")

@app.route("/bidder_feedback")
def bidder_feedback():
    return render_template("bidder/bidder_feedback.html")

@app.route("/bidder_notifications")
def bidder_notifications():
    return render_template("bidder/bidder_notifications.html")

@app.route("/bidder_profile")
def bidder_profile():
    return render_template("bidder/bidder_prf.html")

@app.route("/bidder_settings")
def bidder_settings():
    return render_template("bidder/bidder_settings.html")

@app.route("/bidder_logout")
def bidder_logout():
    return render_template("login.html")




#=================================
#  Seller_pages
#=================================

@app.route('/seller_dashboard')
def seller_dashboard():
    return render_template('seller/seller_dashboard.html')


@app.route('/seller_my_auctions')
def seller_my_auctions():
    return render_template('seller/seller_my_auctions.html')

@app.route('/seller_add_auctions')
def seller_add_auctions():
    return render_template('seller/seller_add_auctions.html')

@app.route('/seller_bids')
def seller_bids():
    return render_template('seller/seller_bids.html')

@app.route('/seller_reviews')
def seller_reviews():
    return render_template('seller/seller_reviews.html')

@app.route('/seller_earnings')
def seller_earnings():
    return render_template('seller/seller_earnings.html')

@app.route('/seller_profile')
def seller_profile():
    return render_template('seller/seller_profile.html')

@app.route('/seller_notifications')
def seller_notifications():
    return render_template('seller/seller_notification.html')


@app.route('/seller_settings')
def seller_settings():
    return render_template('seller/seller_settings.html')

@app.route('/seller_view_details')
def seller_view_details():

    source = request.args.get('source', 'seller_live_auctions')
    return render_template('seller/seller_view_details.html',source=source )

@app.route('/seller_view_bids')
def seller_view_bids():
    return render_template('seller/seller_view_bids.html')

@app.route('/seller_live_auctions')
def seller_live_auctions():
    return render_template('seller/seller_live_auctions.html')



app.run(debug=True)