from flask import Flask, render_template, request, redirect, flash
import sqlite3
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = "faith_portfolio_secret"

# Replace with your Gmail and App Password
EMAIL_ADDRESS = "faithmumo87@gmail.com"
EMAIL_PASSWORD = "udic fjsc trru uxua"

# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Contact Form
@app.route("/send", methods=["POST"])
def send_message():
    name = request.form["name"]
    email = request.form["email"]
    message = request.form["message"]

    # Save message to database
    try:
        conn = sqlite3.connect("portfolio.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO messages (name,email,message) VALUES (?,?,?)",
            (name, email, message)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print("Database error:", e)
        flash("Failed to save message in database.")
        return redirect("/")

    # Send email
    try:
        full_message = f"""
New Message From Portfolio

Name: {name}
Email: {email}

Message:
{message}
"""
        msg = MIMEText(full_message)
        msg["Subject"] = "Portfolio Contact Message"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = EMAIL_ADDRESS

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        flash("Message sent successfully!")

    except Exception as e:
        print("Email error:", e)
        flash("Message saved but email failed to send.")

    return redirect("/")


# Optional: View Messages (Admin)
@app.route("/messages")
def view_messages():
    try:
        conn = sqlite3.connect("portfolio.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM messages")
        data = cursor.fetchall()
        conn.close()
        return render_template("messages.html", messages=data)
    except Exception as e:
        return f"Database error: {e}"


if __name__ == "__main__":
    # Important: use_reloader=False avoids SystemExit on VS Code
    app.run(debug=True, use_reloader=False)