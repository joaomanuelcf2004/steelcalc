"""
SteelCalc — camada web
======================
Funções chamadas pela página (index.html) por meio do Pyodide. Fazem o mesmo
que a interface desktop faz antes e depois de chamar o núcleo de cálculo:
montar os campos, carregar a bitola do catálogo, validar e ler as entradas,
despachar o cálculo e acrescentar o aviso de fy. O cálculo em si está em
steelcalc_core.py, gerado a partir do programa desktop.
"""
import json
import math
import traceback

import steelcalc_core as core


def _fmt(val: float) -> str:
    """Número -> texto sem notação científica nem perda de precisão
    (igual a SteelCalcApp._fmt)."""
    return f"{val:.10g}"


def info() -> str:
    perfis = [{"icone": i, "nome": n, "sub": s, "cor": c}
              for i, n, s, c in core.PERFIS]
    return json.dumps({
        "versao": core.VERSAO,
        "descricao": core.DESCRICAO_PROGRAMA,
        "perfis": perfis,
        "esforcos": core.ESFORCOS,
        "acos": {k: v for k, v in core.ACOS_DB.items()},
        "combinacoes": {k: v for k, v in core.COMBINACOES_DB.items()},
        "catalogo": {k: [r["Perfil"] for r in v] for k, v in core.CATALOGO_NATIVO.items()},
        "resumo_catalogo": core._resumo_catalogo(),
        "fy_max": core.FY_MAX_NORMA,
    }, ensure_ascii=False)


def definicao(perfil: str, esforco: str) -> str:
    """Grupos de campos da verificação: [{chave, rotulo, padrao, opcoes}]"""
    g = core.campos(perfil, esforco)
    out = {}
    for grupo, lista in g.items():
        out[grupo] = []
        for chave, rotulo, padrao in lista:
            if isinstance(padrao, tuple):
                out[grupo].append({"chave": chave, "rotulo": rotulo,
                                   "padrao": padrao[0], "opcoes": list(padrao)})
            else:
                out[grupo].append({"chave": chave, "rotulo": rotulo,
                                   "padrao": padrao, "opcoes": None})
    return json.dumps(out, ensure_ascii=False)


def validar(chave: str, texto: str) -> str:
    r = core.Validador.validar(chave, texto)
    aviso = ""
    if r.valido and chave == "fy" and core.aviso_fy(r.valor):
        aviso = "⚠ > 450 MPa"
    return json.dumps({"valido": r.valido, "mensagem": r.mensagem, "aviso": aviso},
                      ensure_ascii=False)


def carregar_bitola(perfil: str, nome: str, chaves_tela_json: str) -> str:
    """Valores da bitola do catálogo (mesma lógica de SteelCalcApp._load_bitola,
    passos 1 a 3): conversão mm -> cm, campos derivados e Fabricação."""
    chaves_tela = set(json.loads(chaves_tela_json))
    linha = next((r for r in core.CATALOGO_NATIVO.get(perfil, [])
                  if str(r["Perfil"]) == nome), None)
    if linha is None:
        return json.dumps({"erro": f"Bitola não encontrada: {nome}"}, ensure_ascii=False)

    chaves = (chaves_tela | set(core.CATALOGO_ALIAS) | set(linha)) - {"Perfil", "Tipo", "fab"}
    novos = {}
    for k in chaves:
        col = next((c for c in core.CATALOGO_ALIAS.get(k, (k,))
                    if c in linha and linha[c] is not None), None)
        if col is None:
            continue
        try:
            val = float(str(linha[col]).replace(",", "."))
        except (ValueError, TypeError):
            continue
        if k in core.CATALOGO_MM:
            val /= 10.0                    # catálogo em mm -> Motor em cm
        novos[k] = _fmt(val)

    derivados = []
    def num(k): return float(novos[k])
    def fmt_d(x): return _fmt(round(x, 4))
    if "An" not in novos and "Ag" in novos:
        novos["An"] = novos["Ag"]
        derivados.append(["An", "An = Ag (sem furos)"])
    if "h" not in novos and {"d", "tf"} <= novos.keys():
        novos["h"] = fmt_d(num("d") - 2 * num("tf"))
        derivados.append(["h", "h = d − 2tf (sem raios: conservador p/ laminado)"])
    for r, I in (("rx", "Ix"), ("ry", "Iy")):
        if r not in novos and {I, "Ag"} <= novos.keys() and num("Ag") > 0:
            novos[r] = fmt_d(math.sqrt(num(I) / num("Ag")))
            derivados.append([r, f"{r} = √({I}/Ag)"])
    if "Cw" not in novos and perfil in ("Perfil I/H", "Perfil U"):
        novos["Cw"] = "0"
        derivados.append(["Cw", "Cw calculado"])

    escolhas = {}
    if linha.get("fab") is not None:
        escolhas["fab"] = str(linha["fab"])
    return json.dumps({"valores": novos, "escolhas": escolhas, "derivados": derivados},
                      ensure_ascii=False)


def calcular(perfil: str, esforco: str, entradas_json: str,
             escolhas_json: str, calc_b1: bool) -> str:
    """Valida, lê as entradas (como SteelCalcApp._vars), calcula e devolve
    taxa, status e memória de cálculo."""
    entradas = json.loads(entradas_json)
    escolhas = json.loads(escolhas_json)
    rotulos = {k: r for grupo in core.campos(perfil, esforco).values()
               for k, r, _ in grupo}

    ruins = []
    for k, txt in entradas.items():
        r = core.Validador.validar(k, txt)
        if not r.valido:
            ruins.append(f"• {rotulos.get(k, k)}: {r.mensagem}")
    if ruins:
        return json.dumps({"invalidos": ruins}, ensure_ascii=False)

    v = {k: float(str(t).strip().replace(",", ".")) for k, t in entradas.items()}
    v.update(escolhas)
    v["calc_b1"] = bool(calc_b1)

    try:
        taxa, log = core.despachar(perfil, esforco, v)
    except ValueError as ex:
        return json.dumps({"erro_norma": str(ex)}, ensure_ascii=False)
    except Exception as ex:                     # erro inesperado
        return json.dumps({"erro": f"{ex}\n\n{traceback.format_exc()}"}, ensure_ascii=False)

    av = core.aviso_fy(v.get("fy", 0.0))
    if av:
        log = av + "\n" + "─" * 55 + "\n" + log
    return json.dumps({
        "taxa": taxa,
        "status": "OK" if taxa <= 1.0 else "NOK",
        "log": log,
        "aviso_fy": av,
        "parametros": {k: (val if not isinstance(val, float) or math.isfinite(val) else str(val))
                       for k, val in v.items()},
    }, ensure_ascii=False)
