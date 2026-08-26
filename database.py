import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "quotemaster.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # permite acceder por nombre de columna
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS Advisor_data (
        Advisor_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        Advisor_name VARCHAR(255) NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Proyecto (
        Project_id  VARCHAR(20) PRIMARY KEY NOT NULL,
        Date        DATE,
        Customer    VARCHAR(255),
        Advisor_id  INTEGER NOT NULL,
        FOREIGN KEY (Advisor_id) REFERENCES Advisor_data(Advisor_id)
            ON DELETE RESTRICT ON UPDATE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Factory_data (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        Brand         VARCHAR(255),
        Model         VARCHAR(255),
        Currency      VARCHAR(10),
        Factory       VARCHAR(255),
        List_discount REAL
    );

    CREATE TABLE IF NOT EXISTS Quote_Order_Master (
        Quote_id    VARCHAR(255) PRIMARY KEY NOT NULL,
        Project_id  VARCHAR(20)  NOT NULL,
        Factory_id  INTEGER      NOT NULL,
        Quantity    INTEGER,
        Order_id    VARCHAR(255),
        FOREIGN KEY (Project_id) REFERENCES Proyecto(Project_id)
            ON DELETE RESTRICT ON UPDATE CASCADE,
        FOREIGN KEY (Factory_id) REFERENCES Factory_data(id)
            ON DELETE RESTRICT ON UPDATE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Battery (
        Battery_id    INTEGER PRIMARY KEY AUTOINCREMENT,
        Quote_id      VARCHAR(255) NOT NULL UNIQUE,
        Battery_type  VARCHAR(255),
        Voltage       INTEGER,
        Amperage      DECIMAL(10,2),
        Price         DECIMAL(10,2),
        Compartment   VARCHAR(255),
        Spare_battery BOOLEAN,
        FOREIGN KEY (Quote_id) REFERENCES Quote_Order_Master(Quote_id)
    );

    CREATE TABLE IF NOT EXISTS Charger (
        Charger_id           INTEGER PRIMARY KEY AUTOINCREMENT,
        Quote_id             VARCHAR(255) NOT NULL UNIQUE,
        Charger_from_factory BOOLEAN,
        Charger_model        VARCHAR(255),
        Charger_volt         DECIMAL(10,2),
        Charger_amperage     DECIMAL(10,2),
        Charger_feed         VARCHAR(255),
        Part_number          VARCHAR(255),
        Calculated_amp       DECIMAL(10,2),
        FOREIGN KEY (Quote_id) REFERENCES Quote_Order_Master(Quote_id)
    );

    CREATE TABLE IF NOT EXISTS Details (
        Details_id  INTEGER PRIMARY KEY AUTOINCREMENT,
        Quote_id    VARCHAR(255) NOT NULL UNIQUE,
        Mast_type   VARCHAR(255),
        Mast_height INTEGER,
        Mast_attach VARCHAR(255),
        Fork_length DECIMAL(10,2),
        Fork_width  DECIMAL(10,2),
        FOREIGN KEY (Quote_id) REFERENCES Quote_Order_Master(Quote_id)
    );

    CREATE TABLE IF NOT EXISTS Special_price_request (
        Spr_id                   VARCHAR(255) PRIMARY KEY NOT NULL,
        Quote_id                 VARCHAR(255) NOT NULL,
        Factory_id               INTEGER NOT NULL,
        Requested_discount       REAL,
        Accepted_discount        REAL,
        Detail_amount            REAL,
        Competitor_price         REAL,
        Competitor_brand         VARCHAR(255),
        Competitor_currency      VARCHAR(10),
        Projected_discount_price REAL,
        Final_price              REAL,
        Calculated_GAP           DECIMAL(10,2),
        FOREIGN KEY (Quote_id)   REFERENCES Quote_Order_Master(Quote_id),
        FOREIGN KEY (Factory_id) REFERENCES Factory_data(id)
    );

    CREATE TABLE IF NOT EXISTS Special_design_request (
        Sdr_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        Quote_id     VARCHAR(255) NOT NULL,
        Request_date DATE,
        Sdr_price    DECIMAL(10,2),
        Sdr_number   VARCHAR(255),
        Description  TEXT,
        FOREIGN KEY (Quote_id) REFERENCES Quote_Order_Master(Quote_id)
    );

    CREATE TABLE IF NOT EXISTS Inventory (
        Inventory_id             INTEGER PRIMARY KEY AUTOINCREMENT,
        Order_id                 VARCHAR(255) NOT NULL,
        Model                    VARCHAR(255),
        Serial_number            VARCHAR(50),
        Assigned_customer        VARCHAR(255),
        Expected_date_of_arrival DATE,
        List_price_meisa         DECIMAL(10,2)
    );

    CREATE TABLE IF NOT EXISTS Inventory_Battery (
        Inv_battery_id INTEGER PRIMARY KEY AUTOINCREMENT,
        Inventory_id   INTEGER NOT NULL,
        Serial_number  VARCHAR(50) NOT NULL,
        Battery_id     INTEGER,
        FOREIGN KEY (Inventory_id) REFERENCES Inventory(Inventory_id)
            ON DELETE CASCADE ON UPDATE CASCADE,
        FOREIGN KEY (Battery_id) REFERENCES Battery(Battery_id)
    );

    CREATE TABLE IF NOT EXISTS Inventory_Charger (
        Inv_charger_id INTEGER PRIMARY KEY AUTOINCREMENT,
        Inventory_id   INTEGER NOT NULL,
        Serial_number  VARCHAR(50) NOT NULL,
        Charger_id     INTEGER,
        FOREIGN KEY (Inventory_id) REFERENCES Inventory(Inventory_id)
            ON DELETE CASCADE ON UPDATE CASCADE,
        FOREIGN KEY (Charger_id) REFERENCES Charger(Charger_id)
    );
    """)

    # Datos de ejemplo para ver el dashboard funcionando
    c.execute("SELECT COUNT(*) FROM Advisor_data")
    if c.fetchone()[0] == 0:
        c.executescript("""
        INSERT INTO Advisor_data (Advisor_name) VALUES ('Juan Chavez'), ('Ana Bernal'), ('Luis Rivas');
        INSERT INTO Factory_data (Brand, Model, Currency, Factory, List_discount)
            VALUES ('Toyota', 'RRE200H', 'USD', 'Toyota Industries', 0.23),
                   ('Crown',  'SPE160',  'USD', 'Crown Equipment',  0.20);
        INSERT INTO Proyecto (Project_id, Date, Customer, Advisor_id)
            VALUES ('PRY-2026-001', '2026-01-15', 'PERUFARMA', 1),
                   ('PRY-2026-002', '2026-03-10', 'ANTAPACCAY', 2),
                   ('PRY-2026-003', '2026-05-20', 'SPSA', 1);
        INSERT INTO Quote_Order_Master (Quote_id, Project_id, Factory_id, Quantity, Order_id)
            VALUES ('QT-001', 'PRY-2026-001', 1, 3, 'ORD-001'),
                   ('QT-002', 'PRY-2026-002', 2, 5, NULL),
                   ('QT-003', 'PRY-2026-003', 1, 2, 'ORD-002');
        INSERT INTO Battery (Quote_id, Battery_type, Voltage, Amperage, Price)
            VALUES ('QT-001', 'Lead Acid', 48, 600, 2500.00),
                   ('QT-002', 'Lithium',   80, 400, 5000.00);
        INSERT INTO Inventory (Order_id, Model, Serial_number, Assigned_customer, Expected_date_of_arrival)
            VALUES ('ORD-001', 'RRE200H', 'SN-TY-0001', 'PERUFARMA', '2026-07-15'),
                   ('ORD-001', 'RRE200H', 'SN-TY-0002', 'PERUFARMA', '2026-07-15'),
                   ('ORD-001', 'RRE200H', 'SN-TY-0003', 'PERUFARMA', '2026-07-15');
        """)

    conn.commit()
    conn.close()
    print("✅ Base de datos inicializada correctamente.")
