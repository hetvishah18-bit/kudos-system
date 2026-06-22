from flask import Flask, flash, redirect, render_template, request, url_for

from models import (
    create_kudos,
    delete_kudos,
    get_all_kudos,
    get_connection,
    get_visible_kudos,
    hide_kudos,
    initialize_database,
    list_users,
)

app = Flask(__name__)
app.secret_key = "development-secret-key"


@app.before_request
def setup_database():
    initialize_database()


@app.route("/", methods=["GET"])
def dashboard():
    connection = get_connection()
    users = list_users(connection)
    kudos = get_visible_kudos(connection)
    connection.close()
    return render_template("dashboard.html", users=users, kudos=kudos)


@app.route("/kudos", methods=["POST"])
def submit_kudos():
    connection = get_connection()
    success, errors = create_kudos(
        connection,
        request.form.get("sender_id"),
        request.form.get("recipient_id"),
        request.form.get("message"),
    )
    connection.close()

    if success:
        flash("Kudos submitted successfully.", "success")
    else:
        for error in errors:
            flash(error, "error")

    return redirect(url_for("dashboard"))


@app.route("/admin", methods=["GET"])
def admin_dashboard():
    connection = get_connection()
    users = list_users(connection)
    kudos = get_all_kudos(connection)
    connection.close()
    return render_template("admin.html", users=users, kudos=kudos)


@app.route("/admin/kudos/<int:kudos_id>/hide", methods=["POST"])
def admin_hide_kudos(kudos_id):
    connection = get_connection()
    success, errors = hide_kudos(
        connection,
        kudos_id,
        request.form.get("admin_id"),
        request.form.get("reason"),
    )
    connection.close()

    if success:
        flash("Kudos message hidden.", "success")
    else:
        for error in errors:
            flash(error, "error")

    return redirect(url_for("admin_dashboard"))


@app.route("/admin/kudos/<int:kudos_id>/delete", methods=["POST"])
def admin_delete_kudos(kudos_id):
    connection = get_connection()
    success, errors = delete_kudos(
        connection,
        kudos_id,
        request.form.get("admin_id"),
    )
    connection.close()

    if success:
        flash("Kudos message deleted.", "success")
    else:
        for error in errors:
            flash(error, "error")

    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
