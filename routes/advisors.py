from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection

advisors_bp = Blueprint("advisors", __name__)


@advisors_bp.route("/advisors")
def listar():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT a.Advisor_id, a.Advisor_name, COUNT(p.Project_id) as num_proyectos
        FROM Advisor_data a
        LEFT JOIN Proyecto p ON a.Advisor_id = p.Advisor_id
        GROUP BY a.Advisor_id
        ORDER BY a.Advisor_name
    """)
    advisors = c.fetchall()
    conn.close()
    return render_template("advisors.html", advisors=advisors)


@advisors_bp.route("/advisors/nuevo", methods=["POST"])
def nuevo():
    nombre = request.form["advisor_name"].strip()
    if nombre:
        conn = get_connection()
        try:
            conn.execute("INSERT INTO Advisor_data (Advisor_name) VALUES (?)", (nombre,))
            conn.commit()
            flash(f"Asesor '{nombre}' creado.", "success")
        except Exception as e:
            flash(f"Error: {e}", "error")
        conn.close()
    return redirect(url_for("advisors.listar"))
