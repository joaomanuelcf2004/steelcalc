"""
SteelCalc — núcleo de cálculo (versão web)
==========================================
GERADO AUTOMATICAMENTE a partir de SteelCalc_V3_5_Beta.py por gerar_core.py.
Não edite à mão: as classes Motor e Validador e os trechos de cálculo são
cópias literais do programa desktop validado no TCC.
"""
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


E_ACO   = 20_000    # kN/cm²  (200 GPa = 200.000 MPa = 20.000 kN/cm²)


G_ACO   =  7_700    # kN/cm²  ( 77 GPa =  77.000 MPa =  7.700 kN/cm²)


GAMMA_A1 = 1.10


GAMMA_A2 = 1.35


VERSAO = "3.5 Beta"


DESCRICAO_PROGRAMA = (
    "O SteelCalc verifica barras de aço isoladas segundo a ABNT NBR 8800:2024: "
    "tração, compressão, flexão, força cortante e esforços combinados, para "
    "perfis I/H, U, tubos circulares e cantoneiras simples e duplas. "
    "Informe a seção (do catálogo ou digitada), o material, os comprimentos "
    "destravados e os esforços solicitantes de cálculo — já combinados e com "
    "o efeito global de 2ª ordem, quando houver. O programa calcula as "
    "resistências de cálculo e a taxa de aproveitamento e gera a memória de "
    "cálculo com os itens da norma. Não realiza análise estrutural: a obtenção "
    "dos esforços e a escolha dos parâmetros de projeto cabem ao usuário."
)


CATALOGO_MM = {
    "d", "bf", "tf", "tw", "h", "D", "t", "b", "b1", "b2",
    "b_aba", "x0", "y0", "gap", "x_cg",
}


PERSONALIZADO = "Personalizado"


CAMPOS_PROJETO = {"An", "l_con"}


CATALOGO_ALIAS = {
    "Ix1": ("Ix1", "Ix"),          # cantoneira simples: eixo ∥ aba conectada
    "rz":  ("rz", "rmin", "r_min"),
}


CATALOGO_NATIVO: Dict[str, List[dict]] = {
    # W laminados — Gerdau, "Tabela de bitolas". h = d' da tabela (altura
    # livre da alma menos os raios de concordância: 5.1.2.2.3-a e 5.4.3.1.1).
    "Perfil I/H": [
        {"Perfil": "W 150 x 13,0", "fab": "Laminado", "d": 148, "bf": 100, "tw": 4.3, "tf": 4.9, "h": 118,
         "Ag": 16.6, "Ix": 635, "Wx": 85.8, "rx": 6.18, "Zx": 96.4, "Iy": 82, "Wy": 16.4, "ry": 2.22,
         "Zy": 25.5, "J": 1.72, "Cw": 4181},
        {"Perfil": "W 150 x 22,5 (H)", "fab": "Laminado", "d": 152, "bf": 152, "tw": 5.8, "tf": 6.6, "h": 119,
         "Ag": 29.0, "Ix": 1229, "Wx": 161.7, "rx": 6.51, "Zx": 179.6, "Iy": 387, "Wy": 50.9, "ry": 3.65,
         "Zy": 77.9, "J": 4.75, "Cw": 20417},
        {"Perfil": "W 200 x 15,0", "fab": "Laminado", "d": 200, "bf": 100, "tw": 4.3, "tf": 5.2, "h": 170,
         "Ag": 19.4, "Ix": 1305, "Wx": 130.5, "rx": 8.2, "Zx": 147.9, "Iy": 87, "Wy": 17.4, "ry": 2.12,
         "Zy": 27.3, "J": 2.05, "Cw": 8222},
        {"Perfil": "W 200 x 26,6", "fab": "Laminado", "d": 207, "bf": 133, "tw": 5.8, "tf": 8.4, "h": 170,
         "Ag": 34.2, "Ix": 2611, "Wx": 252.3, "rx": 8.73, "Zx": 282.3, "Iy": 330, "Wy": 49.6, "ry": 3.1,
         "Zy": 76.3, "J": 7.65, "Cw": 32477},
        {"Perfil": "W 200 x 41,7 (H)", "fab": "Laminado", "d": 205, "bf": 166, "tw": 7.2, "tf": 11.8, "h": 157,
         "Ag": 53.5, "Ix": 4114, "Wx": 401.4, "rx": 8.77, "Zx": 448.6, "Iy": 901, "Wy": 108.5, "ry": 4.1,
         "Zy": 165.7, "J": 23.19, "Cw": 83948},
        {"Perfil": "W 250 x 25,3", "fab": "Laminado", "d": 257, "bf": 102, "tw": 6.1, "tf": 8.4, "h": 220,
         "Ag": 32.6, "Ix": 3473, "Wx": 270.2, "rx": 10.31, "Zx": 311.1, "Iy": 149, "Wy": 29.3, "ry": 2.14,
         "Zy": 46.4, "J": 7.06, "Cw": 22955},
        {"Perfil": "W 250 x 32,7", "fab": "Laminado", "d": 258, "bf": 146, "tw": 6.1, "tf": 9.1, "h": 220,
         "Ag": 42.1, "Ix": 4937, "Wx": 382.7, "rx": 10.83, "Zx": 428.5, "Iy": 473, "Wy": 64.8, "ry": 3.35,
         "Zy": 99.7, "J": 10.44, "Cw": 73104},
        {"Perfil": "W 250 x 73,0 (H)", "fab": "Laminado", "d": 253, "bf": 254, "tw": 8.6, "tf": 14.2, "h": 201,
         "Ag": 92.7, "Ix": 11257, "Wx": 889.9, "rx": 11.02, "Zx": 983.3, "Iy": 3880, "Wy": 305.5, "ry": 6.47,
         "Zy": 463.1, "J": 56.94, "Cw": 552900},
        {"Perfil": "W 310 x 32,7", "fab": "Laminado", "d": 313, "bf": 102, "tw": 6.6, "tf": 10.8, "h": 271,
         "Ag": 42.1, "Ix": 6570, "Wx": 419.8, "rx": 12.49, "Zx": 485.3, "Iy": 192, "Wy": 37.6, "ry": 2.13,
         "Zy": 59.8, "J": 12.91, "Cw": 43612},
        {"Perfil": "W 310 x 52,0", "fab": "Laminado", "d": 317, "bf": 167, "tw": 7.6, "tf": 13.2, "h": 271,
         "Ag": 67.0, "Ix": 11909, "Wx": 751.4, "rx": 13.33, "Zx": 842.5, "Iy": 1026, "Wy": 122.9, "ry": 3.91,
         "Zy": 188.8, "J": 31.81, "Cw": 236422},
        {"Perfil": "W 360 x 44,0", "fab": "Laminado", "d": 352, "bf": 171, "tw": 6.9, "tf": 9.8, "h": 308,
         "Ag": 57.7, "Ix": 12258, "Wx": 696.5, "rx": 14.58, "Zx": 784.3, "Iy": 818, "Wy": 95.7, "ry": 3.77,
         "Zy": 148.0, "J": 16.7, "Cw": 239091},
        {"Perfil": "W 360 x 64,0", "fab": "Laminado", "d": 347, "bf": 203, "tw": 7.7, "tf": 13.5, "h": 288,
         "Ag": 81.7, "Ix": 17890, "Wx": 1031.1, "rx": 14.8, "Zx": 1145.5, "Iy": 1885, "Wy": 185.7, "ry": 4.8,
         "Zy": 284.5, "J": 44.57, "Cw": 523362},
        {"Perfil": "W 410 x 53,0", "fab": "Laminado", "d": 403, "bf": 177, "tw": 7.5, "tf": 10.9, "h": 357,
         "Ag": 68.4, "Ix": 18734, "Wx": 929.7, "rx": 16.55, "Zx": 1052.2, "Iy": 1009, "Wy": 114.0, "ry": 3.84,
         "Zy": 176.9, "J": 23.38, "Cw": 387194},
        {"Perfil": "W 460 x 74,0", "fab": "Laminado", "d": 457, "bf": 190, "tw": 9.0, "tf": 14.5, "h": 404,
         "Ag": 94.9, "Ix": 33415, "Wx": 1462.4, "rx": 18.77, "Zx": 1657.4, "Iy": 1661, "Wy": 174.8, "ry": 4.18,
         "Zy": 271.3, "J": 52.97, "Cw": 811417},
        {"Perfil": "W 530 x 85,0", "fab": "Laminado", "d": 535, "bf": 166, "tw": 10.3, "tf": 16.5, "h": 478,
         "Ag": 107.7, "Ix": 48453, "Wx": 1811.3, "rx": 21.21, "Zx": 2099.8, "Iy": 1263, "Wy": 152.2, "ry": 3.42,
         "Zy": 241.6, "J": 72.93, "Cw": 845463},
    ],
    # Perfis C (U laminado) — AISC Steel Construction Manual 2011, unidades
    # métricas. x0 = X_G + e0 (centroide ao centro de cisalhamento).
    # h = d − 2·tf (a tabela não traz h; valor conservador).
    "Perfil U": [
        {"Perfil": "C310x37", "fab": "Laminado", "d": 305, "bf": 77.5, "tw": 9.83, "tf": 12.7, "h": 279.6,
         "Ag": 47.4, "Ix": 5993.7, "Wx": 393, "rx": 11.25, "Zx": 482, "Iy": 185.2, "Wy": 30.6, "ry": 1.98,
         "Zy": 62.6, "J": 22.39, "Cw": 34909.7, "x0": 36},
        {"Perfil": "C250x30", "fab": "Laminado", "d": 254, "bf": 69.6, "tw": 9.63, "tf": 11.1, "h": 231.8,
         "Ag": 37.9, "Ix": 3284.1, "Wx": 259, "rx": 9.31, "Zx": 318, "Iy": 116.5, "Wy": 21.5, "ry": 1.75,
         "Zy": 44.2, "J": 15.32, "Cw": 15279.7, "x0": 31.6},
        {"Perfil": "C200x20,5", "fab": "Laminado", "d": 203, "bf": 59.4, "tw": 7.7, "tf": 9.91, "h": 183.18,
         "Ag": 26.1, "Ix": 1502.6, "Wx": 148, "rx": 7.59, "Zx": 180, "Iy": 63.3, "Wy": 13.9, "ry": 1.56,
         "Zy": 28.3, "J": 7.74, "Cw": 5155.9, "x0": 29.4},
        {"Perfil": "C150x15,6", "fab": "Laminado", "d": 152, "bf": 51.6, "tw": 7.98, "tf": 8.71, "h": 134.58,
         "Ag": 19.9, "Ix": 628.5, "Wx": 82.6, "rx": 5.62, "Zx": 101, "Iy": 35.8, "Wy": 9.19, "ry": 1.34,
         "Zy": 18.7, "J": 5.33, "Cw": 1587.0, "x0": 25},
        {"Perfil": "C100x10,8", "fab": "Laminado", "d": 102, "bf": 43.7, "tw": 8.15, "tf": 7.52, "h": 86.96,
         "Ag": 13.7, "Ix": 190.6, "Wx": 37.5, "rx": 3.73, "Zx": 46.5, "Iy": 17.7, "Wy": 5.52, "ry": 1.14,
         "Zy": 11.4, "J": 3.4, "Cw": 333.0, "x0": 21.5},
    ],
    # Tubos circulares — dimensões nominais ASME B36.10 (Schedule 40);
    # NÃO vêm do catálogo: propriedades calculadas pela geometria do anel.
    "Tubo Circular": [
        {"Perfil": "TC 60,3 x 3,91 (Sch 40)", "D": 60.3, "t": 3.91,
         "Ag": 6.927, "Ix": 27.66, "J": 55.33, "Wx": 9.176, "Zx": 12.453},
        {"Perfil": "TC 88,9 x 5,49 (Sch 40)", "D": 88.9, "t": 5.49,
         "Ag": 14.386, "Ix": 125.65, "J": 251.3, "Wx": 28.268, "Zx": 38.25},
        {"Perfil": "TC 114,3 x 6,02 (Sch 40)", "D": 114.3, "t": 6.02,
         "Ag": 20.478, "Ix": 301.05, "J": 602.1, "Wx": 52.678, "Zx": 70.655},
        {"Perfil": "TC 168,3 x 7,11 (Sch 40)", "D": 168.3, "t": 7.11,
         "Ag": 36.005, "Ix": 1171.62, "J": 2343.25, "Wx": 139.23, "Zx": 184.853},
        {"Perfil": "TC 219,1 x 8,18 (Sch 40)", "D": 219.1, "t": 8.18,
         "Ag": 54.203, "Ix": 3018.69, "J": 6037.39, "Wx": 275.554, "Zx": 364.088},
    ],
    # Cantoneiras de abas iguais, série americana — Tabela C-7 (catálogo).
    # Ix1 = Ix (eixo paralelo à aba), rz = r mín. (eixo n).
    "Cantoneira Simples": [
        {"Perfil": "L 51 x 51 x 6,4", "b1": 50.8, "b2": 50.8, "t": 6.4, "Ag": 6.06, "Ix1": 14.6, "rz": 0.99},
        {"Perfil": "L 64 x 64 x 6,4", "b1": 63.5, "b2": 63.5, "t": 6.4, "Ag": 7.67, "Ix1": 29, "rz": 1.24},
        {"Perfil": "L 76 x 76 x 6,4", "b1": 76.2, "b2": 76.2, "t": 6.4, "Ag": 9.3, "Ix1": 50, "rz": 1.5},
        {"Perfil": "L 102 x 102 x 9,5", "b1": 101.6, "b2": 101.6, "t": 9.5, "Ag": 18.5, "Ix1": 183, "rz": 2.0},
        {"Perfil": "L 127 x 127 x 12,7", "b1": 127.0, "b2": 127.0, "t": 12.7, "Ag": 30.6, "Ix1": 470, "rz": 2.49},
    ],
    # Cantoneiras duplas em T (costa a costa, chapa de 8 mm), montadas a partir
    # das cantoneiras simples acima:  Ix = 2·Ix1 ;  Iy = 2·[Ix1 + A·(x + s/2)²] ;
    # J = 2·(2a − t)·t³/3 ;  Cw = 2·(t³/36)·2·(a − t/2)³ ;  y0 = x − t/2 ;
    # r0² = y0² + (Ix + Iy)/Ag ;  H = 1 − y0²/r0²  (5.3.5.1 / 5.3.5.2).
    "Cantoneira Dupla": [
        {"Perfil": "2L 51 x 51 x 6,4 (s = 8 mm)", "b": 50.8, "t": 6.4, "Ag": 12.12,
         "Ix": 29.2, "Iy": 72.95, "J": 1.6637, "Cw": 3.1414, "ro2": 9.821, "H": 0.8582,
         "rmin_s": 0.99},
        {"Perfil": "2L 64 x 64 x 6,4 (s = 8 mm)", "b": 63.5, "t": 6.4, "Ag": 15.34,
         "Ix": 58, "Iy": 134.28, "J": 2.1076, "Cw": 6.3863, "ro2": 14.815, "H": 0.8461,
         "rmin_s": 1.24},
        {"Perfil": "2L 76 x 76 x 6,4 (s = 8 mm)", "b": 76.2, "t": 6.4, "Ag": 18.6,
         "Ix": 100, "Iy": 219.06, "J": 2.5515, "Cw": 11.3309, "ro2": 20.43, "H": 0.8396,
         "rmin_s": 1.5},
        {"Perfil": "2L 102 x 102 x 9,5 (s = 8 mm)", "b": 101.6, "t": 9.5, "Ag": 37,
         "Ix": 366, "Iy": 768.93, "J": 11.0716, "Cw": 86.5421, "ro2": 36.554, "H": 0.8391,
         "rmin_s": 2.0},
        {"Perfil": "2L 127 x 127 x 12,7 (s = 8 mm)", "b": 127.0, "t": 12.7, "Ag": 61.2,
         "Ix": 940, "Iy": 1933.94, "J": 32.9517, "Cw": 399.7152, "ro2": 55.93, "H": 0.8396,
         "rmin_s": 2.49},
    ],
}


