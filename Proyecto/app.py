# filepath: c:\Proyecto\app.py
import os
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)
DATABASE = os.path.join(os.path.dirname(__file__), "database.db")


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# CREAR TABLAS
def init_db():
    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS materias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS inscripciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        estudiante_id INTEGER,
        materia_id INTEGER,
        FOREIGN KEY(estudiante_id) REFERENCES estudiantes(id),
        FOREIGN KEY(materia_id) REFERENCES materias(id)
    )
    """)

    conn.commit()
    conn.close()


init_db()


# =======================
# ESTUDIANTES
# =======================

@app.route('/')
def index():
    conn = get_db()
    estudiantes = conn.execute("SELECT * FROM estudiantes").fetchall()
    conn.close()
    return render_template("index.html", estudiantes=estudiantes)


@app.route('/agregar_estudiante', methods=['POST'])
def agregar_estudiante():
    nombre = request.form['nombre']
    conn = get_db()
    conn.execute("INSERT INTO estudiantes (nombre) VALUES (?)", (nombre,))
    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/eliminar_estudiante/<int:estudiante_id>', methods=['POST'])
def eliminar_estudiante(estudiante_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM inscripciones WHERE estudiante_id = ?",
        (estudiante_id,)
    )
    conn.execute(
        "DELETE FROM estudiantes WHERE id = ?",
        (estudiante_id,)
    )
    conn.commit()
    conn.close()
    return redirect('/')

# =======================
# MATERIAS
# =======================


@app.route('/materias')
def materias():
    conn = get_db()
    materias = conn.execute("SELECT * FROM materias").fetchall()
    conn.close()
    return render_template("materias.html", materias=materias)


@app.route('/agregar_materia', methods=['POST'])
def agregar_materia():
    nombre = request.form['nombre']
    conn = get_db()
    conn.execute("INSERT INTO materias (nombre) VALUES (?)", (nombre,))
    conn.commit()
    conn.close()
    return redirect('/materias')


@app.route('/eliminar_materia/<int:materia_id>', methods=['POST'])
def eliminar_materia(materia_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM inscripciones WHERE materia_id = ?",
        (materia_id,)
    )
    conn.execute(
        "DELETE FROM materias WHERE id = ?",
        (materia_id,)
    )
    conn.commit()
    conn.close()
    return redirect('/materias')

# =======================
# INSCRIPCIONES (MUCHOS A MUCHOS)
# =======================


@app.route('/inscripciones')
def inscripciones():
    conn = get_db()

    estudiantes = conn.execute("SELECT * FROM estudiantes").fetchall()
    materias = conn.execute("SELECT * FROM materias").fetchall()

    inscripciones = conn.execute("""
    SELECT i.id AS id, e.nombre AS estudiante, m.nombre AS materia
    FROM inscripciones i
    JOIN estudiantes e ON i.estudiante_id = e.id
    JOIN materias m ON i.materia_id = m.id
    ORDER BY i.id
    """).fetchall()

    conn.close()

    return render_template(
        "inscripciones.html",
        estudiantes=estudiantes,
        materias=materias,
        inscripciones=inscripciones
    )


@app.route('/agregar_inscripcion', methods=['POST'])
def agregar_inscripcion():
    estudiante_id = request.form['estudiante_id']
    materia_id = request.form['materia_id']

    conn = get_db()
    conn.execute(
        "INSERT INTO inscripciones (estudiante_id, materia_id) VALUES (?, ?)",
        (estudiante_id, materia_id)
    )
    conn.commit()
    conn.close()

    return redirect('/inscripciones')


@app.route('/eliminar_inscripcion/<int:inscripcion_id>', methods=['POST'])
def eliminar_inscripcion(inscripcion_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM inscripciones WHERE id = ?",
        (inscripcion_id,)
    )
    conn.commit()
    conn.close()
    return redirect('/inscripciones')

# =======================


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
    