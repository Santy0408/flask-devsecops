"""Aplicacion Flask del examen CI/CD (DevSecOps).

Rutas:
  /        pagina principal: registra la visita en la base de datos y la muestra
  /health  comprobacion de salud: 200 si la app y la base de datos responden
"""

import os
import json  # error a proposito: import sin usar (Ruff F401)
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template

VERSION = os.environ.get("APP_VERSION", "dev")


def get_db(app):
    conn = sqlite3.connect(app.config["DB_PATH"])
    conn.row_factory = sqlite3.Row
    return conn


def init_db(app):
    os.makedirs(os.path.dirname(app.config["DB_PATH"]) or ".", exist_ok=True)
    with get_db(app) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS visitas ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL)"
        )


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("DB_PATH", "/data/app.db")
    init_db(app)

    @app.route("/")
    def index():
        ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with get_db(app) as conn:
            conn.execute("INSERT INTO visitas (fecha) VALUES (?)", (ahora,))
            total = conn.execute("SELECT COUNT(*) FROM visitas").fetchone()[0]
        return render_template("index.html", total=total, version=VERSION)

    @app.route("/health")
    def health():
        try:
            with get_db(app) as conn:
                conn.execute("SELECT 1")
        except sqlite3.Error:
            return jsonify(status="error", db="down"), 503
        return jsonify(status="ok", db="ok", version=VERSION), 200

    return app