FY_MAX_NORMA = 45.0   # kN/cm²


def aviso_fy(fy: float) -> str:
    """Texto do aviso para aço fora do campo de aplicação da NBR 8800:2024
    ("" quando fy está dentro do limite). O cálculo não é bloqueado."""
    if fy <= FY_MAX_NORMA + 1e-9:
        return ""
    # linhas curtas: o memorial em PDF não quebra linhas longas
    return (f"⚠ ATENÇÃO: fy = {fy:.1f} kN/cm² ({fy * 10:.0f} MPa) > 450 MPa\n"
            f"⚠ Aço fora do campo de aplicação da ABNT NBR 8800:2024\n"
            f"⚠ [4.6.2.2.1]: resultados apenas indicativos.")


def _resumo_catalogo() -> str:
    abrev = {"Perfil I/H": "W", "Perfil U": "U", "Tubo Circular": "tubos",
             "Cantoneira Simples": "L", "Cantoneira Dupla": "2L"}
    return ", ".join(f"{len(v)} {abrev.get(k, k)}" for k, v in CATALOGO_NATIVO.items())


@dataclass
class ValidacaoInput:
    """Resultado de validação de um campo."""
    valido:    bool
    mensagem:  str   = ""
    valor:     float = 0.0


class Validador:
    """Validação de entradas com limites físicos razoáveis."""

    # chave → (min, max, descrição da unidade)
    LIMITES: Dict[str, Tuple] = {
        "fy":  (10.0,  120.0, "kN/cm²"),
        "fu":  (20.0,  160.0, "kN/cm²"),
        "E":   (15000, 21000, "kN/cm²"),
        "ga1": (1.0,   1.5,   ""),
        "ga2": (1.0,   1.5,   ""),
        "Kx":  (0.5,   2.0,   ""),
        "Ky":  (0.5,   2.0,   ""),
        "Kz":  (0.5,   2.0,   ""),
        # Ct: a 2024 não fixa 0,60–0,90 (isso era da 2008); o piso prático
        # é Ac/Ag (5.2.5), que pode ficar abaixo de 0,6.
        "Ct":  (0.1,   1.0,   ""),
        # Cb: a 2024 não tem teto de 3,0 (era da 2008). Pela 5.4.2.3-a),
        # 12,5·Mmax/(2,5·Mmax + ...) vale no máximo 5,0.
        "Cb":  (1.0,   5.0,   ""),
        "Cb_t": (1.0,  5.0,   ""),
        "Cb_c": (1.0,  5.0,   ""),
        "H":   (0.01,  1.0,   ""),
    }

    # Grandezas que não podem ser zero (geometria, comprimentos, material).
    # Ficam de fora os campos em que 0 tem significado: An (0 = usar Ag),
    # a (0 = sem enrijecedores), Cw (0 = calcular), Zy/Wy (0 = não informado),
    # x0 e todas as solicitações.
    POSITIVOS = {
        "d", "bf", "tf", "tw", "h", "Ag", "Ix", "Iy", "rx", "ry", "Zx", "Wx",
        "J", "D", "t", "b", "b1", "b2", "Ix1", "rz", "Lx", "Ly", "Lz", "Lb",
        "Lv", "ro2", "rmin_s", "l_con",
    }

    @classmethod
    def validar(cls, chave: str, texto: str) -> ValidacaoInput:
        txt = texto.strip().replace(",", ".")
        if not txt:
            return ValidacaoInput(False, "Obrigatório")
        try:
            val = float(txt)
        except ValueError:
            return ValidacaoInput(False, "Valor inválido")
        if not math.isfinite(val):
            return ValidacaoInput(False, "Valor inválido")
        if val < 0:
            return ValidacaoInput(False, "Negativo")
        if chave in cls.POSITIVOS and val == 0:
            return ValidacaoInput(False, "Deve ser > 0")
        if chave in cls.LIMITES:
            mn, mx, un = cls.LIMITES[chave]
            if not (mn <= val <= mx):
                return ValidacaoInput(False, f"[{mn}–{mx}] {un}")
        return ValidacaoInput(True, "✓", val)


