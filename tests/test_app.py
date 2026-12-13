"""Testes de regressão do login de laboratório (app.py).

Provam que a autenticação resiste a SQL Injection. Se alguém voltar a montar
a consulta concatenando a entrada do usuário, estes testes falham.

    python -m unittest discover -s tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app  # noqa: E402

ENTRADAS_MALICIOSAS = [
    "admin' --",
    "admin'--",
    "' OR '1'='1' --",
    "' OR 1=1 --",
    "admin' OR 'x'='x",
    "x' UNION SELECT id, username FROM usuarios --",
]


class TestLogin(unittest.TestCase):
    def setUp(self) -> None:
        self._pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self._db_original = app.DB_PATH
        app.DB_PATH = Path(self._pasta.name) / "teste.db"
        app.criar_banco_lab()

    def tearDown(self) -> None:
        app.DB_PATH = self._db_original
        self._pasta.cleanup()

    def test_senha_correta_libera(self) -> None:
        for usuario, senha in app.USUARIOS_LAB.items():
            with self.subTest(usuario=usuario):
                self.assertTrue(app.fazer_login(usuario, senha))

    def test_senha_incorreta_bloqueia(self) -> None:
        self.assertFalse(app.fazer_login("admin", "senha-errada"))

    def test_usuario_inexistente_bloqueia(self) -> None:
        self.assertFalse(app.fazer_login("ninguem", "Admin@Lab2026"))

    def test_entradas_maliciosas_bloqueadas(self) -> None:
        for entrada in ENTRADAS_MALICIOSAS:
            with self.subTest(entrada=entrada):
                self.assertFalse(
                    app.fazer_login(entrada, "qualquer"),
                    f"SQL Injection aceito com a entrada {entrada!r}",
                )


if __name__ == "__main__":
    unittest.main()
