from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection

factory_bp = Blueprint("factory", __name__)


@factory_bp.route("/modelos")
def listar():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM Factory_data ORDER BY Brand, Model")
    modelos = c.fetchall()
    conn.close()
    return render_template("modelos.html", modelos=modelos)


@factory_bp.route("/modelos/nuevo", methods=["POST"])
def nuevo():
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO Factory_data (Brand, Model, Currency, Factory, List_discount)
            VALUES (?, ?, ?, ?, ?)
        """, (
            request.form["brand"].strip(),
            request.form["model"].strip(),
            request.form["currency"].strip(),
            request.form["factory"].strip(),
            request.form.get("list_discount") or None
        ))
        conn.commit()
        flash("Modelo registrado.", "success")
    except Exception as e:
        flash(f"Error: {e}", "error")
    conn.close()
    return redirect(url_for("factory.listar"))