class Motor:
    """Todos os cálculos NBR 8800. Métodos estáticos / de classe."""

    E = E_ACO
    G = G_ACO

    # ── Cargas críticas de Euler ─────────────────────────────────

    @staticmethod
    def ne_dupla_simetria(Ix, Iy, J, Cw, Lx, Ly, Lz, Ag, E, G) -> Tuple:
        Nex = math.pi**2 * E * Ix / Lx**2
        Ney = math.pi**2 * E * Iy / Ly**2
        Nez = (1 / ((Ix + Iy) / Ag)) * (math.pi**2 * E * Cw / Lz**2 + G * J)
        return min(Nex, Ney, Nez), Nex, Ney, Nez, 0.0

    @staticmethod
    def ne_mono_simetria(Ix, Iy, J, Cw, Lx, Ly, Lz, Ag, E, G,
                         x0, y0, eixo: str) -> Tuple:
        r0sq = (Ix + Iy) / Ag + x0**2 + y0**2
        Nex  = math.pi**2 * E * Ix / Lx**2
        Ney  = math.pi**2 * E * Iy / Ly**2
        Nez  = (1 / r0sq) * (math.pi**2 * E * Cw / Lz**2 + G * J)
        if eixo.lower() == "y":
            H    = 1 - y0**2 / r0sq
            disc = max(0, 1 - 4 * Ney * Nez * H / (Ney + Nez)**2)
            Neyz = ((Ney + Nez) / (2 * H)) * (1 - math.sqrt(disc))
            return min(Nex, Neyz), Nex, Ney, Nez, Neyz
        H    = 1 - x0**2 / r0sq
        disc = max(0, 1 - 4 * Nex * Nez * H / (Nex + Nez)**2)
        Nexz = ((Nex + Nez) / (2 * H)) * (1 - math.sqrt(disc))
        return min(Ney, Nexz), Nex, Ney, Nez, Nexz

    @staticmethod
    def ne_cantoneira_simples(Ix1, rx1, L, tipo="trelica_plana", E=E_ACO,
                              b_con=None, b_liv=None, rmin=None) -> Tuple:
        """Cantoneira simples conectada por uma aba.   [5.3.5.4]

        Ix1 e rx1 são do eixo pelo centro geométrico PARALELO À ABA CONECTADA
        (não do eixo de menor inércia).
          5.3.5.4.2 (treliça plana / barra individual) e
          5.3.5.4.3 (treliça espacial, com a Errata 1:2025: "> 75" na alínea b).
        Se a aba conectada for a MENOR (abas desiguais), Lx1,eq não pode ser
        inferior a  base + k·[(be/bs)² − 1]·rx1  nem a  c·Lx1·rx1/rmin.
        Retorna (Ne, Lx1,eq, texto).
        """
        lam = L / rx1
        if tipo == "trelica_espacial":
            Leq = 60 * rx1 + 0.80 * L if lam <= 75 else 45 * rx1 + L
            k_ad, c_min, item = 6.0, 0.82, "5.3.5.4.3"
        else:
            Leq = 72 * rx1 + 0.75 * L if lam <= 80 else 32 * rx1 + 1.25 * L
            k_ad, c_min, item = 4.0, 0.95, "5.3.5.4.2"
        txt = f"Lx1,eq = {Leq:.1f} cm   [{item}]"
        if b_con and b_liv and rmin and b_con < b_liv:
            be, bs = b_liv, b_con
            L1 = Leq + k_ad * ((be / bs)**2 - 1) * rx1
            L2 = c_min * L * rx1 / rmin
            Leq = max(L1, L2)
            txt = (f"Aba conectada é a menor: Lx1,eq = máx({L1:.1f}; {L2:.1f}) "
                   f"= {Leq:.1f} cm   [{item}]")
        Ne = math.pi**2 * E * Ix1 / Leq**2
        return Ne, Leq, txt

    @staticmethod
    def esbeltez_modificada(lam0, l_con, r_i, Ki=0.50,
                            aperto_normal: bool = False) -> Tuple[float, float]:
        """Esbeltez modificada de barra composta   [5.3.6.3]

        a) parafusos com aperto normal:  λm = √(λ0² + (ℓ/rmin)²)
        b) solda ou parafusos protendidos:  λm = λ0 se ℓ/rmin ≤ 40;
           senão λm = √(λ0² + (Ki·ℓ/rmin)²), Ki = 0,50 para 2L em T.
        (Ne,m = Ne,0·λ0²/λm²).  Vale só para o eixo cuja flambagem MOBILIZA
        os conectores.  Retorna (λm, ℓ/rmin).
        """
        lam_s = l_con / r_i
        if aperto_normal:
            return math.sqrt(lam0**2 + lam_s**2), lam_s
        if lam_s <= 40:
            return lam0, lam_s
        return math.sqrt(lam0**2 + (Ki * lam_s)**2), lam_s

    # ── Fatores de redução ───────────────────────────────────────

    @staticmethod
    def lambda0(Ag, fy, Ne) -> float:
        """λ0 = √(Ag·fy / Ne)  →  ÁREA BRUTA.  [NBR 8800:2024, 5.3.3.2]"""
        if Ne <= 0:
            return 999.0
        return math.sqrt(Ag * fy / Ne)

    @staticmethod
    def chi_de_lambda0(lam0: float) -> float:
        """[NBR 8800:2024, 5.3.3.1]"""
        if lam0 <= 0:
            return 0.0
        return 0.658 ** lam0**2 if lam0 <= 1.5 else 0.877 / lam0**2

    @classmethod
    def chi(cls, Ag, fy, Ne) -> float:
        if Ne <= 0:
            return 0.0
        return cls.chi_de_lambda0(cls.lambda0(Ag, fy, Ne))

    @staticmethod
    def mpl(Zx, Wx, fy) -> float:
        """Momento de plastificação, limitado a 1,5·W·fy.  [5.4.2.2 / D.1]"""
        return min(Zx * fy, 1.50 * Wx * fy)

    @staticmethod
    def bef(b, t, bt_lim, chi_v, fy, E, c1, c2) -> float:
        if chi_v <= 0 or t == 0:
            return b
        lim = bt_lim / math.sqrt(chi_v)
        if b / t <= lim:
            return b
        razao = math.sqrt((c2 * bt_lim / (b / t))**2 * fy / (chi_v * fy))
        return b * (1 - c1 * razao) * razao

    @staticmethod
    def kc(h, tw) -> float:
        """kc = 4/√(h/tw), com 0,35 ≤ kc ≤ 0,76   [Tabela 4, nota a)]"""
        return min(0.76, max(0.35, 4.0 / math.sqrt(h / tw)))

    @staticmethod
    def e_soldado(v: dict) -> bool:
        return str(v.get("fab", "")).lower().startswith("sold")

    @classmethod
    def area_perdida(cls, p, tipo, chi_v, fy, E) -> float:
        if tipo in ("dupla-simetria", "mono-simetria"):
            # Mesas = elementos AL                      [Tabela 4]
            #   grupo 4 (laminado): (b/t)lim = 0,56√(E/fy)
            #   grupo 5 (soldado) : (b/t)lim = 0,64√(E/(fy/kc))
            #   I/H  -> 4 projeções de largura bf/2 (2 por mesa)
            #   U    -> 2 projeções de largura bf   (1 por mesa)
            if tipo == "dupla-simetria":
                n_mesa, b_m = 4, p["bf"] / 2
            else:
                n_mesa, b_m = 2, p["bf"]
            h_l   = p.get("h") or (p["d"] - 2 * p["tf"])
            if p.get("soldado"):
                lim_m = 0.64 * (cls.kc(h_l, p["tw"]) * E / fy)**0.5
            else:
                lim_m = 0.56 * (E / fy)**0.5
            bef_m = cls.bef(b_m, p["tf"], lim_m, chi_v, fy, E, 0.22, 1.49)
            # Alma = elemento AA (grupo 2): (b/t)lim = 1,49√(E/fy)   [Tabelas 4 e 5]
            bef_a = cls.bef(h_l, p["tw"], 1.49*(E/fy)**0.5, chi_v, fy, E, 0.18, 1.31)
            return n_mesa * (b_m - bef_m) * p["tf"] + (h_l - bef_a) * p["tw"]
        if tipo == "cantoneira-dupla":
            bef_a = cls.bef(p["b_aba"], p["t"], 0.45*(E/fy)**0.5, chi_v, fy, E, 0.22, 1.49)
            return 4 * (p["b_aba"] - bef_a) * p["t"]
        if tipo == "cantoneira-simplificado":
            bef1 = cls.bef(p["b1"], p["t"], 0.45*(E/fy)**0.5, chi_v, fy, E, 0.22, 1.49)
            bef2 = cls.bef(p["b2"], p["t"], 0.45*(E/fy)**0.5, chi_v, fy, E, 0.22, 1.49)
            return (p["b1"] - bef1 + p["b2"] - bef2) * p["t"]
        return 0.0

    # ── Verificações Perfil I/H ─────────────────────────────────

    @staticmethod
    def esb_alma_ok(h, tw, E, fy) -> bool:
        return (h / tw) <= 5.70 * (E / fy)**0.5

    @classmethod
    def flt(cls, Lb, ry, E, fy, ga1, J, Iy, d, tf, Wx, Cb, Zx, Cw_in) -> Tuple:
        """Flambagem Lateral com Torção — retorna (Mrd, regime, λ, λp, λr)."""
        lam   = Lb / ry
        lam_p = 1.76 * (E / fy)**0.5
        # β1 = (fy - σr)·W / (E·J) = 0,7·fy·W/(E·J)   [NBR 8800:2024, D.2.8-a)]
        B1    = 0.7 * fy * Wx / (E * J)
        Cw    = Cw_in if Cw_in > 0 else cls.cw_perfil_i(Iy, d, tf)
        # λr = 1,38·Cb·√(Iy·J)/(ry·J·β1) · √(1 + √(1 + 27·Cw·β1²/(Cb²·Iy)))
        #                                       [NBR 8800:2024, D.2.8-a)]
        # Atenção: Cb ENTRA em λr nesta revisão (difere da 8800:2008).
        try:
            raiz_int = math.sqrt(1.0 + 27.0 * Cw * B1**2 / (Iy * Cb**2))
            lam_r    = (1.38 * Cb * math.sqrt(Iy * J) / (ry * J * B1)) \
                       * math.sqrt(1.0 + raiz_int)
        except Exception:
            lam_r = 999.0
        Mpl = cls.mpl(Zx, Wx, fy)
        if lam <= lam_p:
            return Mpl / ga1, "Compacta", lam, lam_p, lam_r
        # D.2.1: trecho inelástico SEM multiplicar por Cb (o Cb já está em λr)
        if lam <= lam_r:
            Mrd = min(Mpl - (Mpl - 0.7*fy*Wx)*(lam-lam_p)/(lam_r-lam_p), Mpl)
            return Mrd / ga1, "Semicompacta", lam, lam_p, lam_r
        Mcr = ((Cb * math.pi**2 * E * Iy) / Lb**2) * (
              (Cw / Iy * (1 + 0.039 * J * Lb**2 / Cw))**0.5)
        return min(Mpl, Mcr) / ga1, "Esbelta", lam, lam_p, lam_r

    @classmethod
    def flm(cls, b, t, E, fy, ga1, Zx, Wx, tipo: str = "I",
            kc: Optional[float] = None) -> Tuple:
        """Flambagem Local da Mesa   [Tabela D.1 e D.2.8-f)]

        tipo "I" → λ = (bf/2)/tf   |   tipo "U" → λ = bf/tf   [D.2.8-h)]
        kc = None → perfil LAMINADO:  λr = 0,83√(E/(fy−σr)),   Mcr = 0,69·E·W/λ²
        kc = valor → perfil SOLDADO:  λr = 0,95√(E/((fy−σr)/kc)), Mcr = 0,90·E·kc·W/λ²
        """
        lam   = b / (2 * t) if tipo == "I" else b / t
        lam_p = 0.38 * (E / fy)**0.5
        if kc is None:
            lam_r = 0.83 * (E / (0.7 * fy))**0.5
        else:
            lam_r = 0.95 * (kc * E / (0.7 * fy))**0.5
        Mpl   = cls.mpl(Zx, Wx, fy)
        if lam <= lam_p:
            return Mpl / ga1, "Compacta", lam, lam_p, lam_r
        if lam <= lam_r:
            Mrd = min(Mpl - (Mpl - 0.7*fy*Wx)*(lam-lam_p)/(lam_r-lam_p), Mpl)
            return Mrd / ga1, "Semicompacta", lam, lam_p, lam_r
        Mcr = (0.69 * E * Wx / lam**2) if kc is None else (0.90 * E * kc * Wx / lam**2)
        return Mcr / ga1, "Esbelta", lam, lam_p, lam_r

    @classmethod
    def fla(cls, h, tw, E, fy, ga1, Zx, Wx, bf, tf) -> Tuple:
        """Flambagem Local da Alma.
        
        Retorna (valor, regime, λ, λp, λr).
        Quando esbelta, valor = Rpg (≤1.0), não MRd.
        """
        lam   = h / tw
        lam_p = 3.76 * (E / fy)**0.5
        lam_r = 5.70 * (E / fy)**0.5
        Mpl   = cls.mpl(Zx, Wx, fy)
        # ATENÇÃO: no FLA, Mr = fy·W (SEM desconto de tensão residual).
        # O desconto (fy - σr)W = 0,7·fy·W vale só para FLT e FLM (D.2.8-e).
        #                                          [NBR 8800:2024, Tabela D.1]
        Mr = fy * Wx
        if lam <= lam_p:
            return Mpl / ga1, "Compacta", lam, lam_p, lam_r
        if lam <= lam_r:
            Mrd = min(Mpl - (Mpl - Mr)*(lam-lam_p)/(lam_r-lam_p), Mpl)
            return Mrd / ga1, "Semicompacta", lam, lam_p, lam_r
        # λ > λr: viga de alma esbelta → Anexo E (tratado em flexao_alma_esbelta)
        return None, "Esbelta (Anexo E)", lam, lam_p, lam_r

    @classmethod
    def flexao_alma_esbelta(cls, v: dict, Cb: float) -> Tuple[float, str]:
        """Viga I/H SOLDADA com dois eixos de simetria e alma esbelta.

        [NBR 8800:2024, Anexo E]  Retorna (MRd [kN·cm], texto do log).
        Para seção bissimétrica: hc = h, Wxc = Wxt = Wx.
        """
        E, fy, ga1 = v["E"], v["fy"], v["ga1"]
        d, bf, tf, tw, h = v["d"], v["bf"], v["tf"], v["tw"], v["h"]
        Wx = v["Wx"]
        Lb = max(v.get("Lb", 1.0), 1.0)
        sr = 0.3 * fy                                     # σr  [D.2.8-e)]
        lam_w = h / tw

        # E.5.3-b): limites de h/tw (a = 0 → sem enrijecedores → a/h > 1,5)
        a = v.get("a", 0.0)
        if a > 0 and a / h <= 1.5:
            lim_w, s_lim = 11.7 * (E / fy)**0.5, "11,7√(E/fy)  (a/h ≤ 1,5)"
        else:
            lim_w, s_lim = 0.42 * E / fy, "0,42·E/fy  (a/h > 1,5 ou sem enrijecedores)"
        lim_w = min(lim_w, 260.0)
        if lam_w > lim_w:
            raise ValueError(f"E.5.3-b): h/tw = {lam_w:.1f} excede o limite "
                             f"{lim_w:.1f} [{s_lim}; máx. 260].")

        # kpg  [E.6.2]:  ar = hc·tw/Afc ≤ 10
        hc  = h
        Afc = bf * tf
        ar  = min(10.0, hc * tw / Afc)
        kpg = min(1.0, 1.0 - ar / (1200 + 300 * ar) * (hc / tw - 5.70 * (E / fy)**0.5))

        # E.6.1 — escoamento da mesa tracionada
        M_esc = Wx * fy

        # E.6.2-a) — FLT.  ryc: mesa comprimida + 1/3 da alma comprimida (h/2)/3
        h3   = h / 6.0
        Iyc  = tf * bf**3 / 12 + h3 * tw**3 / 12
        Ayc  = Afc + h3 * tw
        ryc  = math.sqrt(Iyc / Ayc)
        lam  = Lb / ryc
        lp   = 1.10 * (E / fy)**0.5
        lr   = math.pi * (Cb * E / (fy - sr))**0.5          # Cb dentro de λr
        My   = kpg * fy * Wx
        Mr   = kpg * (fy - sr) * Wx
        if lam <= lp:
            M_flt, r_flt = My, "Compacta"
        elif lam <= lr:
            M_flt, r_flt = My - (My - Mr) * (lam - lp) / (lr - lp), "Semicompacta"
        else:
            M_flt, r_flt = Cb * kpg * math.pi**2 * E * Wx / lam**2, "Esbelta"

        # E.6.3 — FLM
        kc   = cls.kc(h, tw)
        lamf = bf / (2 * tf)
        lpf  = 0.38 * (E / fy)**0.5
        lrf  = 0.95 * (kc * E / (fy - sr))**0.5
        if lamf <= lpf:
            M_flm, r_flm = My, "Compacta"
        elif lamf <= lrf:
            M_flm, r_flm = My - (My - Mr) * (lamf - lpf) / (lrf - lpf), "Semicompacta"
        else:
            M_flm, r_flm = 0.90 * kpg * E * kc * Wx / lamf**2, "Esbelta"

        MRd = min(M_esc, M_flt, M_flm) / ga1
        log = (
            f"  Alma esbelta: h/tw = {lam_w:.1f} > 5,70√(E/fy) → Anexo E (perfil soldado)\n"
            f"  Limite E.5.3-b): h/tw ≤ {lim_w:.1f}   [{s_lim}]\n"
            f"  ar = {ar:.3f}   |   kpg = {kpg:.4f}   |   kc = {kc:.3f}\n"
            f"  Esc. mesa tracionada : Mrd = {M_esc/ga1/100:.2f} kNm   [E.6.1]\n"
            f"  FLT : {r_flt}   → Mrd = {M_flt/ga1/100:.2f} kNm   "
            f"[λ=Lb/ryc={lam:.1f}  λp={lp:.1f}  λr={lr:.1f}  ryc={ryc:.2f} cm]  [E.6.2]\n"
            f"  FLM : {r_flm}   → Mrd = {M_flm/ga1/100:.2f} kNm   "
            f"[λ={lamf:.1f}  λp={lpf:.1f}  λr={lrf:.1f}]  [E.6.3]\n"
        )
        return MRd, log

    @classmethod
    def my_rd_u(cls, v: dict, kc: Optional[float] = None) -> Tuple[float, str]:
        """My,Rd de perfil U (eixo de menor inércia)   [Tabela D.1, D.2.8-c/d]

        O sinal de My decide se comprime as pontas das mesas (FLM) ou a alma
        (FLA); como a ferramenta não recebe o sinal, usa o menor dos dois.
        FLA da alma: λ = h/tw, λp = 1,12√(E/fy), λr = 1,40√(E/fy), Mr = fy·Wef.
        Para λ ≤ λr a alma é totalmente efetiva com χ = 1 (1,40 < 1,49 da
        Tabela 4), logo Wef = W.  Retorna (MyRd [kNm], texto).
        """
        E, fy, ga1 = v["E"], v["fy"], v["ga1"]
        Zy, Wy = v["Zy"], v["Wy"]
        M_flm, reg_flm, *_ = cls.flm(v["bf"], v["tf"], E, fy, ga1, Zy, Wy, "U", kc)
        lam = v["h"] / v["tw"]
        lp  = 1.12 * (E / fy)**0.5
        lr  = 1.40 * (E / fy)**0.5
        Mpl = cls.mpl(Zy, Wy, fy)
        if lam <= lp:
            M_fla, reg_fla = Mpl / ga1, "Compacta"
        elif lam <= lr:
            M_fla = (Mpl - (Mpl - fy * Wy) * (lam - lp) / (lr - lp)) / ga1
            reg_fla = "Semicompacta"
        else:
            raise ValueError(f"U no eixo y: h/tw = {lam:.1f} > 1,40√(E/fy) = {lr:.1f}.\n"
                             "A FLA exige Wef (D.2.8-d), não implementado.")
        MyRd = min(M_flm, M_fla) / 100
        return MyRd, f"   (eixo y: FLM {reg_flm}, FLA alma {reg_fla} — menor dos dois)"

    @staticmethod
    def cw_perfil_i(Iy, d, tf) -> float:
        """Cw de seção I/H bissimétrica: Iy·(d − tf)²/4."""
        return Iy * (d - tf)**2 / 4.0


    # ── Constante de empenamento ────────────────────────────────

    @staticmethod
    def cw_perfil_u(bf, tf, d, tw) -> float:
        """Cw de seção U.   [NBR 8800:2024, D.2.8-a)]"""
        b_ = bf - 0.5 * tw
        h_ = d - tf
        num = 3.0 * b_ * tf + 2.0 * h_ * tw
        den = 6.0 * b_ * tf + h_ * tw
        return (tf * b_**3 * h_**2 / 12.0) * (num / den)

    # ── Cortante: núcleo comum 5.4.3.1.1 ────────────────────────

    @classmethod
    def _vrd_kv(cls, Aw, h, tw, kv, fy, E, ga1, VSd, titulo, s_kv) -> Tuple:
        """Procedimento de 5.4.3.1.1 parametrizado (Aw, h, tw, kv)."""
        VSd   = abs(VSd)
        lam   = h / tw
        lam_p = 1.10 * (kv * E / fy)**0.5
        lam_r = 1.37 * (kv * E / fy)**0.5
        Vpl   = 0.60 * Aw * fy                       # [5.4.3.1.2]
        if lam <= lam_p:
            cv, reg = 1.0, "Plástico"
        elif lam <= lam_r:
            cv, reg = lam_p / lam, "Inelástico"
        else:
            cv, reg = 1.24 * (lam_p / lam)**2, "Elástico (pós-crítico)"
        VRd  = Vpl * cv / ga1
        taxa = VSd / VRd if VRd > 0 else 999.0
        st   = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s    = "─"
        log = (
            f"{titulo}\n{s*52}\n"
            f"  Solicitação V,Sd = {VSd:.2f} kN\n\n"
            f"{s*18} Parâmetros {s*22}\n"
            f"  {s_kv}\n"
            f"  kv = {kv:.2f}   |   Aw = {Aw:.2f} cm²\n"
            f"  h/tw = {lam:.1f}   [λp = {lam_p:.1f}   λr = {lam_r:.1f}]\n"
            f"  Regime: {reg}   →   Cv = {cv:.4f}\n"
            f"  Vpl = {Vpl:.2f} kN   [0,60·Aw·fy — 5.4.3.1.2]\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  VRd         = {VRd:.2f} kN\n"
            f"  Taxa de uso = {taxa:.3f}   →   {st}\n"
        )
        return VRd, taxa, log

    @classmethod
    def cortante_2cantoneiras_T(cls, v: dict) -> Tuple[float, float, str]:
        """[NBR 8800:2024, 5.4.3.4]  kv = 1,2 | h = b | tw = t | Aw = 2·b·t"""
        b, t = v["b"], v["t"]
        fy, E, ga1 = v["fy"], v["E"], v["ga1"]
        if b / t > 260:
            raise ValueError("5.4.3.4: relação b/t não pode superar 260.")
        return cls._vrd_kv(2.0*b*t, b, t, 1.2, fy, E, ga1, v.get("V_sd", 0.0),
                           "CORTANTE — 2 Cantoneiras em T  [5.4.3.4]",
                           f"kv = 1,2 fixo   (b/t = {b/t:.1f} ≤ 260)")

    @classmethod
    def cortante_tubo_circular(cls, v: dict) -> Tuple[float, float, str]:
        """[NBR 8800:2024, 5.4.3.6]  VRd = 0,5·τcr·Ag/γa1"""
        D, t, Ag = v["D"], v["t"], v["Ag"]
        fy, E, ga1 = v["fy"], v["E"], v["ga1"]
        Lv   = max(v.get("Lv", 0.0), 1e-6)
        VSd  = abs(v.get("V_sd", 0.0))
        Dt   = D / t
        tau1 = 1.60 * E / (math.sqrt(Lv / D) * Dt**1.25)
        tau2 = 0.78 * E / Dt**1.5
        tau_cr = min(max(tau1, tau2), 0.60 * fy)      # τcr = maior dos dois, ≤ 0,60·fy
        VRd  = 0.5 * tau_cr * Ag / ga1
        taxa = VSd / VRd if VRd > 0 else 999.0
        st   = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s    = "─"
        gov  = "τcr,1 (flambagem local)" if tau1 >= tau2 else "τcr,2"
        teto = "  ⚠ limitado por 0,60·fy" if max(tau1, tau2) > 0.60*fy else ""
        log = (
            f"CORTANTE — Tubo Circular  [5.4.3.6]\n{s*52}\n"
            f"  Solicitação V,Sd = {VSd:.2f} kN\n\n"
            f"{s*18} Parâmetros {s*22}\n"
            f"  D/t = {Dt:.1f}   |   Lv = {Lv:.1f} cm   |   Ag = {Ag:.2f} cm²\n"
            f"  τcr,1 = {tau1:>8.3f} kN/cm²   [1,60·E / (√(Lv/D)·(D/t)^1,25)]\n"
            f"  τcr,2 = {tau2:>8.3f} kN/cm²   [0,78·E / (D/t)^1,5]\n"
            f"  0,60·fy = {0.60*fy:.3f} kN/cm²\n"
            f"  τcr   = {tau_cr:>8.3f} kN/cm²   ← governa: {gov}{teto}\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  VRd         = {VRd:.2f} kN   [0,5·τcr·Ag/γa1]\n"
            f"  Taxa de uso = {taxa:.3f}   →   {st}\n"
        )
        return VRd, taxa, log

    @classmethod
    def flexao_tubo_circular(cls, v: dict, Mx_alvo: float) -> Tuple[float, float, str]:
        """[NBR 8800:2024, D.2.6]  FLP da parede é o único ELU aplicável."""
        Mx_alvo = abs(Mx_alvo)
        D, t = v["D"], v["t"]
        fy, E, ga1 = v["fy"], v["E"], v["ga1"]
        Wx, Zx = v["Wx"], v["Zx"]
        lam   = D / t
        lam_p = 0.07 * E / fy
        lam_r = 0.31 * E / fy
        if lam > 0.45 * E / fy:
            raise ValueError("D.2.6: D/t não pode superar 0,45·E/fy.")
        Mpl = cls.mpl(Zx, Wx, fy)
        if lam <= lam_p:
            MRd, reg = Mpl / ga1, "Compacta"
        elif lam <= lam_r:
            MRd, reg = ((0.021 * E / lam + fy) * Wx) / ga1, "Semicompacta"
        else:
            MRd, reg = (0.33 * E / lam * Wx) / ga1, "Esbelta"
        taxa = Mx_alvo / (MRd / 100) if MRd > 0 else 999.0
        st   = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s    = "─"
        log = (
            f"FLEXÃO — Tubo Circular  [D.2.6]\n{s*52}\n"
            f"  Solicitação Mx,Sd = {Mx_alvo:.2f} kNm\n\n"
            f"{s*18} Flambagem Local {s*17}\n"
            f"  λ = D/t = {lam:.1f}   [λp = {lam_p:.1f}   λr = {lam_r:.1f}]\n"
            f"  Regime: {reg}\n"
            f"  Mpl = {Mpl/100:.2f} kNm   (≤ 1,5·W·fy)\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  MRd         = {MRd/100:.2f} kNm\n"
            f"  Taxa de uso = {taxa:.3f}   →   {st}\n"
        )
        return MRd / 100, taxa, log

    # ── Funções de cálculo completas ────────────────────────────

    @classmethod
    def calcular_flexao(cls, v: dict, Cb: float, Mx_alvo: float,
                        tipo: str = "I") -> Tuple[float, float, str]:
        """Flexão em torno do eixo de MAIOR momento de inércia.

        Seções I/H bissimétricas e seções U compartilham a MESMA linha da
        Tabela D.1 — muda só Cw (D.2.8-a) e o λ do FLM (D.2.8-h).
        Retorna (MRd [kNm], taxa_uso, log).
        """
        Mx_alvo = abs(Mx_alvo)          # o sinal do momento não reduz a taxa
        E, fy, ga1 = v["E"], v["fy"], v["ga1"]
        Lb = max(v.get("Lb", 1.0), 1.0)
        soldado = cls.e_soldado(v)
        s_fab   = "soldado" if soldado else "laminado"
        kc      = cls.kc(v["h"], v["tw"]) if soldado else None
        nome_sec = "Perfil U" if tipo == "U" else "Perfil I/H"

        s_prem = ""
        if tipo == "U":
            s_prem = ("  Premissa: carregamento pelo centro de cisalhamento ou torção\n"
                      "  impedida (5.4.1.2)\n")

        r_fla = cls.fla(v["h"],  v["tw"], E, fy, ga1, v["Zx"], v["Wx"],
                        v["bf"], v["tf"])
        val_fla, reg_fla, l_fla, lp_fla, lr_fla = r_fla

        if val_fla is None:
            # Alma esbelta (h/tw > 5,70√(E/fy)) → Anexo E, só I/H soldados (E.5.2)
            if tipo == "U":
                raise ValueError(
                    f"h/tw = {l_fla:.1f} > λr = {lr_fla:.1f}: alma esbelta.\n"
                    "O Anexo E da NBR 8800:2024 não abrange perfis U (E.5.2).")
            if not soldado:
                raise ValueError(
                    f"h/tw = {l_fla:.1f} > λr = {lr_fla:.1f}: alma esbelta.\n"
                    "O Anexo E só se aplica a perfis I/H SOLDADOS (E.5.2).\n"
                    "Confira h e tw, ou selecione Fabricação = Soldado.")
            MRd, s_ver = cls.flexao_alma_esbelta(v, Cb)
            s_tab = "[Anexo E]"
        else:
            Cw = v.get("Cw", 0.0)
            if Cw <= 0 and tipo == "U":
                Cw = cls.cw_perfil_u(v["bf"], v["tf"], v["d"], v["tw"])

            r_flt = cls.flt(Lb, v["ry"], E, fy, ga1, v["J"], v["Iy"],
                            v["d"], v["tf"], v["Wx"], Cb, v["Zx"], Cw)
            r_flm = cls.flm(v["bf"], v["tf"], E, fy, ga1, v["Zx"], v["Wx"], tipo, kc)
            Mrd_flt, reg_flt, l_flt, lp_flt, lr_flt = r_flt
            Mrd_flm, reg_flm, l_flm, lp_flm, lr_flm = r_flm
            MRd = min(Mrd_flt, Mrd_flm, val_fla)
            s_kc = f"   (kc = {kc:.3f})" if soldado else ""
            s_ver = (
                f"  FLT : {reg_flt}   → Mrd = {Mrd_flt/100:.2f} kNm   [λ={l_flt:.1f}  λp={lp_flt:.1f}  λr={lr_flt:.1f}]\n"
                f"  FLM : {reg_flm}   → Mrd = {Mrd_flm/100:.2f} kNm   [λ={l_flm:.1f}  λp={lp_flm:.1f}  λr={lr_flm:.1f}]{s_kc}\n"
                f"  FLA : {reg_fla}   → Mrd = {val_fla/100:.2f} kNm   [λ={l_fla:.1f}  λp={lp_fla:.1f}  λr={lr_fla:.1f}]\n"
            )
            s_tab = "[Anexo D, Tabela D.1]"

        taxa   = Mx_alvo / (MRd / 100) if MRd > 0 else 999.0
        status = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s = "─"

        log = (
            f"FLEXÃO — {nome_sec} {s_fab}, eixo x  (Cb = {Cb:.2f})   {s_tab}\n"
            f"{s*52}\n"
            f"  Solicitação Mx,Sd = {Mx_alvo:.2f} kNm\n"
            f"{s_prem}\n"
            f"{s*18} Verificações {s*20}\n"
            f"{s_ver}\n"
            f"{s*18} Resultado {s*22}\n"
            f"  MRd         = {MRd/100:.2f} kNm\n"
            f"  Taxa de uso = {taxa:.3f}   →   {status}\n"
        )
        return MRd / 100, taxa, log

    @classmethod
    def calcular_tracao(cls, v: dict) -> Tuple[float, float, str]:
        """Retorna (NtRd [kN], taxa_uso, log)."""
        Ag  = v["Ag"]
        An  = v["An"] if v.get("An", 0) > 0 else Ag
        fy, fu, ga1, ga2 = v["fy"], v["fu"], v["ga1"], v["ga2"]
        Ct  = v.get("Ct", 1.0)
        NtSd = abs(v.get("Nt_sd", 0.0))

        Rd1  = Ag * fy  / ga1                     # [5.2.2-a)]
        Rd2  = Ct * An * fu / ga2                 # [5.2.2-b), Ae = Ct·An — 5.2.3]
        NtRd = min(Rd1, Rd2)
        gov  = "Escoamento (Rd1)" if Rd1 <= Rd2 else "Ruptura líquida (Rd2)"
        taxa = NtSd / NtRd if NtRd > 0 else 999.0
        st   = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s    = "─"

        # Limitação do índice de esbeltez  [5.2.8 — recomendação]
        s_esb = ""
        L = v.get("L_tr", 0.0)
        if L > 0:
            if v.get("rx", 0) > 0 and v.get("ry", 0) > 0:
                r, nome_r = min(v["rx"], v["ry"]), "r mín. (rx, ry)"
            elif v.get("rz", 0) > 0:
                r, nome_r = v["rz"], "rz"
            elif v.get("Ix", 0) > 0 and v.get("Iy", 0) > 0:
                r = math.sqrt(min(v["Ix"], v["Iy"]) / Ag)
                nome_r = "r mín. = √(Imín/Ag)"
            elif v.get("Ix", 0) > 0:
                r, nome_r = math.sqrt(v["Ix"] / Ag), "r = √(I/Ag)"
            else:
                r = 0.0
            if r > 0:
                lam = L / r
                s_esb = (f"  Esbeltez L/r = {L:.0f}/{r:.2f} = {lam:.1f}   ({nome_r})   :  "
                         + ("OK (≤ 300)" if lam <= 300 else
                            "⚠ ATENÇÃO – L/r > 300 (5.2.8.1)") + "\n")
            # Barra composta: cada perfil entre ligações  [5.2.8.2]
            if v.get("l_con", 0) > 0 and v.get("rmin_s", 0) > 0:
                lam_i = v["l_con"] / v["rmin_s"]
                s_esb += (f"  Perfil isolado ℓ/rmin = {lam_i:.1f}   :  "
                          + ("OK (≤ 300)" if lam_i <= 300 else
                             "⚠ ATENÇÃO – ℓ/rmin > 300 (5.2.8.2)") + "\n")

        log = (
            f"TRAÇÃO AXIAL\n"
            f"{s*52}\n"
            f"  Solicitação Nt,Sd = {NtSd:.2f} kN\n"
            f"{s_esb}\n"
            f"{s*18} Verificações {s*20}\n"
            f"  Rd1  (Escoamento)        = {Rd1:.2f} kN   [Ag·fy / γa1 — 5.2.2]\n"
            f"  Rd2  (Ruptura líquida)   = {Rd2:.2f} kN   [Ct·An·fu / γa2 — 5.2.2]\n"
            f"  Governa: {gov}\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  Nt,Rd       = {NtRd:.2f} kN\n"
            f"  Taxa de uso = {taxa:.3f}   →   {st}\n"
        )
        return NtRd, taxa, log

    @classmethod
    def calcular_compressao(cls, v: dict) -> Tuple[float, float, str]:
        """Retorna (NcRd [kN], taxa_uso, log). Processo iterativo."""
        Ag, fy, E, ga1 = v["Ag"], v["fy"], v["E"], v["ga1"]
        h,  tw, bf, tf = v["h"],  v["tw"], v["bf"], v["tf"]
        Ix, Iy         = v["Ix"], v["Iy"]
        # NBR 8800:2024 — Ne usa o COMPRIMENTO DESTRAVADO (5.3.5.1, 4.10.6.1),
        # sem coeficiente K: a estabilidade global entra pelos esforços de
        # 2ª ordem da análise (4.10.7).
        Lx, Ly         = v["Lx"], v["Ly"]
        Lb, Cw, J      = v.get("Lb", 0.0), v["Cw"], v["J"]
        rx, ry         = v["rx"], v["ry"]
        NcSd           = abs(v.get("Nc_sd", 0.0))
        soldado        = cls.e_soldado(v)
        cw_auto        = Cw <= 0
        if cw_auto:                                  # 0 = calcular
            Cw = cls.cw_perfil_i(Iy, v["d"], tf)

        # Compressão isolada tem campo Lz; nos combinados usa-se o Lb.
        Lz = v.get("Lz", 0.0) or Lb or Ly

        # Ne — força axial de flambagem   [NBR 8800:2024, 5.3.5.1]
        Ne, Nex, Ney, Nez, _ = cls.ne_dupla_simetria(
            Ix, Iy, J, Cw, Lx, Ly, Lz, Ag, E, cls.G)
        gov = ["Nex", "Ney", "Nez"][[Nex, Ney, Nez].index(Ne)]

        # λ0 depende de Ag (5.3.3.2) → χ fica determinado de primeira.
        # Aef (5.3.4) depende de χ, mas χ NÃO depende de Aef: sem iteração.
        lam0  = cls.lambda0(Ag, fy, Ne)
        chi_v = cls.chi_de_lambda0(lam0)

        Aef = max(0.01, Ag - cls.area_perdida(
            {"bf": bf, "tf": tf, "h": h, "tw": tw, "d": v["d"], "soldado": soldado},
            "dupla-simetria", chi_v, fy, E))

        NcRd  = chi_v * Aef * fy / ga1
        taxa  = NcSd / NcRd if NcRd > 0 else 999.0
        st    = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s     = "─"

        # Limitação do índice de esbeltez  [5.3.7 — recomendação]
        lam_max = max(Lx/rx, Ly/ry)
        s_esb   = ("OK" if lam_max <= 200 else
                   f"⚠ ATENÇÃO – L/r = {lam_max:.0f} > 200 (5.3.7)")
        s_mesa  = ("grupo 5 — soldado, kc" if soldado else "grupo 4 — laminado")

        log = (
            f"COMPRESSÃO AXIAL — Perfil I/H {'soldado' if soldado else 'laminado'}\n"
            f"{s*52}\n"
            f"  Solicitação Nc,Sd = {NcSd:.2f} kN\n"
            f"  Esbeltez L/r = {lam_max:.1f}   :  {s_esb}\n\n"
            f"{s*18} Cargas Críticas {s*17}\n"
            f"  Nex = {Nex:>10.2f} kN   (Lx = {Lx:.0f} cm)\n"
            f"  Ney = {Ney:>10.2f} kN   (Ly = {Ly:.0f} cm)\n"
            f"  Nez = {Nez:>10.2f} kN   (Lz = {Lz:.0f} cm — torção)\n"
            f"  Ne  = {Ne:>10.2f} kN   ← governa: {gov}\n"
            f"  Cw  = {Cw:.0f} cm⁶{'   (calculado: Iy·(d−tf)²/4)' if cw_auto else ''}\n\n"
            f"{s*18} Flambagem {s*22}\n"
            f"  λ₀  = {lam0:.4f}          [√(Ag·fy/Ne) — 5.3.3.2]\n"
            f"  χ   = {chi_v:.4f}          [5.3.3.1]\n"
            f"  Aef = {Aef:.4f} cm²   (Ag = {Ag:.2f} cm²)   [5.3.4; mesa {s_mesa}]\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  Nc,Rd       = {NcRd:.2f} kN   [χ·Aef·fy/γa1 — 5.3.2]\n"
            f"  Taxa de uso = {taxa:.3f}   →   {st}\n"
        )
        return NcRd, taxa, log

    @classmethod
    def calcular_cortante(cls, v: dict, tipo: str = "I") -> Tuple[float, float, str]:
        """Cortante em alma de seção I/H ou U, eixo x.  [5.4.3.1]"""
        d, tw, fy, E, ga1 = v["d"], v["tw"], v["fy"], v["E"], v["ga1"]
        a, h, VSd         = v.get("a", 0), v["h"], v.get("V_sd", 0.0)

        # [NBR 8800:2024, 5.4.3.1.1]
        #   kv = 5,34            → alma sem enrijecedores transversais OU a/h > 3
        #   kv = 5,0 + 5/(a/h)²  → todos os outros casos
        # (a condição a/h ≤ [260/(h/tw)]² da 8800:2008 não existe na 2024)
        if a > 0 and a / h <= 3.0:
            kv     = 5.0 + 5.0 / (a / h)**2
            s_kv   = f"Com enrijecedores  (a/h = {a/h:.2f})"
        else:
            kv     = 5.34
            s_kv   = "Sem enrijecedores / a/h > 3  (kv = 5,34)"

        nome = "Perfil U" if tipo == "U" else "Perfil I/H"
        return cls._vrd_kv(d * tw, h, tw, kv, fy, E, ga1, VSd,
                           f"CORTANTE — {nome}, eixo x  [5.4.3.1]", s_kv)

    @classmethod
    def calcular_combinados(cls, v: dict, tipo: str = "I") -> Tuple[float, str]:
        """Esforços combinados (flexo-tração e flexo-compressão).  [5.5.1.2]"""
        NtRd, _, _ = cls.calcular_tracao(v)
        if tipo == "TUBO":
            NcRd = cls.calcular_NcRd_generico(
                {"D": v["D"], "t": v["t"], "Ag": v["Ag"], "Ix": v["Ix"],
                 "Iy": v["Ix"], "J": v["J"], "Cw": 0.0},
                {"fy": v["fy"], "E": v["E"], "G": G_ACO, "ga1": v["ga1"]},
                {"Lx": v["Lx"], "Ly": v["Ly"], "Lz": v.get("Lz", v["Lx"])},
                "tubo-circular")["NcRd"]
        elif tipo == "U":
            NcRd, _, _ = cls.calcular_compressao_u(v)
        else:
            NcRd, _, _ = cls.calcular_compressao(v)

        # Flexo-Tração  (sinal não importa: usa-se o módulo)
        Nt   = abs(v.get("Nt_sd", 0.0))
        Mx_t = abs(v.get("Mx_t",  0.0))
        My_t = abs(v.get("My_t",  0.0))
        Cb_t = v.get("Cb_t",  1.0)
        _flex = (lambda vv, cb, m: cls.flexao_tubo_circular(vv, m)) if tipo == "TUBO" \
                else (lambda vv, cb, m: cls.calcular_flexao(vv, cb, m, tipo))
        MxRd_t, _, _ = _flex(v, Cb_t, Mx_t)

        # MyRd  [5.4.2.2]. Tubo circular: MyRd = MxRd.
        #   I/H: FLM das mesas no eixo y (mesma esbeltez bf/2tf), com Zy e Wy.
        #   U  : Zy·fy/γa1 ≤ 1,5·Wy·fy/γa1.
        Nc   = abs(v.get("Nc_sd", 0.0))
        Mx_c = abs(v.get("Mx_c",  0.0))
        My_c = abs(v.get("My_c",  0.0))
        Cb_c = v.get("Cb_c",  1.0)
        s_my = ""
        kc_y = cls.kc(v["h"], v["tw"]) if (tipo != "TUBO" and cls.e_soldado(v)) else None
        if tipo == "TUBO":
            MyRd = MxRd_t
        elif v.get("Zy", 0) > 0 and v.get("Wy", 0) > 0:
            # Tabela D.1 — seções I, H e U fletidas em relação ao eixo de
            # menor momento de inércia.
            if tipo == "I":
                # I/H: só FLM (λ = bf/2tf)
                MyRd, reg_y, *_ = cls.flm(v["bf"], v["tf"], v["E"], v["fy"],
                                          v["ga1"], v["Zy"], v["Wy"], "I", kc_y)
                MyRd /= 100
                s_my = f"   (FLM eixo y: {reg_y})"
            else:
                MyRd, s_my = cls.my_rd_u(v, kc_y)
        elif My_t > 0 or My_c > 0:
            # Antes o My era ignorado em silêncio (contra a segurança).
            raise ValueError("My ≠ 0, mas Zy e Wy não foram informados.\n"
                             "Preencha Zy e Wy para calcular My,Rd.")
        else:
            MyRd = 1e9   # My = 0: MyRd não entra na verificação

        n_t   = Nt / max(NtRd, 0.1)
        if n_t >= 0.2:
            idx_t = n_t + (8/9) * (Mx_t / max(MxRd_t, 0.1) + My_t / max(MyRd, 0.1))
        else:
            idx_t = n_t / 2 + (Mx_t / max(MxRd_t, 0.1) + My_t / max(MyRd, 0.1))

        # Flexo-Compressão
        MxRd_c, _, _ = _flex(v, Cb_c, Mx_c)

        B1x = B1y = 1.0
        s_b1 = "  B1 desativado (sem amplificação)"
        tem_L = all(k in v for k in ("Lx", "Ly"))
        if v.get("calc_b1", False) and Nc > 0 and tem_L:
            # Anexo C: B1 = Cm/(1 - Nsd/Ne1) ≥ 1, com Ne1 calculada com o
            # comprimento real da barra (K = 1), não com K·L.
            # Cm = 1,0 adotado: é o limite superior de Cm (a favor da
            # segurança em qualquer diagrama de momento).
            Iy_b1 = v["Ix"] if tipo == "TUBO" else v["Iy"]
            Ne1x = math.pi**2 * v["E"] * v["Ix"] / v["Lx"]**2
            Ne1y = math.pi**2 * v["E"] * Iy_b1 / v["Ly"]**2
            B1x = 9.99 if Nc / Ne1x >= 1.0 else max(1.0, 1 / (1 - Nc / Ne1x))
            B1y = 9.99 if Nc / Ne1y >= 1.0 else max(1.0, 1 / (1 - Nc / Ne1y))
            s_b1 = (f"  B1x = {B1x:.3f}   B1y = {B1y:.3f}   "
                    f"(Ne1x = {Ne1x:.0f} kN, Ne1y = {Ne1y:.0f} kN; L real, Cm = 1,0)\n"
                    f"  [Anexo C, C.2.2 — Cm = 1,0 é o valor conservador; em estrutura de\n"
                    f"   média deslocabilidade, Ne deveria usar 0,8·EI (4.10.7.1.2)]")
            if B1x >= 9.99 or B1y >= 9.99:
                s_b1 += "\n  ⚠ ATENÇÃO – Nc,Sd ≥ Ne1: barra instável (B1 sem sentido)"

        Mx_ca = Mx_c * B1x
        My_ca = My_c * B1y
        n_c   = Nc / max(NcRd, 0.1)
        if n_c >= 0.2:
            idx_c = n_c + (8/9) * (Mx_ca / max(MxRd_c, 0.1) + My_ca / max(MyRd, 0.1))
        else:
            idx_c = n_c / 2 + (Mx_ca / max(MxRd_c, 0.1) + My_ca / max(MyRd, 0.1))

        idx   = max(idx_t, idx_c)
        caso  = "FLEXO-COMPRESSÃO" if idx_c >= idx_t else "FLEXO-TRAÇÃO"
        st    = "APROVADO ✓" if idx <= 1.0 else "REPROVADO ✗"
        s     = "─"

        log = (
            f"ESFORÇOS COMBINADOS\n"
            f"{s*52}\n\n"
            f"{s*14} Capacidades {s*24}\n"
            f"  Nt,Rd     = {NtRd:.2f} kN\n"
            f"  Nc,Rd     = {NcRd:.2f} kN\n"
            f"  Mx,Rd (t) = {MxRd_t:.2f} kNm\n"
            f"  Mx,Rd (c) = {MxRd_c:.2f} kNm\n"
            f"  My,Rd     = {('— (My = 0)' if MyRd > 1e8 else f'{MyRd:.2f} kNm')}{s_my}\n\n"
            f"{s*14} Flexo-Tração {s*23}\n"
            f"  n = Nt/NtRd = {n_t:.3f}\n"
            f"  Índice      = {idx_t:.4f}\n\n"
            f"{s*14} Flexo-Compressão {s*19}\n"
            f"  n = Nc/NcRd = {n_c:.3f}\n"
            f"{s_b1}\n"
            f"  Mx amplificado = {Mx_ca:.2f} kNm   |   My amplificado = {My_ca:.2f} kNm\n"
            f"  Índice         = {idx_c:.4f}\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  Governa: {caso}\n"
            f"  Índice Final = {idx:.4f}   →   {st}\n"
        )
        return idx, log


    @classmethod
    def log_compressao_generico(cls, res: dict, NcSd: float, titulo: str) -> Tuple:
        NcSd = abs(NcSd)
        NcRd = res["NcRd"]
        taxa = NcSd / NcRd if NcRd > 0 else 999.0
        st   = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s    = "─"
        lam  = res.get("lam_max", 0.0)
        s_e  = "OK" if lam <= 200 else f"⚠ L/r = {lam:.0f} > 200 (5.3.7)"
        extra = "".join(f"  {l}\n" for l in res.get("extra", []))
        if extra:
            extra = f"{s*18} Cargas Críticas {s*17}\n{extra}\n"
        log = (
            f"COMPRESSÃO — {titulo}\n{s*52}\n"
            f"  Solicitação Nc,Sd = {NcSd:.2f} kN\n"
            f"  Esbeltez máx. L/r = {lam:.1f}   :  {s_e}\n\n"
            f"{extra}"
            f"{s*18} Flambagem {s*22}\n"
            f"  Ne  = {res['Ne']:.2f} kN\n"
            f"  λ₀  = {res.get('lam0', float('nan')):.4f}\n"
            f"  χ   = {res['chi']:.4f}\n"
            f"  Ag  = {res['Ag']:.2f} cm²   |   Aef = {res['Aef']:.2f} cm²\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  Nc,Rd       = {NcRd:.2f} kN   [χ·Aef·fy/γa1 — 5.3.2]\n"
            f"  Taxa de uso = {taxa:.3f}   →   {st}\n"
        )
        return taxa, log

    @classmethod
    def calcular_compressao_u(cls, v: dict) -> Tuple[float, float, str]:
        """Compressão de seção U (monossimétrica).  [5.3.5.2]"""
        Ag, fy, E, ga1 = v["Ag"], v["fy"], v["E"], v["ga1"]
        soldado = cls.e_soldado(v)
        Cw = v.get("Cw", 0.0) or cls.cw_perfil_u(v["bf"], v["tf"], v["d"], v["tw"])
        # Comprimentos destravados, sem K   [5.3.5.2, 4.10.6.1]
        Lz = v.get("Lz", 0.0) or v.get("Lb", 0.0) or v["Ly"]
        Ne, Nex, Ney, Nez, Nexz = cls.ne_mono_simetria(
            v["Ix"], v["Iy"], v["J"], Cw, v["Lx"], v["Ly"], Lz,
            Ag, E, cls.G, v.get("x0", 0.0), 0.0, "x")
        lam0  = cls.lambda0(Ag, fy, Ne)
        chi_v = cls.chi_de_lambda0(lam0)
        Aef   = max(0.01, Ag - cls.area_perdida(
            {"bf": v["bf"], "tf": v["tf"], "h": v["h"], "tw": v["tw"], "d": v["d"],
             "soldado": soldado},
            "mono-simetria", chi_v, fy, E))
        NcRd  = chi_v * Aef * fy / ga1
        NcSd  = abs(v.get("Nc_sd", 0.0))
        taxa  = NcSd / NcRd if NcRd > 0 else 999.0
        st    = "OK ✓" if taxa <= 1.0 else "NOK ✗"
        s     = "─"
        lam_m = max(v["Lx"]/v["rx"], v["Ly"]/v["ry"])
        s_e   = "OK" if lam_m <= 200 else f"⚠ L/r = {lam_m:.0f} > 200 (5.3.7)"
        log = (
            f"COMPRESSÃO — Perfil U {'soldado' if soldado else 'laminado'} "
            f"(monossimétrico)  [5.3.5.2]\n{s*52}\n"
            f"  Solicitação Nc,Sd = {NcSd:.2f} kN\n"
            f"  Esbeltez L/r = {lam_m:.1f}   :  {s_e}\n\n"
            f"{s*18} Cargas Críticas {s*17}\n"
            f"  Nex  = {Nex:>10.2f} kN\n"
            f"  Ney  = {Ney:>10.2f} kN\n"
            f"  Nez  = {Nez:>10.2f} kN   (torção)\n"
            f"  Nexz = {Nexz:>10.2f} kN   (flexo-torção em torno de x)\n"
            f"  Ne   = {Ne:>10.2f} kN   ← min(Ney, Nexz)\n"
            f"  Cw   = {Cw:.0f} cm⁶   [D.2.8-a)]\n\n"
            f"{s*18} Flambagem {s*22}\n"
            f"  λ₀  = {lam0:.4f}   |   χ = {chi_v:.4f}\n"
            f"  Aef = {Aef:.4f} cm²   (Ag = {Ag:.2f} cm²)\n\n"
            f"{s*18} Resultado {s*22}\n"
            f"  Nc,Rd       = {NcRd:.2f} kN\n"
            f"  Taxa de uso = {taxa:.3f}   →   {st}\n"
        )
        return NcRd, taxa, log

    # ── Cálculo genérico (outros perfis) ────────────────────────

    @classmethod
    def calcular_NcRd_generico(cls, perfil: dict, mat: dict,
                               comps: dict, tipo: str, **kwargs) -> dict:
        Ag, fy, E, G = perfil["Ag"], mat["fy"], mat["E"], mat["G"]
        Ne = lam_max = lam_s = 0.0
        extra: List[str] = []

        if tipo == "cantoneira-dupla":
            # Eixo y = eixo de simetria (entre as abas costa a costa).
            # Flambagem em torno de y exige transferência de cisalhamento
            # pelos conectores → só Ney recebe a esbeltez modificada, ANTES
            # de compor a flexo-torção Neyz. Flambagem em torno de x não
            # mobiliza os conectores → Nex sem modificação.
            rx  = math.sqrt(perfil["Ix"] / Ag)
            ry  = math.sqrt(perfil["Iy"] / Ag)
            lam_x = comps["Lx"] / rx
            lam_y = comps["Ly"] / ry
            aperto = bool(kwargs.get("aperto_normal"))
            lam_ym, lam_s = cls.esbeltez_modificada(
                lam_y, perfil["l_conectores"], perfil["r_min_simples"],
                aperto_normal=aperto)
            lam_max = max(lam_x, lam_y)
            # 5.3.6.1 (obrigatório): ℓ/rmin de cada perfil ≤ 3/4·(L/r)0
            if lam_s > 0.75 * lam_max:
                raise ValueError(
                    f"5.3.6.1: ℓ/rmin = {lam_s:.1f} excede 3/4 do maior índice de "
                    f"esbeltez da barra composta (0,75 × {lam_max:.1f} = "
                    f"{0.75*lam_max:.1f}).\nReduza a distância entre as ligações.")
            Nex = math.pi**2 * E * perfil["Ix"] / comps["Lx"]**2
            Ney = math.pi**2 * E * Ag / lam_ym**2          # = π²EIy/Ly² se λm = λy
            Nez = (1 / perfil["ro_squared"]) * (
                  math.pi**2 * E * perfil["Cw"] / comps["Lz"]**2 + G * perfil["J"])
            H   = perfil["H"]
            Ney_Nez = Ney + Nez
            disc = max(0, 1 - 4 * Ney * Nez * H / Ney_Nez**2)
            Neyz = ((Ney_Nez) / (2 * H)) * (1 - math.sqrt(disc))
            Ne   = min(Nex, Neyz)
            if aperto:
                mod = f"λy,m = √(λy² + (ℓ/rmin)²) = {lam_ym:.1f}   [5.3.6.3-a), aperto normal]"
            elif lam_ym > lam_y:
                mod = (f"λy,m = √(λy² + (0,5·ℓ/rmin)²) = {lam_ym:.1f}   "
                       f"[5.3.6.3-b), solda/protendido, Ki = 0,5]")
            else:
                mod = "ℓ/rmin ≤ 40 → sem modificação   [5.3.6.3-b)]"
            extra = [
                f"λx = {lam_x:.1f}   |   λy = {lam_y:.1f}   |   ℓ/rmin = {lam_s:.1f} "
                f"≤ 0,75·{lam_max:.1f} OK [5.3.6.1]",
                mod,
                "Premissas: ligações de extremidade soldadas ou protendidas (5.3.6.2);",
                "           ≥ 2 ligações intermediárias uniformemente espaçadas (5.3.6.1)",
                f"Nex  = {Nex:>10.2f} kN",
                f"Ney  = {Ney:>10.2f} kN   (com λy,m)",
                f"Nez  = {Nez:>10.2f} kN   (torção)",
                f"Neyz = {Neyz:>10.2f} kN   (flexo-torção em torno de y)",
                f"Ne   = {Ne:>10.2f} kN   ← {'Nex' if Nex <= Neyz else 'Neyz'}",
            ]

        elif tipo == "cantoneira-simplificado":
            # rx1 do eixo PARALELO À ABA CONECTADA, coerente com Ix1 e Ag.
            rx1 = math.sqrt(perfil["Ix1"] / Ag)
            b1, b2, t = perfil["b1"], perfil["b2"], perfil["t"]
            rz = perfil.get("rz") or rx1
            # Condições de aplicação do método   [5.3.5.4.1]
            be, bs = max(b1, b2), min(b1, b2)
            if be / bs > 1.7:
                raise ValueError(
                    f"5.3.5.4.1-e): relação entre abas = {be/bs:.2f} > 1,7.\n"
                    "Pela 5.3.5.4.5, a barra deve ser tratada como flexo-compressão.")
            lim_bt = 0.71 * (E / fy)**0.5
            if be / t > lim_bt:
                raise ValueError(
                    f"5.3.5.4.1-f): b/t = {be/t:.1f} > 0,71√(E/fy) = {lim_bt:.1f}.\n"
                    "Pela 5.3.5.4.4, deve-se considerar a flexo-torção (5.3.5.2/5.3.5.3).")
            Ne, Leq, s_leq = cls.ne_cantoneira_simples(
                perfil["Ix1"], rx1, comps["Lx"], kwargs.get("tipo_estr"), E,
                b_con=b1, b_liv=b2, rmin=rz)
            if Leq / rx1 > 200:
                raise ValueError(
                    f"5.3.5.4.1-d): Lx1,eq/rx1 = {Leq/rx1:.1f} > 200 — método do "
                    "comprimento equivalente não aplicável.")
            # Limite L/r ≤ 200 (5.3.7) com o raio de giração MÍNIMO.
            lam_max = comps["Lx"] / rz
            tipo_txt = ("treliça espacial" if kwargs.get("tipo_estr") == "trelica_espacial"
                        else "treliça plana / barra individual")
            extra = [
                f"Tipo: {tipo_txt}",
                f"rx1 = √(Ix1/Ag) = {rx1:.3f} cm   (eixo paralelo à aba conectada)",
                f"Lx1/rx1 = {comps['Lx']/rx1:.1f}   →   {s_leq}",
                f"Lx1,eq/rx1 = {Leq/rx1:.1f} ≤ 200   |   abas {be/bs:.2f} ≤ 1,7   |   "
                f"b/t = {be/t:.1f} ≤ {lim_bt:.1f}",
                f"Ne  = {Ne:>10.2f} kN   [π²·E·Ix1/Lx1,eq² — 5.3.5.4.1]",
                "Premissas (5.3.5.4.1 a–c): carregada nas extremidades pela mesma aba,",
                "  ligada por solda ou ≥ 2 parafusos, sem ações transversais intermediárias",
            ]

        elif tipo in ("dupla-simetria", "tubo-circular"):
            Ne, *_ = cls.ne_dupla_simetria(
                perfil["Ix"], perfil["Iy"], perfil["J"], perfil["Cw"],
                comps["Lx"], comps["Ly"], comps["Lz"], Ag, E, G)

        elif tipo == "mono-simetria":
            Ne, *_ = cls.ne_mono_simetria(
                perfil["Ix"], perfil["Iy"], perfil["J"], perfil["Cw"],
                comps["Lx"], comps["Ly"], comps["Lz"], Ag, E, G,
                kwargs["x0"], kwargs["y0"], kwargs["eixo"])

        chi_v = cls.chi(Ag, fy, Ne)

        if tipo == "tubo-circular":
            D, t = perfil["D"], perfil["t"]
            lim1 = 0.11 * E / fy
            lim2 = 0.45 * E / fy
            if D / t <= lim1:
                Aef = Ag
            elif D / t <= lim2:
                Aef = ((0.038 / (D/t)) * (E/fy) + 2/3) * Ag
            else:
                raise ValueError(f"5.3.4: D/t = {D/t:.1f} supera 0,45·E/fy = {lim2:.1f} "
                                 "— tubo fora do escopo da norma.")
        else:
            Aef = max(0.0, Ag - cls.area_perdida(perfil, tipo, chi_v, fy, E))

        NcRd = chi_v * Aef * fy / mat.get("ga1", GAMMA_A1)
        return {"Ne": Ne, "chi": chi_v, "Ag": Ag, "Aef": Aef, "NcRd": NcRd,
                "lam_max": lam_max, "lam0": cls.lambda0(Ag, fy, Ne), "extra": extra}


