"""Gera steelcalc_core.py a partir do SteelCalc_V3_5_Beta.py (sem reescrever o cálculo)."""
import ast, sys, textwrap
src_path, out_path = sys.argv[1], sys.argv[2]
src = open(src_path, encoding="utf-8").read()
lines = src.split("\n")
tree = ast.parse(src)

def seg(node):
    start = node.lineno
    if getattr(node, "decorator_list", None):
        start = min(d.lineno for d in node.decorator_list)
    return "\n".join(lines[start-1:node.end_lineno])

want_assign = {"E_ACO","G_ACO","GAMMA_A1","GAMMA_A2","VERSAO","DESCRICAO_PROGRAMA","CATALOGO_MM",
               "PERSONALIZADO","CAMPOS_PROJETO","CATALOGO_ALIAS","CATALOGO_NATIVO","FY_MAX_NORMA"}
want_def = {"aviso_fy","_resumo_catalogo"}
want_cls = {"ValidacaoInput","Validador","Motor"}
parts = []
for n in tree.body:
    if isinstance(n,(ast.Assign,ast.AnnAssign)):
        tg = n.targets[0] if isinstance(n,ast.Assign) else n.target
        if isinstance(tg,ast.Name) and tg.id in want_assign: parts.append(seg(n))
    elif isinstance(n,ast.FunctionDef) and n.name in want_def: parts.append(seg(n))
    elif isinstance(n,ast.ClassDef) and n.name in want_cls: parts.append(seg(n))
    elif isinstance(n,ast.ClassDef) and n.name=="SteelCalcApp":
        app = n
        for m in n.body:
            if isinstance(m,ast.Assign) and isinstance(m.targets[0],ast.Name) and m.targets[0].id in ("ESFORCOS","ACOS_DB","COMBINACOES_DB","PERFIS"):
                parts.append(textwrap.dedent(seg(m)))
            if isinstance(m,ast.FunctionDef) and m.name=="_refresh_inputs": refresh=m
            if isinstance(m,ast.FunctionDef) and m.name=="_calcular": calcular=m

# --- campos(): trecho de _refresh_inputs entre a definição das listas e a renderização
body = "\n".join(lines[refresh.lineno-1:refresh.end_lineno])
a = body.index("        c_esf = c_mat = c_geo = c_sec = []")
b = body.index("        # Renderização dos grupos")
campos_src = "def campos(p: str, e: str) -> dict:\n    \"\"\"Campos de entrada de cada perfil e verificação (copiado de SteelCalcApp._refresh_inputs).\"\"\"\n" + \
    textwrap.indent(textwrap.dedent(body[a:b]), "    ") + \
    "\n    return {\"esforcos\": c_esf, \"material\": c_mat, \"geometria\": c_geo, \"secao\": c_sec}\n"
assert "self" not in campos_src, "campos() ainda referencia self"

# --- despachar(): trecho de _calcular entre o primeiro 'if' de perfil e self._exibir
body = "\n".join(lines[calcular.lineno-1:calcular.end_lineno])
a = body.index('            if "I/H" in p or "Perfil U" in p:')
b = body.index("            # Aço acima do limite da norma")
desp_src = "def despachar(p: str, e: str, v: dict):\n    \"\"\"Escolhe a rotina do Motor (copiado de SteelCalcApp._calcular). Retorna (taxa, memória).\"\"\"\n    taxa = 0.0\n    log = \"\"\n" + \
    textwrap.indent(textwrap.dedent(body[a:b]), "    ") + "\n    return taxa, log\n"
assert "self" not in desp_src, "despachar() ainda referencia self"

header = '''"""
SteelCalc — núcleo de cálculo (versão web)
==========================================
GERADO AUTOMATICAMENTE a partir de SteelCalc_V3_5_Beta.py por gerar_core.py.
Não edite à mão: as classes Motor e Validador e os trechos de cálculo são
cópias literais do programa desktop validado no TCC.
"""
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
'''
out = header + "\n\n" + "\n\n\n".join(parts) + "\n\n\n" + campos_src + "\n\n" + desp_src
open(out_path,"w",encoding="utf-8").write(out)
print("ok", len(out.splitlines()), "linhas")
