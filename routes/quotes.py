from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection

quotes_bp = Blueprint("quotes", __name__)


@quotes_bp.route("/quotes")
def listar():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT q.Quote_id, q.Project_id, p.Customer, f.Brand, f.Model,
               q.Quantity, q.Order_id,
               CASE WHEN q.Order_id IS NOT NULL AND q.Order_id != '' THEN 'Con orden' ELSE 'Sin orden' END as estado
        FROM Quote_Order_Master q
        LEFT JOIN Proyecto p ON q.Project_id = p.Project_id
        LEFT JOIN Factory_data f ON q.Factory_id = f.id
        ORDER BY q.Quote_id DESC
    """)
    quotes = c.fetchall()
    conn.close()
    return render_template("quotes/listar.html", quotes=quotes)


@quotes_bp.route("/quotes/nuevo", methods=["GET", "POST"])
def nuevo():
    conn = get_connection()
    c = conn.cursor()

    if request.method == "POST":
        quote_id   = request.form["quote_id"].strip()
        project_id = request.form["project_id"]
        factory_id = request.form["factory_id"]
        quantity   = request.form["quantity"]
        order_id   = request.form.get("order_id", "").strip() or None

        # Datos de batería
        bat_type   = request.form.get("battery_type", "")
        bat_volt   = request.form.get("voltage") or None
        bat_amp    = request.form.get("amperage") or None
        bat_price  = request.form.get("battery_price") or None
        bat_comp   = request.form.get("compartment", "")
        bat_spare  = 1 if request.form.get("spare_battery") else 0

        # Datos de cargador
        chg_factory = 1 if request.form.get("charger_from_factory") else 0
        chg_model   = request.form.get("charger_model", "")
        chg_volt    = request.form.get("charger_volt") or None
        chg_amp     = request.form.get("charger_amperage") or None
        chg_feed    = request.form.get("charger_feed", "")
        chg_part    = request.form.get("part_number", "")

        # Detalles de mástil
        mast_type   = request.form.get("mast_type", "")
        mast_height = request.form.get("mast_height") or None
        mast_attach = request.form.get("mast_attach", "")
        fork_len    = request.form.get("fork_length") or None
        fork_wid    = request.form.get("fork_width") or None

        if not quote_id or not project_id or not factory_id:
            flash("Quote ID, proyecto y modelo son obligatorios.", "error")
        else:
            try:
                c.execute("""
                    INSERT INTO Quote_Order_Master (Quote_id, Project_id, Factory_id, Quantity, Order_id)
                    VALUES (?, ?, ?, ?, ?)
                """, (quote_id, project_id, factory_id, quantity, order_id))

                c.execute("""
                    INSERT INTO Battery (Quote_id, Battery_type, Voltage, Amperage, Price, Compartment, Spare_battery)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (quote_id, bat_type, bat_volt, bat_amp, bat_price, bat_comp, bat_spare))

                c.execute("""
                    INSERT INTO Charger (Quote_id, Charger_from_factory, Charger_model, Charger_volt,
                                        Charger_amperage, Charger_feed, Part_number)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (quote_id, chg_factory, chg_model, chg_volt, chg_amp, chg_feed, chg_part))

                c.execute("""
                    INSERT INTO Details (Quote_id, Mast_type, Mast_height, Mast_attach, Fork_length, Fork_width)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (quote_id, mast_type, mast_height, mast_attach, fork_len, fork_wid))

                conn.commit()
                flash(f"Cotización {quote_id} creada exitosamente.", "success")
                conn.close()
                return redirect(url_for("quotes.listar"))
            except Exception as e:
                flash(f"Error al guardar: {e}", "error")

    c.execute("SELECT Project_id, Customer FROM Proyecto ORDER BY Project_id DESC")
    proyectos = c.fetchall()
    c.execute("SELECT id, Brand, Model FROM Factory_data ORDER BY Brand")
    modelos = c.fetchall()
    conn.close()
    return render_template("quotes/nuevo.html", proyectos=proyectos, modelos=modelos)