ESFORCOS = {
    "Perfil I/H":         ["1. Compressão Isolada", "2. Tração Isolada",
                           "3. Flexão Isolada", "4. Cortante Isolado",
                           "5. Esforços Combinados"],
    "Perfil U":           ["1. Compressão Isolada", "2. Tração Isolada",
                           "3. Flexão Isolada (eixo x)",
                           "4. Cortante Isolado (eixo x)",
                           "5. Esforços Combinados"],
    "Tubo Circular":      ["1. Compressão Isolada", "2. Tração Isolada",
                           "3. Flexão Isolada", "4. Cortante Isolado",
                           "5. Esforços Combinados"],
    "Cantoneira Simples": ["1. Compressão Isolada", "2. Tração Isolada"],
    "Cantoneira Dupla":   ["1. Compressão Isolada", "2. Tração Isolada",
                           "4. Cortante Isolado"],
}


PERFIS = [
    ("工",  "Perfil I/H",       "Dupla Simetria\nTodos os esforços", "primary"),
    ("⊏",  "Perfil U",          "Mono Simetria\nTodos os esforços",  "info"),
    ("◯",  "Tubo Circular",     "Seção Fechada\nTodos os esforços",  "success"),
    ("∟",  "Cantoneira Simples","Barra simples\nCompressão + Tração", "warning"),
    ("⧺",  "Cantoneira Dupla",  "Barra composta\nComp. + Tração + V", "danger"),
]


