from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
from openpyxl import Workbook
import io

app = Flask(__name__)
app.secret_key = "123456"


def get_db_connection():
    conn = sqlite3.connect('obras.db')
    conn.row_factory = sqlite3.Row
    return conn


# 🔐 LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario")
        senha = request.form.get("senha")

        if usuario == "admin" and senha == "123":
            session["logado"] = True
            return redirect("/")
        else:
            return "Login inválido"

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# 🏠 HOME
@app.route("/", methods=["GET", "POST"])
def home():
    if not session.get("logado"):
        return redirect("/login")

    conn = get_db_connection()

    # ➕ CADASTRO
    if request.method == "POST":
        obra = request.form.get("obra")
        cliente = request.form.get("cliente")

        valor_str = request.form.get("valor") or "0"
        valor_str = valor_str.replace(".", "").replace(",", ".")
        valor = float(valor_str)

        conn.execute(
            "INSERT INTO obras (obra, cliente, valor) VALUES (?, ?, ?)",
            (obra, cliente, valor)
        )
        conn.commit()

    # 📋 LISTAR
    obras = conn.execute("SELECT * FROM obras").fetchall()

    # 📊 TOTAL
    total = conn.execute("SELECT SUM(valor) as total FROM obras").fetchone()["total"]
    total = total if total else 0

    # 📊 DADOS PARA GRÁFICO
    nomes = [obra["obra"] for obra in obras]
    valores = [float(obra["valor"]) for obra in obras]

    conn.close()

    return render_template(
        "index.html",
        obras=obras,
        total=total,
        nomes=nomes,
        valores=valores
    )


# 🗑️ EXCLUIR
@app.route("/excluir/<int:id>")
def excluir(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM obras WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")


# ✏️ EDITAR
@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    conn = get_db_connection()

    if request.method == "POST":
        obra = request.form.get("obra")
        cliente = request.form.get("cliente")

        valor_str = request.form.get("valor") or "0"
        valor_str = valor_str.replace(".", "").replace(",", ".")
        valor = float(valor_str)

        conn.execute(
            "UPDATE obras SET obra = ?, cliente = ?, valor = ? WHERE id = ?",
            (obra, cliente, valor, id)
        )
        conn.commit()
        conn.close()
        return redirect("/")

    obra = conn.execute("SELECT * FROM obras WHERE id = ?", (id,)).fetchone()
    conn.close()

    return render_template("editar.html", obra=obra)
@app.route("/exportar")
def exportar():
    if not session.get("logado"):
        return redirect("/login")

    conn = get_db_connection()
    obras = conn.execute("SELECT * FROM obras").fetchall()
    conn.close()

    from openpyxl import Workbook
    import io

    wb = Workbook()
    ws = wb.active
    ws.title = "Obras"

    ws.append(["Obra", "Cliente", "Valor"])

    for obra in obras:
        ws.append([
            obra["obra"],
            obra["cliente"],
            float(obra["valor"])
        ])

    arquivo = io.BytesIO()
    wb.save(arquivo)
    arquivo.seek(0)

    return send_file(
        arquivo,
        as_attachment=True,
        download_name="obras.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == "__main__":
    app.run(debug=True)