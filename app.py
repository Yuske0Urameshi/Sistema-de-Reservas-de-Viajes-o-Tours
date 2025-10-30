from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

# -------------------- BASE DE DATOS --------------------
def get_db_connection():
    conn = sqlite3.connect('viajes.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    # Crear tablas
    c.execute('''CREATE TABLE IF NOT EXISTS paquetes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    destino TEXT NOT NULL,
                    precio REAL NOT NULL,
                    duracion TEXT NOT NULL
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS clientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    email TEXT,
                    telefono TEXT
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS reservas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_cliente INTEGER,
                    id_paquete INTEGER,
                    fecha_reserva TEXT,
                    FOREIGN KEY(id_cliente) REFERENCES clientes(id),
                    FOREIGN KEY(id_paquete) REFERENCES paquetes(id)
                )''')
    conn.commit()
    conn.close()

init_db()

# -------------------- RUTAS PRINCIPALES --------------------
@app.route('/')
def index():
    return render_template('index.html')

# ---- PAQUETES ----
@app.route('/paquetes', methods=['GET', 'POST'])
def paquetes():
    conn = get_db_connection()
    c = conn.cursor()
    if request.method == 'POST':
        destino = request.form['destino']
        precio = float(request.form['precio'])
        duracion = request.form['duracion']
        c.execute("INSERT INTO paquetes (destino, precio, duracion) VALUES (?, ?, ?)",
                  (destino, precio, duracion))
        conn.commit()
    c.execute("SELECT * FROM paquetes")
    paquetes = c.fetchall()
    conn.close()
    return render_template('paquetes.html', paquetes=paquetes)

# ---- CLIENTES ----
@app.route('/clientes', methods=['GET', 'POST'])
def clientes():
    conn = get_db_connection()
    c = conn.cursor()
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        telefono = request.form['telefono']
        c.execute("INSERT INTO clientes (nombre, email, telefono) VALUES (?, ?, ?)",
                  (nombre, email, telefono))
        conn.commit()
    c.execute("SELECT * FROM clientes")
    clientes = c.fetchall()
    conn.close()
    return render_template('clientes.html', clientes=clientes)

# ---- RESERVAS ----
@app.route('/reservas', methods=['GET', 'POST'])
def reservas():
    conn = get_db_connection()
    c = conn.cursor()

    if request.method == 'POST':
        id_cliente = request.form['id_cliente']
        id_paquete = request.form['id_paquete']
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO reservas (id_cliente, id_paquete, fecha_reserva) VALUES (?, ?, ?)",
                  (id_cliente, id_paquete, fecha))
        conn.commit()

    c.execute("SELECT * FROM clientes")
    clientes = c.fetchall()
    c.execute("SELECT * FROM paquetes")
    paquetes = c.fetchall()

    c.execute('''SELECT r.id, c.nombre AS cliente, p.destino AS paquete, p.precio, r.fecha_reserva
                 FROM reservas r
                 JOIN clientes c ON r.id_cliente = c.id
                 JOIN paquetes p ON r.id_paquete = p.id''')
    reservas = c.fetchall()
    conn.close()

    return render_template('reservas.html', reservas=reservas, clientes=clientes, paquetes=paquetes)

# ---- REPORTE ----
@app.route('/reporte')
def reporte():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''SELECT p.destino, SUM(p.precio) AS total_ventas, COUNT(r.id) AS cantidad_reservas
                 FROM reservas r
                 JOIN paquetes p ON r.id_paquete = p.id
                 GROUP BY p.destino''')
    resultados = c.fetchall()
    conn.close()
    return render_template('reporte.html', resultados=resultados)

if __name__ == '__main__':
    app.run(debug=True)