ACOS_DB = {
    "MR 250 (≈ A36)": {"fy": "25.0", "fu": "40.0"},
    "AR 350 (≈ A572 Gr50)": {"fy": "35.0", "fu": "45.0"},
    "AR 415": {"fy": "41.5", "fu": "52.0"},
    "CG-26": {"fy": "25.5", "fu": "41.0"},
    "F-32 / Q-32": {"fy": "31.0", "fu": "41.0"},
    "NBR 8261 B (tubo circular)": {"fy": "29.0", "fu": "40.0"},
    "NBR 8261 C (tubo circular)": {"fy": "31.7", "fu": "42.7"},
    "Personalizado": None
}


COMBINACOES_DB = {
    "Normais": {"ga1": "1.10", "ga2": "1.35"},
    "Especiais ou de construção": {"ga1": "1.10", "ga2": "1.35"},
    "Excepcionais": {"ga1": "1.00", "ga2": "1.15"},
    "Personalizado": None
}


def campos(p: str, e: str) -> dict:
    """Campos de entrada de cada perfil e verificação (copiado de SteelCalcApp._refresh_inputs)."""
    c_esf = c_mat = c_geo = c_sec = []

    # ── PADRONIZAÇÃO DO BLOCO DE MATERIAL ──
    c_mat = [
        ("fy",  "Escoamento fy (kN/cm²)",  "35.0" if "I/H" in p else "25.0"),
        ("fu",  "Ruptura fu (kN/cm²)",     "45.0" if "I/H" in p else "40.0"),
        ("E",   "Módulo E (kN/cm²)",       "20000"),
        ("ga1", "γa1 (Escoam.)",           "1.10"),
        ("ga2", "γa2 (Ruptura)",           "1.35"),
    ]

    if "I/H" in p:
        c_sec = [
            ("fab", "Fabricação (Tabela 4 / D.2.8-f)", ("Laminado", "Soldado")),
            ("d",  "Altura d (cm)",             "20.5"),
            ("bf", "Largura bf (cm)",            "16.6"),
            ("tf", "Esp. mesa tf (cm)",          "1.18"),
            ("tw", "Esp. alma tw (cm)",          "0.72"),
            ("h",  "Alma h = d' (cm)",            "15.7"),
            ("Ag", "Área bruta Ag (cm²)",        "53.5"),
            ("An", "Área líquida An (cm²)",      "53.5"),
            ("Ix", "Inércia Ix (cm⁴)",           "4114"),
            ("Iy", "Inércia Iy (cm⁴)",           "901"),
            ("rx", "Raio giração rx (cm)",       "8.77"),
            ("ry", "Raio giração ry (cm)",       "4.10"),
            ("Zx", "Mód. plástico Zx (cm³)",    "448.6"),
            ("Wx", "Mód. elástico Wx (cm³)",    "401.4"),
            ("Zy", "Mód. plástico Zy (cm³)",    "165.7"),
            ("Wy", "Mód. elástico Wy (cm³)",    "108.5"),
            ("J",  "Const. torção J (cm⁴)",     "23.19"),
            ("Cw", "Cw (cm⁶) — 0 = calcular",   "83948"),
        ]
        if "Tração" in e:
            c_esf = [("Nt_sd", "Nt,Sd (kN)", "100.0")]
            c_geo = [("Ct", "Coef. redução Ct", "1.0"),
                     ("L_tr", "L destravado (cm) — 0 = não verificar L/r", "760")]
        elif "Compressão" in e:
            c_esf = [("Nc_sd", "Nc,Sd (kN)", "100.0")]
            c_geo = [("Lx","Lx destravado (cm)","760"),
                     ("Ly","Ly destravado (cm)","760"),
                     ("Lz","Lz destravado — torção (cm)","760")]
        elif "Flexão" in e:
            c_esf = [("Mx_sd", "Mx,Sd (kNm)", "60.0")]
            c_geo = [("Cb","Coef. Cb","1.0"),("Lb","Destrav. Lb (cm)","760")]
        elif "Cortante" in e:
            c_esf = [("V_sd", "V,Sd (kN)", "50.0")]
            c_geo = [("a","Dist. enrijecedores a (cm)","0")]
        elif "Combinados" in e:
            c_esf = [
                ("Nt_sd","Tração Nt,Sd (kN)","0"),
                ("Nc_sd","Comp. Nc,Sd (kN)","92.7"),
                ("Mx_t","Mx tração (kNm)","0"),
                ("Mx_c","Mx comp. (kNm)","63.5"),
                ("My_t","My tração (kNm)","0"),
                ("My_c","My comp. (kNm)","0"),
            ]
            c_geo = [
                ("Lx","Lx destravado (cm)","760"),
                ("Ly","Ly destravado (cm)","760"),
                ("Lb","Lb (cm)","760"),("Ct","Ct","1.0"),
                ("Cb_t","Cb tração","1.0"),("Cb_c","Cb comp.","1.81"),
            ]
    elif "Perfil U" in p:
        c_sec = [
            ("fab", "Fabricação (Tabela 4 / D.2.8-f)", ("Laminado", "Soldado")),
            ("d",  "Altura d (cm)",              "20.0"),
            ("bf", "Largura mesa bf (cm)",       "7.5"),
            ("tf", "Esp. mesa tf (cm)",          "1.10"),
            ("tw", "Esp. alma tw (cm)",          "0.75"),
            ("h",  "Altura alma h (cm)",         "17.0"),
            ("Ag", "Área bruta Ag (cm²)",        "32.2"),
            ("An", "Área líquida An (cm²)",      "32.2"),
            ("Ix", "Inércia Ix (cm⁴)",           "1910"),
            ("Iy", "Inércia Iy (cm⁴)",           "148"),
            ("rx", "Raio giração rx (cm)",       "7.70"),
            ("ry", "Raio giração ry (cm)",       "2.14"),
            ("Zx", "Mód. plástico Zx (cm³)",     "221"),
            ("Wx", "Mód. elástico Wx (cm³)",     "191"),
            ("Zy", "Mód. plástico Zy (cm³)",     "0"),
            ("Wy", "Mód. elástico Wy (cm³)",     "0"),
            ("J",  "Const. torção J (cm⁴)",      "8.5"),
            ("Cw", "Cw (cm⁶) — 0 = calcular",    "0"),
            ("x0", "Centro cisalh. x0 (cm)",     "2.0"),
        ]
        if "Tração" in e:
            c_esf = [("Nt_sd", "Nt,Sd (kN)", "100.0")]
            c_geo = [("Ct", "Coef. redução Ct", "1.0"),
                     ("L_tr", "L destravado (cm) — 0 = não verificar L/r", "400")]
        elif "Compressão" in e:
            c_esf = [("Nc_sd", "Nc,Sd (kN)", "100.0")]
            c_geo = [("Lx","Lx destravado (cm)","400"),
                     ("Ly","Ly destravado (cm)","400"),
                     ("Lz","Lz destravado — torção (cm)","400")]
        elif "Flexão" in e:
            c_esf = [("Mx_sd", "Mx,Sd (kNm)", "20.0")]
            c_geo = [("Cb","Coef. Cb","1.0"),("Lb","Destrav. Lb (cm)","200")]
        elif "Cortante" in e:
            c_esf = [("V_sd", "V,Sd (kN)", "50.0")]
            c_geo = [("a","Dist. enrijecedores a (cm)","0")]
        elif "Combinados" in e:
            c_esf = [("Nt_sd","Tração Nt,Sd (kN)","0"),
                     ("Nc_sd","Comp. Nc,Sd (kN)","80"),
                     ("Mx_t","Mx tração (kNm)","0"),("Mx_c","Mx comp. (kNm)","15"),
                     ("My_t","My tração (kNm)","0"),("My_c","My comp. (kNm)","0")]
            c_geo = [("Lx","Lx destravado (cm)","400"),
                     ("Ly","Ly destravado (cm)","400"),
                     ("Lz","Lz destravado — torção (cm)","400"),
                     ("Lb","Lb (cm)","400"),("Ct","Ct","1.0"),
                     ("Cb_t","Cb tração","1.0"),("Cb_c","Cb comp.","1.0")]

    elif "Tubo" in p:
        c_sec = [
            ("D",  "Diâmetro externo D (cm)",  "21.9"),
            ("t",  "Espessura t (cm)",         "0.80"),
            ("Ag", "Área bruta Ag (cm²)",      "53.1"),
            ("An", "Área líquida An (cm²)",    "53.1"),
            ("Ix", "Inércia Ix (cm⁴)",         "2960"),
            ("J",  "Const. torção J (cm⁴)",    "5920"),
            ("Wx", "Mód. elástico Wx (cm³)",   "270"),
            ("Zx", "Mód. plástico Zx (cm³)",   "357"),
        ]
        if "Tração" in e:
            c_esf = [("Nt_sd", "Nt,Sd (kN)", "100.0")]
            c_geo = [("Ct", "Coef. redução Ct", "1.0"),
                     ("L_tr", "L destravado (cm) — 0 = não verificar L/r", "400")]
        elif "Compressão" in e:
            c_esf = [("Nc_sd", "Nc,Sd (kN)", "100.0")]
            c_geo = [("Lx","Lx (cm)","400"),("Ly","Ly (cm)","400"),("Lz","Lz (cm)","400")]
        elif "Flexão" in e:
            c_esf = [("Mx_sd", "Mx,Sd (kNm)", "40.0")]
            c_geo = []
        elif "Cortante" in e:
            c_esf = [("V_sd", "V,Sd (kN)", "50.0")]
            c_geo = [("Lv","Lv — V máx→nulo (cm)","200")]
        elif "Combinados" in e:
            c_esf = [("Nt_sd","Tração Nt,Sd (kN)","0"),
                     ("Nc_sd","Comp. Nc,Sd (kN)","300"),
                     ("Mx_t","Mx tração (kNm)","0"),("Mx_c","Mx comp. (kNm)","25"),
                     ("My_t","My tração (kNm)","0"),("My_c","My comp. (kNm)","0")]
            c_geo = [("Lx","Lx (cm)","400"),("Ly","Ly (cm)","400"),
                     ("Lz","Lz (cm)","400"),("Ct","Ct","1.0")]

    elif "Simples" in p:
        # Defaults: L 100 x 100 x 10.  Ix1 = eixo pelo centroide PARALELO
        # à aba conectada (5.3.5.4); rz = raio mínimo, só para L/r ≤ 200 (5.3.7).
        c_sec = [("b1","Aba conectada b1 (cm)","10.0"),
                 ("b2","Aba livre b2 (cm)","10.0"),
                 ("t","Espessura t (cm)","1.00"),
                 ("Ag","Área bruta Ag (cm²)","19.2"),
                 ("An","Área líquida An (cm²)","17.0"),
                 ("Ix1","Ix1 — eixo paralelo à aba conectada (cm⁴)","177"),
                 ("rz","Raio mínimo rz (cm)","1.95")]
        if "Tração" in e:
            c_esf = [("Nt_sd", "Nt,Sd (kN)", "100.0")]
            c_geo = [("Ct", "Coef. redução Ct", "0.80"),
                     ("L_tr", "L destravado (cm) — 0 = não verificar L/r", "200")]
        else:
            c_esf = [("Nc_sd","Nc,Sd (kN)","100.0")]
            c_geo = [("trelica", "Situação (5.3.5.4)",
                      ("Treliça plana / barra individual", "Treliça espacial")),
                     ("Lx","Lx1 — entre pontos de trabalho (cm)","200")]

    elif "Dupla" in p:
        c_sec = [("b","Aba b (cm)","7.62"),("t","Espessura t (cm)","0.64"),
                 ("Ag","Área bruta 2L (cm²)","18.6"),
                 ("An","Área líquida 2L (cm²)","16.5"),
                 ("Ix","Inércia Ix 2L (cm⁴)","100"),
                 ("Iy","Inércia Iy 2L (cm⁴)","120"),
                 ("J","Const. torção J (cm⁴)","2.5"),
                 ("Cw","Cw (cm⁶)","1.0"),
                 ("ro2","r₀² (cm²)","30.0"),("H","H (adimensional)","0.75"),
                 ("rmin_s","r_min 1L (cm)","1.5"),
                 ("l_con","L entre conectores (cm)","50")]
        if "Tração" in e:
            c_esf = [("Nt_sd", "Nt,Sd (kN)", "100.0")]
            c_geo = [("Ct", "Coef. redução Ct", "0.85"),
                     ("L_tr", "L destravado (cm) — 0 = não verificar L/r", "300")]
        elif "Cortante" in e:
            c_esf = [("V_sd", "V,Sd (kN)", "30.0")]
            c_geo = []
        else:
            c_esf = [("Nc_sd","Nc,Sd (kN)","100.0")]
            c_geo = [("conector", "Ligações intermediárias (5.3.6.3)",
                      ("Solda ou parafuso protendido", "Parafuso com aperto normal")),
                     ("Lx","Lx destravado (cm)","300"),("Ly","Ly destravado (cm)","300"),
                     ("Lz","Lz destravado — torção (cm)","300")]


    return {"esforcos": c_esf, "material": c_mat, "geometria": c_geo, "secao": c_sec}


