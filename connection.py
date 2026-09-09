"""
db/connection.py
"""
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).parent.parent / "quotemaster.db"

@contextmanager
def get_connection():
  conn = sqlite2.connect(DB_PATH)
  conn. execute("PRAGMA foreign_keys = ON;")
  conn.row_factory = sqlite3.Row
  try:
    yield conn
  finally:
    conn.close()

def crear_cotizacion_completa(quote_id, project_id, truckmodel_id, quantity, battery_data):
  with get_connection() as conn:
    try:
      with conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO Quote_Order_Master (...) VALUES (...)", (...))
        cur.execute("INSERT INTO Battery (...) VALUES (...)", (...))
      print(f"Cotización {quote_id} creada con éxito.")
    except sqlite3.IntegretyError as e:
      print(f"Error de integtidad: {e}")
      
