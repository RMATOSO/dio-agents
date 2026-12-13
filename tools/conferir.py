"""Agente conferir: valida o projeto antes de cada etapa e antes da entrega.

Uso (na raiz do projeto, no terminal do PyCharm):
    python tools/conferir.py

Saída com código 0 quando não há falhas e 1 quando há.
Só usa a biblioteca padrão do Python.
"""

from __future__ import annotations

import ast
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
MD_LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
CODE_PATH = re.compile(r"`((?:agent|skills|docs|tools)/[^`\s]+|[A-Za-z_-]+\.(?:md|py))`")
OK, WARN, FAIL = "OK", "AVISO", "FALHA"


@dataclass
class Resultado:
    status: str
    item: str
    detalhe: str = ""


def ler(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8")


def tem_conteudo(caminho: Path) -> bool:
    if caminho.is_file():
        return caminho.stat().st_size > 0
    if caminho.is_dir():
        return any(p.is_file() and p.stat().st_size > 0 for p in caminho.rglob("*"))
    return False


def frontmatter(texto: str) -> dict[str, str]:
    bloco = FRONTMATTER.match(texto)
    if not bloco:
        return {}
    campos = {}
    for linha in bloco.group(1).splitlines():
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            campos[chave.strip()] = valor.strip()
    return campos


def checar_skills() -> list[Resultado]:
    resultados = []
    agents = ler(ROOT / "AGENTS.md")
    readme = ler(ROOT / "README.md")
    for pasta in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        skill_md = pasta / "SKILL.md"
        rel = f"skills/{pasta.name}/SKILL.md"
        if not skill_md.is_file():
            resultados.append(Resultado(FAIL, rel, "arquivo ausente"))
            continue
        campos = frontmatter(ler(skill_md))
        if campos.get("name") != pasta.name:
            resultados.append(Resultado(FAIL, rel, f"name deve ser '{pasta.name}'"))
        elif not campos.get("description"):
            resultados.append(Resultado(FAIL, rel, "description vazio"))
        else:
            resultados.append(Resultado(OK, rel, "name e description"))
        if f"`{rel}`" in agents:
            resultados.append(Resultado(OK, f"AGENTS.md -> {pasta.name}"))
        else:
            resultados.append(Resultado(FAIL, f"AGENTS.md -> {pasta.name}", "fora da tabela de skills"))
        if rel not in readme:
            resultados.append(Resultado(WARN, f"README.md -> {pasta.name}", "fora da tabela de skills"))
    return resultados


def checar_referencias() -> list[Resultado]:
    resultados = []
    arquivos = [ROOT / "README.md", ROOT / "AGENTS.md", *(ROOT / "skills").glob("*/README.md")]
    for doc in arquivos:
        texto = ler(doc)
        alvos = {m for m in MD_LINK.findall(texto) if not m.startswith(("http", "mailto:"))}
        alvos |= set(CODE_PATH.findall(texto))
        faltando = []
        for alvo in sorted(alvos):
            base = doc.parent if alvo.startswith(".") else ROOT
            candidato = (base / alvo).resolve()
            if tem_conteudo(candidato) or tem_conteudo((doc.parent / alvo).resolve()):
                continue
            if "/" not in alvo and any(tem_conteudo(c) for c in ROOT.rglob(alvo)):
                continue
            faltando.append(alvo)
        rel = doc.relative_to(ROOT).as_posix()
        if faltando:
            resultados.append(Resultado(FAIL, f"referências em {rel}", ", ".join(faltando)))
        else:
            resultados.append(Resultado(OK, f"referências em {rel}", f"{len(alvos)} caminhos"))
    return resultados


def checar_app() -> list[Resultado]:
    app = ROOT / "app.py"
    if not app.is_file():
        return [Resultado(WARN, "app.py", "não encontrado")]
    arvore = ast.parse(ler(app))
    inseguras = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Call) and getattr(no.func, "attr", "") in {"execute", "executemany"}:
            if len(no.args) == 1 and isinstance(no.args[0], ast.Name):
                inseguras.append(no.lineno)
        if isinstance(no, ast.JoinedStr) and any(
            isinstance(v, ast.Constant) and re.search(r"\b(SELECT|INSERT|UPDATE|DELETE)\b", str(v.value), re.I)
            for v in no.values
        ):
            inseguras.append(no.lineno)
    if inseguras:
        linhas = ", ".join(map(str, sorted(set(inseguras))))
        return [Resultado(WARN, "app.py", f"SQL montado com entrada do usuário (linhas {linhas}): vulnerável")]
    return [Resultado(OK, "app.py", "consultas parametrizadas")]


def checar_evidencias() -> list[Resultado]:
    prints = [p for p in (ROOT / "docs" / "evidencias").glob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg"}]
    if prints:
        return [Resultado(OK, "evidências", f"{len(prints)} print(s) em docs/evidencias")]
    return [Resultado(WARN, "evidências", "nenhum print em docs/evidencias ainda")]


def checar_nome_repo() -> list[Resultado]:
    nome = ROOT.name
    ascii_nome = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    if nome == ascii_nome and nome == nome.lower() and re.fullmatch(r"[a-z0-9._-]+", nome):
        return [Resultado(OK, "nome do repositório", nome)]
    return [Resultado(FAIL, "nome do repositório", f"'{nome}' deve ser minúsculo, sem acento e sem espaço")]


def git(*args: str) -> str | None:
    try:
        saida = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return saida.stdout.strip() if saida.returncode == 0 else None


def checar_git() -> list[Resultado]:
    if git("rev-parse", "--is-inside-work-tree") != "true":
        return [Resultado(WARN, "git", "pasta ainda não é um repositório (git init)")]
    resultados = [Resultado(OK, "git", "repositório inicializado")]
    remoto = git("remote", "get-url", "origin")
    if not remoto:
        resultados.append(Resultado(WARN, "origin", "sem remoto no GitHub ainda"))
    elif "github.com" in remoto and "digitalinnovationone" not in remoto:
        resultados.append(Resultado(OK, "origin", remoto))
    else:
        resultados.append(Resultado(FAIL, "origin", f"{remoto} não é um repositório seu"))
    pendentes = git("status", "--porcelain")
    if pendentes:
        resultados.append(Resultado(WARN, "commits", f"{len(pendentes.splitlines())} arquivo(s) sem commit"))
    return resultados


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    etapas = [checar_skills, checar_referencias, checar_app, checar_evidencias, checar_nome_repo, checar_git]
    resultados = [r for etapa in etapas for r in etapa()]
    for r in resultados:
        print(f"[{r.status:<5}] {r.item}" + (f": {r.detalhe}" if r.detalhe else ""))
    falhas = sum(r.status == FAIL for r in resultados)
    avisos = sum(r.status == WARN for r in resultados)
    print(f"\nResultado: {falhas} falha(s), {avisos} aviso(s).")
    print("Fora do alcance do script: repositório público e link do repositório (não de um arquivo).")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
