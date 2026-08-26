from flask import Flask
from database import init_db
from routes.dashboard import dashboard_bp
from routes.proyectos import proyectos_bp
from routes.quotes import quotes_bp
from routes.inventario import inventario_bp
from routes.advisors import advisors_bp
from routes.factory import factory_bp

app = Flask(__name__)
app.secret_key = "quotemaster-secret-2026"

# Registrar blueprints (módulos de rutas)
app.register_blueprint(dashboard_bp)
app.register_blueprint(proyectos_bp)
app.register_blueprint(quotes_bp)
app.register_blueprint(inventario_bp)
app.register_blueprint(advisors_bp)
app.register_blueprint(factory_bp)

if __name__ == "__main__":
    init_db()
    print("\n🚀 QuoteMaster corriendo en: http://localhost:5000\n")
    app.run(debug=True, port=5000)
