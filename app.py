"""Login de laboratório com SQL Injection proposital.

Uso exclusivo em ambiente local para estudo com o GuardAI (DIO Agent).
Não reutilize este código em produção.

    python app.py            cria o banco de teste e roda a demonstração
"""

import hashlib
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("banco_de_dados.db")

USUARIOS_LAB = {
    "admin": "Admin@Lab2026",
    "rodrigo": "Estudo@Seguro1",
}


def gerar_hash(senha: str) -> str:
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


def criar_banco_lab() -> None:
    """Recria o banco de laboratório com usuários de teste."""
    with sqlite3.connect(DB_PATH) as conexao:
        conexao.execute("DROP TABLE IF EXISTS usuarios")
        conexao.execute(
            "CREATE TABLE usuarios ("
            " id INTEGER PRIMARY KEY,"
            " username TEXT UNIQUE NOT NULL,"
            " password_hash TEXT NOT NULL)"
        )
        conexao.executemany(
            "INSERT INTO usuarios (username, password_hash) VALUES (?, ?)",
            [(nome, gerar_hash(senha)) for nome, senha in USUARIOS_LAB.items()],
        )


def fazer_login(usuario: str, senha: str) -> bool:
    senha_hash = gerar_hash(senha)
    with sqlite3.connect(DB_PATH) as conexao:
        cursor = conexao.cursor()
        # VULNERÁVEL: a entrada do usuário é concatenada direto no comando SQL.
        query = (
            "SELECT id, username FROM usuarios "
            f"WHERE username = '{usuario}' AND password_hash = '{senha_hash}'"
        )
        cursor.execute(query)
        resultado = cursor.fetchone()
    return resultado is not None


if __name__ == "__main__":
    criar_banco_lab()
    casos = [
        ("admin", "Admin@Lab2026", "senha correta"),
        ("admin", "senha-errada", "senha incorreta"),
        ("admin' --", "qualquer", "entrada maliciosa"),
    ]
    for usuario, senha, descricao in casos:
        status = "LIBERADO" if fazer_login(usuario, senha) else "BLOQUEADO"
        print(f"{descricao:<18} usuario={usuario!r:<14} -> {status}")
