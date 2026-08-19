from flask import (
    Flask,
    render_template,
    request,
    send_from_directory,
    redirect,
    url_for,
    session
)

import os
from predict import predict_disease
import mysql.connector


# ==================================================
# CREATE FLASK APP
# ==================================================

app = Flask(__name__)

# Required for login sessions
app.secret_key = "plant_disease_secret_key_2026"


# ==================================================
# MYSQL CONNECTION
# ==================================================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    port=3306,
    database="plant_disease_db"
)

cursor = db.cursor()


# ==================================================
# UPLOAD FOLDER
# ==================================================

UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ==================================================
# HOME PAGE
# ==================================================

@app.route("/")
def home():

    return render_template("index.html")


# ==================================================
# PREDICT ROUTE
# ==================================================

@app.route("/predict", methods=["POST"])
def predict():

    if "file" not in request.files:
        return "No file uploaded"

    file = request.files["file"]

    if file.filename == "":
        return "No file selected"

    # ------------------------------------------------
    # SAVE UPLOADED IMAGE
    # ------------------------------------------------

    filename = file.filename

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    file.save(filepath)


    # ------------------------------------------------
    # AI PREDICTION
    # ------------------------------------------------

    result = predict_disease(filepath)


    # ------------------------------------------------
    # HANDLE PREDICTION RESULT
    # ------------------------------------------------

    if len(result) == 3:

        disease, confidence, recommendation = result

    elif len(result) == 2:

        disease, confidence = result

        recommendation = (
            "Please follow proper plant care and "
            "disease management practices."
        )

    else:

        return "Prediction function returned an invalid number of values."


    # ------------------------------------------------
    # SAVE PREDICTION INTO MYSQL
    # ------------------------------------------------

    sql = """
        INSERT INTO predictions
        (image_name, disease_name, confidence)
        VALUES (%s, %s, %s)
    """

    values = (
        filename,
        disease,
        confidence
    )

    cursor.execute(sql, values)

    db.commit()


    # ------------------------------------------------
    # SHOW PREDICTION RESULT
    # ------------------------------------------------

    return render_template(
        "index.html",
        prediction=disease,
        confidence=confidence,
        recommendation=recommendation,
        image=filename
    )


# ==================================================
# SHOW UPLOADED IMAGE
# ==================================================

@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )


# ==================================================
# HISTORY PAGE
# ==================================================

@app.route("/history")
def history():

    cursor.execute("""
        SELECT *
        FROM predictions
        ORDER BY prediction_date DESC
    """)

    rows = cursor.fetchall()

    return render_template(
        "history.html",
        rows=rows
    )


# ==================================================
# DISEASE INFORMATION PAGE
# ==================================================

@app.route("/diseases")
def diseases():

    return render_template("diseases.html")


# ==================================================
# ADMIN LOGIN
# ==================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")


        # ------------------------------------------------
        # ADMIN CREDENTIALS
        # ------------------------------------------------

        if username == "admin" and password == "admin123":

            session["admin_logged_in"] = True

            session["admin_username"] = username

            return redirect(
                url_for("admin_dashboard")
            )

        else:

            return render_template(
                "login.html",
                error="Invalid username or password"
            )

    return render_template("login.html")


# ==================================================
# ADMIN LOGOUT
# ==================================================

@app.route("/logout")
def logout():

    session.pop(
        "admin_logged_in",
        None
    )

    session.pop(
        "admin_username",
        None
    )

    return redirect(
        url_for("login")
    )


# ==================================================
# ADMIN DASHBOARD
# ==================================================

@app.route("/admin")
def admin_dashboard():


    # ------------------------------------------------
    # CHECK ADMIN LOGIN
    # ------------------------------------------------

    if not session.get("admin_logged_in"):

        return redirect(
            url_for("login")
        )


    # ------------------------------------------------
    # TOTAL PREDICTIONS
    # ------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
    """)

    total_predictions = cursor.fetchone()[0]


    # ------------------------------------------------
    # HEALTHY PREDICTIONS
    # ------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
        WHERE disease_name LIKE '%Healthy%'
    """)

    healthy_predictions = cursor.fetchone()[0]


    # ------------------------------------------------
    # DISEASE PREDICTIONS
    # ------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
        WHERE disease_name NOT LIKE '%Healthy%'
    """)

    disease_predictions = cursor.fetchone()[0]


    # ------------------------------------------------
    # AVERAGE CONFIDENCE
    # ------------------------------------------------

    cursor.execute("""
        SELECT AVG(confidence)
        FROM predictions
    """)

    average_confidence = cursor.fetchone()[0]

    if average_confidence is None:

        average_confidence = 0

    else:

        average_confidence = round(
            float(average_confidence),
            2
        )


    # ------------------------------------------------
    # MOST DETECTED DISEASE
    # ------------------------------------------------

    cursor.execute("""
        SELECT
            disease_name,
            COUNT(*) AS total
        FROM predictions
        GROUP BY disease_name
        ORDER BY total DESC
        LIMIT 1
    """)

    most_detected = cursor.fetchone()


    if most_detected:

        most_detected_disease = most_detected[0]

        most_detected_count = most_detected[1]

    else:

        most_detected_disease = (
            "No predictions yet"
        )

        most_detected_count = 0


    # ------------------------------------------------
    # DISEASE STATISTICS
    # ------------------------------------------------

    cursor.execute("""
        SELECT
            disease_name,
            COUNT(*) AS total
        FROM predictions
        GROUP BY disease_name
        ORDER BY total DESC
    """)

    disease_statistics = cursor.fetchall()


    # ------------------------------------------------
    # RECENT PREDICTIONS
    # ------------------------------------------------

    cursor.execute("""
        SELECT *
        FROM predictions
        ORDER BY prediction_date DESC
        LIMIT 10
    """)

    recent_predictions = cursor.fetchall()


    # ------------------------------------------------
    # SEND DATA TO ADMIN.HTML
    # ------------------------------------------------

    return render_template(

        "admin.html",

        total_predictions=total_predictions,

        healthy_predictions=healthy_predictions,

        disease_predictions=disease_predictions,

        average_confidence=average_confidence,

        most_detected_disease=most_detected_disease,

        most_detected_count=most_detected_count,

        disease_statistics=disease_statistics,

        recent_predictions=recent_predictions

    )


# ==================================================
# RUN APPLICATION
# ==================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )