from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection

proyectos_bp = Blueprint("proyectos", __name__)


@proyectos_bp.route("/proyectos")
def listar():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT p.Project_id, p.Date, p.Customer, a.Advisor_name,
               COUNT(q.Quote_id) as num_quotes
        FROM Proyecto p
        LEFT JOIN Advisor_data a ON p.Advisor_id = a.Advisor_id
        LEFT JOIN Quote_Order_Master q ON p.Project_id = q.Project_id
        GROUP BY p.Project_id
        ORDER BY p.Date DESC
    """)
    proyectos = c.fetchall()
    conn.close()
    return render_template("proyectos/listar.html", proyectos=proyectos)


@proyectos_bp.route("/proyectos/nuevo", methods=["GET", "POST"])
def nuevo():
    conn = get_connection()
    c = conn.cursor()

    if request.method == "POST":
        project_id = request.form["project_id"].strip()
        date       = request.form["date"]
        customer   = request.form["customer"].strip()
        advisor_id = request.form["advisor_id"]

        if not project_id or not advisor_id:
            flash("El ID del proyecto y el asesor son obligatorios.", "error")
        else:
            try:
                c.execute("""
                    INSERT INTO Proyecto (Project_id, Date, Customer, Advisor_id)
                    VALUES (?, ?, ?, ?)
                """, (project_id, date, customer, advisor_id))
                conn.commit()
                flash(f"Proyecto {project_id} creado exitosamente.", "success")
                conn.close()
                return redirect(url_for("proyectos.listar"))
            except Exception as e:
                flash(f"Error: {e}", "error")

    c.execute("SELECT Advisor_id, Advisor_name FROM Advisor_data ORDER BY Advisor_name")
    advisors = c.fetchall()
    conn.close()
    return render_template("proyectos/nuevo.html", advisors=advisors)


@proyectos_bp.route("/proyectos/<project_id>")
def detalle(project_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT p.*, a.Advisor_name
        FROM Proyecto p
        LEFT JOIN Advisor_data a ON p.Advisor_id = a.Advisor_id
        WHERE p.Project_id = ?
    """, (project_id,))
    proyecto = c.fetchone()

    c.execute("""
        SELECT q.Quote_id, f.Brand, f.Model, q.Quantity, q.Order_id
        FROM Quote_Order_Master q
        LEFT JOIN Factory_data f ON q.Factory_id = f.id
        WHERE q.Project_id = ?
    """, (project_id,))
    quotes = c.fetchall()
    conn.close()

    if not proyecto:
        flash("Proyecto no encontrado.", "error")
        return redirect(url_for("proyectos.listar"))

    return render_template("proyectos/detalle.html", proyecto=proyecto, quotes=quotes)


@proyectos_bp.route("/proyectos/<project_id>/editar", methods=["GET", "POST"])
def editar(project_id):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM Proyecto WHERE Project_id = ?", (project_id,))
    proyecto = c.fetchone()

    if not proyecto:
        flash("Proyecto no encontrado.", "error")
        conn.close()
        return redirect(url_for("proyectos.listar"))

    if request.method == "POST":
        date       = request.form["date"]
        customer   = request.form["customer"].strip()
        advisor_id = request.form["advisor_id"]

        if not advisor_id:
            flash("El asesor es obligatorio.", "error")
        else:
            try:
                c.execute("""
                    UPDATE Proyecto
                    SET Date = ?, Customer = ?, Advisor_id = ?
                    WHERE Project_id = ?
                """, (date, customer, advisor_id, project_id))
                conn.commit()
                flash(f"Proyecto {project_id} actualizado.", "success")
                conn.close()
                return redirect(url_for("proyectos.detalle", project_id=project_id))
            except Exception as e:
                flash(f"Error: {e}", "error")

    c.execute("SELECT Advisor_id, Advisor_name FROM Advisor_data ORDER BY Advisor_name")
    advisors = c.fetchall()
    conn.close()
    return render_template("proyectos/editar.html", proyecto=proyecto, advisors=advisors)


@proyectos_bp.route("/proyectos/<project_id>/eliminar", methods=["POST"])
def eliminar(project_id):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM Proyecto WHERE Project_id = ?", (project_id,))
        conn.commit()
        flash(f"Proyecto {project_id} eliminado.", "success")
    except Exception as e:
        flash(f"No se puede eliminar: {e}", "error")
    conn.close()
    return redirect(url_for("proyectos.listar"))