def despachar(p: str, e: str, v: dict):
    """Escolhe a rotina do Motor (copiado de SteelCalcApp._calcular). Retorna (taxa, memória)."""
    taxa = 0.0
    log = ""
    if "I/H" in p or "Perfil U" in p:
        tipo = "U" if "Perfil U" in p else "I"
        if "Tração" in e:
            _, taxa, log = Motor.calcular_tracao(v)
        elif "Compressão" in e:
            if tipo == "U":
                _, taxa, log = Motor.calcular_compressao_u(v)
            else:
                _, taxa, log = Motor.calcular_compressao(v)
        elif "Flexão" in e:
            _, taxa, log = Motor.calcular_flexao(
                v, v.get("Cb", 1.0), v.get("Mx_sd", 0.0), tipo)
        elif "Cortante" in e:
            _, taxa, log = Motor.calcular_cortante(v, tipo)
        elif "Combinados" in e:
            taxa, log = Motor.calcular_combinados(v, tipo)

    elif "Tubo" in p:
        if "Tração" in e:
            _, taxa, log = Motor.calcular_tracao(v)
        elif "Flexão" in e:
            _, taxa, log = Motor.flexao_tubo_circular(v, v.get("Mx_sd", 0.0))
        elif "Cortante" in e:
            _, taxa, log = Motor.cortante_tubo_circular(v)
        elif "Combinados" in e:
            taxa, log = Motor.calcular_combinados(v, "TUBO")
        else:
            mat  = {"fy": v["fy"], "E": v["E"], "G": G_ACO, "ga1": v["ga1"]}
            comps = {"Lx": v["Lx"], "Ly": v["Ly"], "Lz": v["Lz"]}
            pfil = {"D": v["D"], "t": v["t"], "Ag": v["Ag"],
                    "Ix": v["Ix"], "Iy": v["Ix"], "J": v["J"], "Cw": 0.0}
            res  = Motor.calcular_NcRd_generico(pfil, mat, comps, "tubo-circular")
            taxa, log = Motor.log_compressao_generico(
                res, v.get("Nc_sd", 0.0), "Tubo Circular  [5.3.4.3]")

    elif "Simples" in p:
        if "Tração" in e:
            _, taxa, log = Motor.calcular_tracao(v)
        else:
            mat  = {"fy": v["fy"], "E": v["E"], "G": G_ACO, "ga1": v["ga1"]}
            comps = {"Lx": v["Lx"], "Ly": v["Lx"], "Lz": v["Lx"]}
            pfil = {"Ag": v["Ag"], "Ix1": v["Ix1"], "rz": v["rz"],
                    "b1": v["b1"], "b2": v["b2"], "t": v["t"]}
            res  = Motor.calcular_NcRd_generico(
                pfil, mat, comps, "cantoneira-simplificado",
                tipo_estr=("trelica_espacial"
                           if "espacial" in str(v.get("trelica", "")).lower()
                           else "trelica_plana"))
            taxa, log = Motor.log_compressao_generico(
                res, v.get("Nc_sd", 0.0), "Cantoneira Simples  [5.3.5.4]")

    elif "Dupla" in p:
        if "Tração" in e:
            _, taxa, log = Motor.calcular_tracao(v)
        elif "Cortante" in e:
            _, taxa, log = Motor.cortante_2cantoneiras_T(v)
        else:
            mat  = {"fy": v["fy"], "E": v["E"], "G": G_ACO, "ga1": v["ga1"]}
            comps = {"Lx": v["Lx"], "Ly": v["Ly"], "Lz": v["Lz"]}
            pfil = {"Ag": v["Ag"], "Ix": v["Ix"], "Iy": v["Iy"],
                    "J": v["J"], "Cw": v["Cw"],
                    "ro_squared": v["ro2"], "H": v["H"],
                    "b_aba": v["b"], "t": v["t"],
                    "l_conectores": v["l_con"], "r_min_simples": v["rmin_s"]}
            res  = Motor.calcular_NcRd_generico(
                pfil, mat, comps, "cantoneira-dupla",
                aperto_normal="aperto" in str(v.get("conector", "")).lower())
            taxa, log = Motor.log_compressao_generico(
                res, v.get("Nc_sd", 0.0), "Cantoneira Dupla  [5.3.5.2 + 5.3.6]")


    return taxa, log
