from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)
app.secret_key = "secretkey123"

# Email Setup
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL = "rishithagoud1706@gmail.com"
PASSWORD = "xdczuumulvgmatqq"

def send_email(to_email, subject, message):
    msg = MIMEMultipart()
    msg["From"] = EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(message, "plain"))
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL, PASSWORD)
        server.sendmail(EMAIL, to_email, msg.as_string())
        server.quit()
    except Exception as e:
        print("Email error:", e)

# Slot Setup
time_slots = [
    "9:00AM - 10:30AM",
    "10:30AM - 12:00PM",
    "12:00PM - 1:30PM",
    "1:30PM - 3:00PM",
    "3:00PM - 4:30PM",
]

venues = [
    "A Block", "B Block", "D Block", "E Block",
    "APJ Hall", "Basketball Court", "Football Court"
]

venue_capacity = {
    "A Block": 3000, "B Block": 1500, "D Block": 2000,
    "E Block": 2500, "APJ Hall": 3500,
    "Basketball Court": 2500, "Football Court": 4000
}

# Bookings dictionary
bookings = {venue: {slot: [] for slot in time_slots} for venue in venues}

def get_total_capacity(venue, slot):
    return sum(b["capacity"] for b in bookings[venue][slot])

@app.route("/")
def index():
    return render_template("index.html", venues=venues, time_slots=time_slots,
                           venue_capacity=venue_capacity, bookings=bookings,
                           get_total_capacity=get_total_capacity)

@app.route("/book", methods=["POST"])
def book():
    venue = request.form["venue"]
    slot = request.form["slot"]
    name = request.form["name"]
    email = request.form["email"]
    event_name = request.form["event_name"]
    capacity = int(request.form["capacity"])
    event_date_str = request.form["event_date"]

    max_capacity = venue_capacity[venue]
    current = get_total_capacity(venue, slot)

    if current + capacity > max_capacity:
        flash("❌ Not enough seats available!")
        return redirect(url_for("index"))

    bookings[venue][slot].append({
        "name": name, "email": email,
        "event": event_name, "capacity": capacity,
        "date": event_date_str
    })

    flash(f"✅ Booking confirmed for {event_name} at {venue} ({slot})")

    today = datetime.now().date()
    event_date = datetime.strptime(event_date_str, "%Y-%m-%d").date()
    if event_date - today == timedelta(days=1):
        reminder_msg = (
            f"Hello {name},\n\nYour event '{event_name}' is scheduled tomorrow ({event_date}).\n"
            f"Venue: {venue}\nTime Slot: {slot}\nAttendees: {capacity}\n\nSee you there!"
        )
        send_email(email, f"⏰ Reminder: {event_name} Tomorrow", reminder_msg)

    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)

