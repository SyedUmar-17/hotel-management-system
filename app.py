from flask import Flask, render_template, request, redirect
from config import get_db
from datetime import datetime

app = Flask(__name__)

# ---------------- LOGIN ------------------
@app.route("/", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM admins WHERE username=%s AND password=%s", (username, password))
        admin = cur.fetchone()

        if admin:
            return redirect("/dashboard")
        else:
            msg = "Invalid Username/Password"
    return render_template("login.html", msg=msg)

# ------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM rooms")
    rooms = cur.fetchall()
    return render_template("dashboard.html", rooms=rooms)

# ---------------- ADD ROOM ----------------
@app.route("/add-room", methods=["GET", "POST"])
def add_room():
    if request.method == "POST":
        room_no = request.form["room_no"]
        floor = request.form["floor"]
        beds = request.form["beds"]
        price = request.form["price"]

        db = get_db()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO rooms (room_no, floor, beds, price) VALUES (%s, %s, %s, %s)",
            (room_no, floor, beds, price)
        )
        db.commit()

        return redirect("/dashboard")

    return render_template("add_room.html")

# ---------------- UPDATE ROOM ----------------
@app.route("/update/<id>", methods=["GET", "POST"])
def update(id):
    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        room_no = request.form["room_no"]
        floor = request.form["floor"]
        beds = request.form["beds"]
        price = request.form["price"]

        cur.execute(
            "UPDATE rooms SET room_no=%s, floor=%s, beds=%s, price=%s WHERE id=%s",
            (room_no, floor, beds, price, id)
        )
        db.commit()
        return redirect("/dashboard")

    cur.execute("SELECT * FROM rooms WHERE id=%s", (id,))
    room = cur.fetchone()
    return render_template("update_room.html", room=room)

# ---------------- DELETE ROOM ----------------
@app.route("/delete/<id>")
def delete(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM rooms WHERE id=%s", (id,))
    db.commit()
    return redirect("/dashboard")

# ---------------- CHECK-IN ----------------
@app.route("/checkin/<room_no>", methods=["GET", "POST"])
def checkin(room_no):
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]

        db = get_db()
        cur = db.cursor()

        # store customer
        cur.execute("INSERT INTO customers (name, phone, room_no, checkin_time) VALUES (%s, %s, %s, %s)",
                    (name, phone, room_no, datetime.now()))

        # Update room status
        cur.execute("UPDATE rooms SET status='Booked' WHERE room_no=%s", (room_no,))
        db.commit()

        return redirect("/dashboard")

    return render_template("checkin.html", room_no=room_no)

# ---------------- CHECK-OUT ----------------
@app.route("/checkout/<room_no>", methods=["GET", "POST"])
def checkout(room_no):
    if request.method == "POST":
        db = get_db()
        cur = db.cursor()

        # Update customer checkout time
        cur.execute("UPDATE customers SET checkout_time=%s WHERE room_no=%s AND checkout_time IS NULL",
                    (datetime.now(), room_no))

        # Update room status
        cur.execute("UPDATE rooms SET status='Empty' WHERE room_no=%s", (room_no,))
        db.commit()

        return redirect("/dashboard")

    return render_template("checkout.html", room_no=room_no)

# ---------------- HISTORY ----------------
@app.route("/history")
def history():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM customers ORDER BY id DESC")
    data = cur.fetchall()
    return render_template("history.html", data=data)

app.run(host="0.0.0.0", debug=True)