@quotes_bp.route("/quotes/<quote_id>/editar", methods=["GET", "POST"])
def editar(quote_id):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM Quote_Order_Master WHERE Quote_id = ?", (quote_id,))
    quote = c.fetchone()

    if not quote:
        flash("Cotización no encontrada.", "error")
        conn.close()
        return redirect(url_for("quotes.listar"))

    if request.method == "POST":
        factory_id = request.form["factory_id"]
        quantity   = request.form["quantity"]
        order_id   = request.form.get("order_id", "").strip() or None

        bat_type   = request.form.get("battery_type", "")
        bat_volt   = request.form.get("voltage") or None
        bat_amp    = request.form.get("amperage") or None
        bat_price  = request.form.get("battery_price") or None
        bat_comp   = request.form.get("compartment", "")
        bat_spare  = 1 if request.form.get("spare_battery") else 0

        chg_factory = 1 if request.form.get("charger_from_factory") else 0
        chg_model   = request.form.get("charger_model", "")
        chg_volt    = request.form.get("charger_volt") or None
        chg_amp     = request.form.get("charger_amperage") or None
        chg_feed    = request.form.get("charger_feed", "")
        chg_part    = request.form.get("part_number", "")

        mast_type   = request.form.get("mast_type", "")
        mast_height = request.form.get("mast_height") or None
        mast_attach = request.form.get("mast_attach", "")
        fork_len    = request.form.get("fork_length") or None
        fork_wid    = request.form.get("fork_width") or None

        if not factory_id:
            flash("El modelo es obligatorio.", "error")
        else:
            try:
                c.execute("""
                    UPDATE Quote_Order_Master
                    SET Factory_id = ?, Quantity = ?, Order_id = ?
                    WHERE Quote_id = ?
                """, (factory_id, quantity, order_id, quote_id))

                # UPSERT: si ya existe la fila la actualiza, si no la crea
                c.execute("SELECT 1 FROM Battery WHERE Quote_id = ?", (quote_id,))
                if c.fetchone():
                    c.execute("""
                        UPDATE Battery SET Battery_type=?, Voltage=?, Amperage=?,
                               Price=?, Compartment=?, Spare_battery=?
                        WHERE Quote_id = ?
                    """, (bat_type, bat_volt, bat_amp, bat_price, bat_comp, bat_spare, quote_id))
                else:
                    c.execute("""
                        INSERT INTO Battery (Quote_id, Battery_type, Voltage, Amperage, Price, Compartment, Spare_battery)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (quote_id, bat_type, bat_volt, bat_amp, bat_price, bat_comp, bat_spare))

                c.execute("SELECT 1 FROM Charger WHERE Quote_id = ?", (quote_id,))
                if c.fetchone():
                    c.execute("""
                        UPDATE Charger SET Charger_from_factory=?, Charger_model=?, Charger_volt=?,
                               Charger_amperage=?, Charger_feed=?, Part_number=?
                        WHERE Quote_id = ?
                    """, (chg_factory, chg_model, chg_volt, chg_amp, chg_feed, chg_part, quote_id))
                else:
                    c.execute("""
                        INSERT INTO Charger (Quote_id, Charger_from_factory, Charger_model, Charger_volt,
                                            Charger_amperage, Charger_feed, Part_number)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (quote_id, chg_factory, chg_model, chg_volt, chg_amp, chg_feed, chg_part))

                c.execute("SELECT 1 FROM Details WHERE Quote_id = ?", (quote_id,))
                if c.fetchone():
                    c.execute("""
                        UPDATE Details SET Mast_type=?, Mast_height=?, Mast_attach=?,
                               Fork_length=?, Fork_width=?
                        WHERE Quote_id = ?
                    """, (mast_type, mast_height, mast_attach, fork_len, fork_wid, quote_id))
                else:
                    c.execute("""
                        INSERT INTO Details (Quote_id, Mast_type, Mast_height, Mast_attach, Fork_length, Fork_width)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (quote_id, mast_type, mast_height, mast_attach, fork_len, fork_wid))

                conn.commit()
                flash(f"Cotización {quote_id} actualizada.", "success")
                conn.close()
                return redirect(url_for("quotes.detalle", quote_id=quote_id))
            except Exception as e:
                flash(f"Error al guardar: {e}", "error")
                conn.close()
                conn = get_connection()
                c = conn.cursor()

    c.execute("SELECT Project_id, Customer FROM Proyecto ORDER BY Project_id DESC")
    proyectos = c.fetchall()
    c.execute("SELECT id, Brand, Model FROM Factory_data ORDER BY Brand")
    modelos = c.fetchall()
    c.execute("SELECT * FROM Battery WHERE Quote_id = ?", (quote_id,))
    battery = c.fetchone()
    c.execute("SELECT * FROM Charger WHERE Quote_id = ?", (quote_id,))
    charger = c.fetchone()
    c.execute("SELECT * FROM Details WHERE Quote_id = ?", (quote_id,))
    details = c.fetchone()
    conn.close()

    return render_template("quotes/editar.html", quote=quote, proyectos=proyectos,
                           modelos=modelos, battery=battery, charger=charger, details=details)


@quotes_bp.route("/quotes/<quote_id>")
def detalle(quote_id):
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        SELECT q.*, p.Customer, f.Brand, f.Model, f.List_discount, f.Currency
        FROM Quote_Order_Master q
        LEFT JOIN Proyecto p ON q.Project_id = p.Project_id
        LEFT JOIN Factory_data f ON q.Factory_id = f.id
        WHERE q.Quote_id = ?
    """, (quote_id,))
    quote = c.fetchone()

    c.execute("SELECT * FROM Battery WHERE Quote_id = ?", (quote_id,))
    battery = c.fetchone()

    c.execute("SELECT * FROM Charger WHERE Quote_id = ?", (quote_id,))
    charger = c.fetchone()

    c.execute("SELECT * FROM Details WHERE Quote_id = ?", (quote_id,))
    details = c.fetchone()

    c.execute("SELECT * FROM Special_price_request WHERE Quote_id = ?", (quote_id,))
    sprs = c.fetchall()

    c.execute("SELECT * FROM Special_design_request WHERE Quote_id = ?", (quote_id,))
    sdrs = c.fetchall()

    conn.close()

    if not quote:
        flash("Cotización no encontrada.", "error")
        return redirect(url_for("quotes.listar"))

    return render_template("quotes/detalle.html",
                           quote=quote, battery=battery,
                           charger=charger, details=details,
                           sprs=sprs, sdrs=sdrs)
