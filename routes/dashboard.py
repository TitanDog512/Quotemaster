from flask import Blueprint, render_template
from database import get_connection

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM Proyecto")
    total_proyectos = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM Quote_Order_Master")
    total_quotes = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM Quote_Order_Master WHERE Order_id IS NOT NULL AND Order_id != ''")
    total_ordenes = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM Inventory")
    total_equipos = c.fetchone()[0]

    # Últimos 5 proyectos
    c.execute("""
        SELECT p.Project_id, p.Date, p.Customer, a.Advisor_name,
               COUNT(q.Quote_id) as num_quotes
        FROM Proyecto p
        LEFT JOIN Advisor_data a ON p.Advisor_id = a.Advisor_id
        LEFT JOIN Quote_Order_Master q ON p.Project_id = q.Project_id
        GROUP BY p.Project_id
        ORDER BY p.Date DESC
        LIMIT 5
    """)
    ultimos_proyectos = c.fetchall()

    conn.close()
    return render_template("dashboard.html",
                           total_proyectos=total_proyectos,
                           total_quotes=total_quotes,
                           total_ordenes=total_ordenes,
                           total_equipos=total_equipos,
                           ultimos_proyectos=ultimos_proyectos)
