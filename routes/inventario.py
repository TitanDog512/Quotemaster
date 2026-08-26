from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection

inventario_bp = Blueprint("inventario", __name__)


@inventario_bp.route("/inventario")
def listar():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT i.Inventory_id, i.Order_id, i.Model, i.Serial_number,
               i.Assigned_customer, i.Expected_date_of_arrival, i.List_price_meisa,
               COUNT(ib.Inv_battery_id) as num_baterias,
               COUNT(ic.Inv_charger_id) as num_cargadores
        FROM Inventory i
        LEFT JOIN Inventory_Battery ib ON i.Inventory_id = ib.Inventory_id
        LEFT JOIN Inventory_Charger ic ON i.Inventory_id = ic.Inventory_id
        GROUP BY i.Inventory_id
        ORDER BY i.Expected_date_of_arrival DESC
    """)
    equipos = c.fetchall()
    conn.close()
    return render_template("inventario/listar.html", equipos=equipos)


@inventario_bp.route("/inventario/nuevo", methods=["GET", "POST"])
def nuevo():
    conn = get_connection()
    c = conn.cursor()

    if request.method == "POST":
        order_id    = request.form["order_id"].strip()
        model       = request.form["model"].strip()
        serial      = request.form["serial_number"].strip()
        customer    = request.form["assigned_customer"].strip()
        exp_date    = request.form.get("expected_date") or None
        list_price  = request.form.get("list_price") or None

        if not order_id or not serial:
            flash("Order ID y número de serie son obligatorios.", "error")
        else:
            try:
                c.execute("""
                    INSERT INTO Inventory (Order_id, Model, Serial_number, Assigned_customer,
                                          Expected_date_of_arrival, List_price_meisa)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (order_id, model, serial, customer, exp_date, list_price))
                conn.commit()
                flash(f"Equipo {serial} registrado en inventario.", "success")
                conn.close()
                return redirect(url_for("inventario.listar"))
            except Exception as e:
                flash(f"Error: {e}", "error")

    # Obtener órdenes disponibles
    c.execute("""
        SELECT q.Order_id, p.Customer, f.Model
        FROM Quote_Order_Master q
        LEFT JOIN Proyecto p ON q.Project_id = p.Project_id
        LEFT JOIN Factory_data f ON q.Factory_id = f.id
        WHERE q.Order_id IS NOT NULL AND q.Order_id != ''
        ORDER BY q.Order_id
    """)
    ordenes = c.fetchall()
    conn.close()
    return render_template("inventario/nuevo.html", ordenes=ordenes)


@inventario_bp.route("/inventario/<int:inv_id>")
def detalle(inv_id):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM Inventory WHERE Inventory_id = ?", (inv_id,))
    equipo = c.fetchone()

    c.execute("""
        SELECT ib.Inv_battery_id, ib.Serial_number, b.Battery_type, b.Voltage
        FROM Inventory_Battery ib
        LEFT JOIN Battery b ON ib.Battery_id = b.Battery_id
        WHERE ib.Inventory_id = ?
    """, (inv_id,))
    baterias = c.fetchall()

    c.execute("""
        SELECT ic.Inv_charger_id, ic.Serial_number, ch.Charger_model
        FROM Inventory_Charger ic
        LEFT JOIN Charger ch ON ic.Charger_id = ch.Charger_id
        WHERE ic.Inventory_id = ?
    """, (inv_id,))
    cargadores = c.fetchall()

    conn.close()

    if not equipo:
        flash("Equipo no encontrado.", "error")
        return redirect(url_for("inventario.listar"))

    return render_template("inventario/detalle.html",
                           equipo=equipo, baterias=baterias, cargadores=cargadores)


@inventario_bp.route("/inventario/<int:inv_id>/agregar-serie", methods=["POST"])
def agregar_serie(inv_id):
    tipo   = request.form["tipo"]
    serial = request.form["serial"].strip()
    ref_id = request.form.get("ref_id") or None

    conn = get_connection()
    try:
        if tipo == "bateria":
            conn.execute("""
                INSERT INTO Inventory_Battery (Inventory_id, Serial_number, Battery_id)
                VALUES (?, ?, ?)
            """, (inv_id, serial, ref_id))
        elif tipo == "cargador":
            conn.execute("""
                INSERT INTO Inventory_Charger (Inventory_id, Serial_number, Charger_id)
                VALUES (?, ?, ?)
            """, (inv_id, serial, ref_id))
        conn.commit()
        flash(f"Serie {serial} agregada.", "success")
    except Exception as e:
        flash(f"Error: {e}", "error")
    conn.close()
    return redirect(url_for("inventario.detalle", inv_id=inv_id))
