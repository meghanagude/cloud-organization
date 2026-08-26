from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os

app = Flask(__name__)

DATABASE = "employee.db"


# ---------------- DATABASE ----------------

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            salary REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ---------------- HOME ----------------

@app.route("/")
def index():

    conn = get_db_connection()

    total_employees = conn.execute(
        "SELECT COUNT(*) FROM employees"
    ).fetchone()[0]

    departments = conn.execute(
        "SELECT COUNT(DISTINCT department) FROM employees"
    ).fetchone()[0]

    average_salary = conn.execute(
        "SELECT AVG(salary) FROM employees"
    ).fetchone()[0]

    conn.close()

    if average_salary is None:
        average_salary = 0

    return render_template(
        "index.html",
        total_employees=total_employees,
        departments=departments,
        average_salary=average_salary
    )


# ---------------- VIEW EMPLOYEES ----------------

@app.route("/employees")
def employees():

    search = request.args.get("search", "")

    conn = get_db_connection()

    if search:
        employees = conn.execute("""
            SELECT * FROM employees
            WHERE name LIKE ?
            OR email LIKE ?
            OR department LIKE ?
        """, (
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%"
        )).fetchall()

    else:
        employees = conn.execute(
            "SELECT * FROM employees ORDER BY id DESC"
        ).fetchall()

    conn.close()

    return render_template(
        "employees.html",
        employees=employees,
        search=search
    )


# ---------------- ADD EMPLOYEE ----------------

@app.route("/add", methods=["GET", "POST"])
def add_employee():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        position = request.form["position"]
        salary = request.form["salary"]

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO employees
            (name, email, department, position, salary)
            VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            email,
            department,
            position,
            salary
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("employees"))

    return render_template("add_employee.html")


# ---------------- EDIT EMPLOYEE ----------------

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_employee(id):

    conn = get_db_connection()

    employee = conn.execute(
        "SELECT * FROM employees WHERE id = ?",
        (id,)
    ).fetchone()

    if employee is None:
        conn.close()
        return "Employee not found", 404

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        position = request.form["position"]
        salary = request.form["salary"]

        conn.execute("""
            UPDATE employees
            SET name = ?,
                email = ?,
                department = ?,
                position = ?,
                salary = ?
            WHERE id = ?
        """, (
            name,
            email,
            department,
            position,
            salary,
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("employees"))

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )


# ---------------- DELETE EMPLOYEE ----------------

@app.route("/delete/<int:id>")
def delete_employee(id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM employees WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("employees"))


# ---------------- REST API ----------------

@app.route("/api/employees")
def api_employees():

    conn = get_db_connection()

    employees = conn.execute(
        "SELECT * FROM employees"
    ).fetchall()

    conn.close()

    employee_list = []

    for employee in employees:

        employee_list.append({
            "id": employee["id"],
            "name": employee["name"],
            "email": employee["email"],
            "department": employee["department"],
            "position": employee["position"],
            "salary": employee["salary"]
        })

    return jsonify(employee_list)


# ---------------- START APPLICATION ----------------

init_db()

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=True
    )