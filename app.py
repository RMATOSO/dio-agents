"""Login de laboratório usado no estudo de SQL Injection com o GuardAI (DIO Agent).

A primeira versão montava a consulta concatenando o que o usuário digitava, o que
permitia entrar sem senha. Esta versão usa consulta parametrizada, e os testes em
tests/test_app.py garantem que a falha não volte.

Uso exclusivo em ambiente local para estudo.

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
        # SEGURO: consulta parametrizada, a entrada do usuário é tratada só como dado.
        query = "SELECT id, username FROM usuarios WHERE username = ? AND password_hash = ?"
        cursor.execute(query, (usuario, senha_hash))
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
