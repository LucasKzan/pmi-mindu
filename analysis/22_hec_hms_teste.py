"""TESTE do HEC-HMS na sub-bacia do Mindu: chuva de projeto em vazão, SEM CALIBRAÇÃO.

Uso, com o Python do QGIS (traz GDAL e numpy):
    python-qgis-ltr.bat -B analysis/22_hec_hms_teste.py "C:/caminho/HEC-HMS-4.14"

Monta o projeto em data/raw/hec/hms_teste/ (fora do Git), roda o HEC-HMS pela linha de comando,
refaz a conta em Python para conferir e grava data/products/hec_hms_teste.json.

As hipóteses abaixo são de teste e podem mudar. Ver docs/13_VIABILIDADE_HEC_HMS_RAS.md.
"""
import base64
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from osgeo import gdal

gdal.UseExceptions()
RAIZ = Path(__file__).resolve().parents[1]
PROJETO = RAIZ / "data/raw/hec/hms_teste"
SAIDA = RAIZ / "data/products/hec_hms_teste.json"

TEMPOS_DE_RETORNO = (10, 25, 50, 100)
DURACOES_H = (5, 6, 7)
TC_BACIA_H = (5.0, 7.1)  # Queiroz e outros, 2020: método cinemático e média de nove fórmulas
PASSO_MIN = 10
HORAS_SIMULADAS = 36
INICIO = datetime(2000, 1, 1)
# CN do TR-55 (NRCS, 1986), umidade antecedente II, Ia = 0,2 S. Classe do MapBiomas: (nome, grupo A, grupo B)
CN = {
    24: ("área urbanizada: residencial, lotes de até 500 m², 65% impermeável", 77, 85),
    3: ("floresta: mata em boa condição", 30, 55),
    6: ("floresta alagável: mata em boa condição", 30, 55),
    1: ("floresta: mata em boa condição", 30, 55),
    12: ("campo: pasto em boa condição", 39, 61),
    15: ("pastagem: pasto em boa condição", 39, 61),
    25: ("solo exposto", 77, 86),
    33: ("água", 100, 100),
}


def intensidade(t_h, tr):
    """IDF de Manaus (SGB/CPRM, 2015), em mm/h."""
    a, b, c, d, e = (7.6923, 30.1477, 10.317, 40.4776, 19.4 / 60) if t_h < 1 else (4.66, 18.2873, 12.6124, 49.548, 0)
    return ((a * np.log(tr) + b) * np.log(t_h + e) + c * np.log(tr) + d) / t_h


def chuva(tr, duracao_h):
    """Blocos alternados: o bloco mais intenso no meio e os demais dos dois lados."""
    n = duracao_h * 60 // PASSO_MIN
    acumulada = np.maximum.accumulate([intensidade((k + 1) * PASSO_MIN / 60, tr) * (k + 1) * PASSO_MIN / 60 for k in range(n)])
    blocos = sorted(np.diff(np.r_[0, acumulada]), reverse=True)
    ordem = [0.0] * n
    meio = n // 2
    for k, bloco in enumerate(blocos):
        ordem[meio + (k + 1) // 2 * (-1 if k % 2 else 1)] = float(bloco)
    return np.array(ordem)


# ---------- Bacia: sub-bacias a partir da grade do Relevo 3D ----------
G = json.loads((RAIZ / "frontend/sigweb-dashboard/public/data/relevo3d.json").read_text(encoding="utf-8"))
W, H = G["w"], G["h"]


def grade(nome, tipo=np.uint8):
    return np.frombuffer(base64.b64decode(G[nome]), tipo)


hand, direcao, altitude = grade("hand"), grade("dir"), grade("z", "<u2") / 10
PULO = (0, -W, -W + 1, 1, W + 1, W, W - 1, -1, -W - 1)
PASSO_M = [0] + [float(np.hypot(dx * G["dx"], dy * G["dy"])) for dx, dy in ((0, 1), (1, 1), (1, 0), (1, 1), (0, 1), (1, 1), (1, 0), (1, 1))]
montante = {}
for i in np.flatnonzero((hand < 255) & (direcao > 0)):
    montante.setdefault(int(i) + PULO[direcao[i]], []).append(int(i))


def bacia_de(exutorio):
    """Células que escoam para o exutório e a distância de cada uma até ele, em metros."""
    dist, pilha = {exutorio: 0.0}, [exutorio]
    while pilha:
        i = pilha.pop()
        for j in montante.get(i, ()):
            dist[j] = dist[i] + PASSO_M[direcao[j]]
            pilha.append(j)
    return dist


saida = G["saida"]
tudo = bacia_de(saida)
ordem = sorted(tudo, key=tudo.get, reverse=True)
celulas = dict.fromkeys(tudo, 1)
for i in ordem[:-1]:
    celulas[i + PULO[direcao[i]]] += celulas[i]
eixo = [saida]
while montante.get(eixo[-1]):
    eixo.append(max(montante[eixo[-1]], key=celulas.get))


def no_km(km):
    return min(eixo, key=lambda i: abs(tudo[i] - km * 1000))


# Maior afluente do canal principal abaixo do trecho piloto
maior = max(((celulas[j], j, i) for i, acima in zip(eixo, eixo[1:], strict=False) if tudo[i] < 10000 for j in montante[i] if j != acima))
_, afluente, confluencia = maior
antes = eixo[eixo.index(confluencia) + 1]
pontos = {"Km12": no_km(12), "Km10": no_km(10), "AntesDoAfluente": antes, "Afluente": afluente, "Saida": saida}
conjuntos = {n: set(bacia_de(c)) for n, c in pontos.items()}
SUB = {  # nome: (células, exutório)
    "S1_ate_km12": (conjuntos["Km12"], pontos["Km12"]),
    "S2_trecho_km12_a_10": (conjuntos["Km10"] - conjuntos["Km12"], pontos["Km10"]),
    "S3_km10_ao_afluente": (conjuntos["AntesDoAfluente"] - conjuntos["Km10"], pontos["AntesDoAfluente"]),
    "S4_afluente": (conjuntos["Afluente"], pontos["Afluente"]),
    "S5_baixo_curso": (conjuntos["Saida"] - conjuntos["AntesDoAfluente"] - conjuntos["Afluente"], pontos["Saida"]),
}
assert sum(len(c) for c, _ in SUB.values()) == len(tudo)

passo = G["celula_graus"]
uso = gdal.Warp("", str(RAIZ / "data/raw/mapbiomas_gee/mapbiomas_c10_mindu_2000_2024.tif"), format="MEM", dstSRS="EPSG:4326",
                width=W, height=H, resampleAlg="near",
                outputBounds=(G["oeste"], G["norte"] - H * passo, G["oeste"] + W * passo, G["norte"]))
assert uso.GetRasterBand(uso.RasterCount).GetDescription() in ("a2024", ""), "a última banda não é 2024"
classe = uso.GetRasterBand(uso.RasterCount).ReadAsArray().ravel()


def kirpich_relativo(comprimento_m, desnivel_m):
    """Só a forma da fórmula: a escala vem do tempo de concentração publicado para a bacia."""
    return comprimento_m ** 0.77 * (max(desnivel_m, 1.0) / comprimento_m) ** -0.385


longe = max(tudo, key=tudo.get)
escala_bacia = kirpich_relativo(tudo[longe], altitude[longe] - altitude[saida])
bacias = {}
for nome, (conjunto, fim) in SUB.items():
    idx = np.fromiter(conjunto, int)
    com_uso = idx[classe[idx] > 0]  # o recorte do MapBiomas não cobre algumas células da borda
    assert len(com_uso) > 0.98 * len(idx), f"{nome}: falta uso do solo em {len(idx) - len(com_uso)} células"
    classes, quantas = np.unique(classe[com_uso], return_counts=True)
    desconhecidas = set(classes.tolist()) - set(CN)
    assert not desconhecidas, f"classe do MapBiomas sem CN: {desconhecidas}"
    distancia = {i: tudo[i] - tudo[fim] for i in conjunto}
    topo = max(distancia, key=distancia.get)
    bacias[nome] = {
        "area_km2": len(idx) * G["haCel"] / 100,
        "urbanizada_pct": 100 * float(quantas[classes == 24].sum()) / len(com_uso),
        "cn": {g: float(sum(CN[int(c)][k] * q for c, q in zip(classes, quantas, strict=True)) / len(com_uso)) for g, k in (("A", 1), ("B", 2))},
        "fracao_tc": kirpich_relativo(distancia[topo], altitude[topo] - altitude[fim]) / escala_bacia,
    }
# Canal entre os nós: mesma velocidade média da bacia, comprimento / tempo de concentração
CANAL = {n: (tudo[a] - tudo[b]) / tudo[longe] for n, a, b in (
    ("R1_km12_a_10", pontos["Km12"], pontos["Km10"]), ("R2_km10_ao_afluente", pontos["Km10"], confluencia), ("R3_ate_a_saida", confluencia, saida))}
REDE = {  # nó: (sub-bacias que chegam, canal que chega e o nó de onde ele vem)
    "J_km12": (["S1_ate_km12"], None), "J_km10": (["S2_trecho_km12_a_10"], ("R1_km12_a_10", "J_km12")),
    "J_afluente": (["S3_km10_ao_afluente", "S4_afluente"], ("R2_km10_ao_afluente", "J_km10")),
    "J_saida": (["S5_baixo_curso"], ("R3_ate_a_saida", "J_afluente")),
}
NOMES = {"J_km12": "Entrada do trecho (km 12)", "J_km10": "Fim do trecho (km 10)", "J_afluente": "Abaixo do maior afluente", "J_saida": "Saída da bacia"}


def retardo_min(nome, tc):
    return 60 * 0.6 * tc * bacias[nome]["fracao_tc"]


# ---------- Conferência independente em Python ----------
CURVA = np.array([0, .03, .1, .19, .31, .47, .66, .82, .93, .99, 1, .99, .93, .86, .78, .68, .56, .46, .39, .33, .28, .207, .147, .107, .077, .055, .04, .029, .021, .015, .011, .005, 0])
TEMPO = np.r_[np.arange(0, 2.01, .1), np.arange(2.2, 4.01, .2), 4.5, 5.0]


def conferir(chuvas, grupo, tc):
    dt = 1 / 60
    por_minuto = np.repeat(chuvas / PASSO_MIN, PASSO_MIN)
    n = HORAS_SIMULADAS * 60
    acumulada = np.r_[np.cumsum(por_minuto), np.full(n - len(por_minuto), por_minuto.sum())]
    vazao = {}
    for nome, b in bacias.items():
        s = 25400 / b["cn"][grupo] - 254
        efetiva = np.where(acumulada > .2 * s, (acumulada - .2 * s) ** 2 / (acumulada + .8 * s), 0)
        pico = dt / 2 + retardo_min(nome, tc) / 60
        hu = np.interp(np.arange(0, 5 * pico, dt) / pico, TEMPO, CURVA)
        hu *= b["area_km2"] / 3.6 / (hu.sum() * dt)
        vazao[nome] = np.convolve(np.diff(np.r_[0, efetiva]), hu)[:n]
    nos = {}
    for no, (subs, canal) in REDE.items():
        q = sum(vazao[s] for s in subs)
        if canal:
            atraso = round(CANAL[canal[0]] * tc * 60)
            q = q + np.r_[np.zeros(atraso), nos[canal[1]]][:n]
        nos[no] = q
    return {k: float(v.max()) for k, v in nos.items()}


# ---------- Projeto do HEC-HMS ----------
def data(d):
    return f"{d.day} {d:%B} {d.year}"


def bloco(*linhas):
    return "\n     ".join(linhas) + "\nEnd:\n\n"


def escrever_projeto():
    PROJETO.mkdir(parents=True, exist_ok=True)
    for velho in PROJETO.glob("*"):
        if velho.is_file():
            velho.unlink()
    for velho in (PROJETO / "results").glob("*.results"):
        velho.unlink()
    fim = INICIO + timedelta(hours=HORAS_SIMULADAS)
    carimbo = ("Last Modified Date: 1 January 2000", "Last Modified Time: 00:00:00")
    hms = bloco("Project: mindu_teste", "Description: TESTE sem calibracao - sub-bacia do Mindu", "Version: 4.14", "Filepath Separator: \\", "DSS File Name: mindu_teste.dss", "Time Zone ID: America/Manaus")
    medidor = "Gage Manager: mindu_teste\n     Version: 4.14\n     Filepath Separator: \\\nEnd:\n\n"
    rodadas, casos, chuvas = "", [], {}
    for tr in TEMPOS_DE_RETORNO:
        for d in DURACOES_H:
            nome = f"TR{tr}_{d}h"
            chuvas[nome] = chuva(tr, d)
            medidor += bloco(f"Gage: {nome}", f"Gage: {nome}", "Gage Type: Precipitation", *carimbo, "Reference Height Units: Meters", "Reference Height: 10",
                             "Data Source Type: External DSS", "Filename: chuva.dss", f"Pathname: //{nome}/PRECIP-INC//{PASSO_MIN}MIN/IDF/", "Variant: Variant-1",
                             f"  Start Time: {data(INICIO)}, 00:00", f"  End Time: {data(fim)}, {fim:%H:%M}", "End Variant: Variant-1")
            met = bloco(f"Meteorology: {nome}", *carimbo, "Version: 4.14", "Unit System: Metric", "Set Missing Data to Default: Yes", "Precipitation Method: Specified Average",
                        *(f"{m} Method: None" for m in ("Air Temperature", "Atmospheric Pressure", "Dew Point", "Wind Speed", "Shortwave Radiation", "Longwave Radiation", "Snowmelt")),
                        "Evapotranspiration Method: No Evapotranspiration", *(f"Use Basin Model: Bacia_{g}_{i}" for g in "AB" for i in range(len(TC_BACIA_H))))
            met += bloco("Precip Method Parameters: Specified Average", *carimbo, "Allow Depth Override: Yes")
            met += "".join(bloco(f"Subbasin: {s}", *carimbo, f"Gage: {nome}") for s in bacias)
            (PROJETO / f"{nome}.met").write_text(met, encoding="ascii")
            hms += bloco(f"Precipitation: {nome}", f"Filename: {nome}.met", *carimbo)
    for g in "AB":
        for i, tc in enumerate(TC_BACIA_H):
            modelo = f"Bacia_{g}_{i}"
            t = bloco(f"Basin: {modelo}", f"Description: Grupo {g}, tc {tc} h", *carimbo, "Version: 4.14", "Filepath Separator: \\", "Unit System: Metric", "Missing Flow To Zero: No",
                      "Enable Flow Ratio: No", "Compute Local Flow At Junctions: No", "Unregulated Output Required: No", "Enable Sediment Routing: No")
            for k, (no, (subs, canal)) in enumerate(REDE.items()):
                if canal:
                    t += bloco(f"Reach: {canal[0]}", *carimbo, f"Canvas X: {k * 1000}", "Canvas Y: 0", f"From Canvas X: {k * 1000 - 1000}", "From Canvas Y: 0", f"Downstream: {no}",
                               "Route: Lag", "Initial Variable: Combined Inflow", f"Lag: {round(CANAL[canal[0]] * tc * 60)}", "Channel Loss: None")
                for j, s in enumerate(subs):
                    b = bacias[s]
                    t += bloco(f"Subbasin: {s}", *carimbo, f"Canvas X: {k * 1000}", f"Canvas Y: {500 + 500 * j}", f"Area: {b['area_km2']:.4f}", f"Downstream: {no}", "Discretization: None",
                               "Canopy: None", "Allow Simultaneous Precip Et: No", "Plant Uptake Method: None", "Surface: None", "LossRate: SCS", "Percent Impervious Area: 0.0",
                               f"Curve Number: {b['cn'][g]:.3f}", "Transform: SCS", f"Lag: {retardo_min(s, tc):.2f}", "Unitgraph Type: STANDARD", "Baseflow: None")
                seguinte = next((c[0] for _, c in REDE.values() if c and c[1] == no), None)
                t += bloco(f"Junction: {no}", *carimbo, f"Canvas X: {k * 1000}", "Canvas Y: 0", *([f"Downstream: {seguinte}"] if seguinte else []))
            (PROJETO / f"{modelo}.basin").write_text(t, encoding="ascii")
            hms += bloco(f"Basin: {modelo}", f"Filename: {modelo}.basin", *carimbo)
            for tr in TEMPOS_DE_RETORNO:
                for d in DURACOES_H:
                    rodada = f"{modelo}_TR{tr}_{d}h"
                    casos.append((rodada, g, tc, tr, d))
                    rodadas += bloco(f"Run: {rodada}", f"Log File: {rodada}.log", "DSS File: saida.dss", "Is Save Spatial Results: No", *carimbo, f"Basin: {modelo}", f"Precip: TR{tr}_{d}h",
                                     "Control: Controle", "Save State Type: None", "Time-Series Output: Save All", "Time Series Results Manager Start:", "Time Series Results Manager End:")
    hms += bloco("Control: Controle", "FileName: Controle.control")
    (PROJETO / "Controle.control").write_text(bloco("Control: Controle", *carimbo, "Version: 4.14", f"Start Date: {data(INICIO)}", "Start Time: 00:00", f"End Date: {data(fim)}", f"End Time: {fim:%H:%M}", "Time Interval: 1"), encoding="ascii")
    (PROJETO / "mindu_teste.hms").write_text(hms, encoding="ascii")
    (PROJETO / "mindu_teste.gage").write_text(medidor, encoding="ascii")
    (PROJETO / "mindu_teste.run").write_text(rodadas, encoding="ascii")
    series = {n: [round(float(x), 4) for x in np.r_[c, np.zeros(HORAS_SIMULADAS * 60 // PASSO_MIN - len(c))]] for n, c in chuvas.items()}
    (PROJETO / "rodar.py").write_text(f"""
from hec.heclib.dss import HecDss
from hec.heclib.util import HecTime
from hec.io import TimeSeriesContainer
from hms.model import Project
from hms import Hms
pasta = {PROJETO.as_posix()!r}
dss = HecDss.open(pasta + '/chuva.dss')
for nome, valores in {series!r}.items():
    inicio = HecTime('01Jan2000', '0000')
    t = TimeSeriesContainer()
    t.fullName = '//' + nome + '/PRECIP-INC/01JAN2000/{PASSO_MIN}MIN/IDF/'
    t.interval = {PASSO_MIN}
    t.times = [inicio.value() + {PASSO_MIN} * (k + 1) for k in range(len(valores))]
    t.values = valores
    t.numberValues = len(valores)
    t.units = 'MM'
    t.type = 'PER-CUM'
    dss.put(t)
dss.done()
projeto = Project.open(pasta + '/mindu_teste.hms')
for r in {[c[0] for c in casos]!r}:
    projeto.computeRun(r)
projeto.close()
Hms.shutdownEngine()
""", encoding="ascii")
    return casos, chuvas


def rodar(pasta_hms):
    raiz = Path(pasta_hms).resolve()
    b = raiz / "bin"
    ambiente = dict(os.environ, PATH=os.pathsep.join(map(str, (b, b / "gdal", b / "taudem", b / "netcdf", os.environ["PATH"]))),
                    PROJ_LIB=str(b / "gdal/projlib"), GDAL_DATA=str(b / "gdal/gdal-data"))
    ambiente.pop("PYTHONHOME", None)
    ambiente.pop("PYTHONPATH", None)
    ambiente.pop("GDAL_DRIVER_PATH", None)  # os plugins do QGIS não servem ao GDAL do HEC-HMS
    jars = f"{raiz / 'hms.jar'};{raiz / 'lib'}\\*"
    r = subprocess.run([str(raiz / "jre/bin/java"), "-Dpython.import.site=false", f"-Dpython.path={jars}", f"-Djava.library.path={b};{b / 'gdal'};{b / 'hdf'}",
                        "-classpath", jars, "hms.Hms", "-s", str(PROJETO / "rodar.py")], cwd=raiz, env=ambiente, capture_output=True, text=True, errors="replace", timeout=280)
    (PROJETO / "rodar.log").write_text(r.stdout + "\n--- erros ---\n" + r.stderr, encoding="utf-8")
    return r


def ler_resultado(rodada):
    arquivo = next((PROJETO / "results").glob(f"RUN_{rodada}.results"))
    texto = arquivo.read_text(encoding="utf-8", errors="replace")
    saida_hms = {}
    for nome, corpo in re.findall(r'<BasinElement name="([^"]+)"[^>]*>(.*?)</BasinElement>', texto, re.S):
        pico = re.search(r'type="Outflow Maximum"[^>]*?value="([^"]+)"', corpo) or re.search(r'value="([^"]+)"[^>]*?type="Outflow Maximum"', corpo)
        if pico:
            saida_hms[nome] = float(pico.group(1))
    return saida_hms


if __name__ == "__main__":
    casos, chuvas = escrever_projeto()
    for nome, b in bacias.items():
        print(f"{nome:22s} {b['area_km2']:6.2f} km²  urbanizada {b['urbanizada_pct']:.0f}%  CN A {b['cn']['A']:.1f}  B {b['cn']['B']:.1f}  retardo {retardo_min(nome, 5.0):.0f} min")
    print("Canais, min com tc de 5 h:", {k: round(v * 300) for k, v in CANAL.items()}, "| afluente entra no km", round(tudo[confluencia] / 1000, 1))
    rodar(sys.argv[1])
    linhas, maior_diferenca = [], 0
    for rodada, g, tc, tr, d in casos:
        hms = ler_resultado(rodada)
        python = conferir(chuvas[f"TR{tr}_{d}h"], g, tc)
        for no in NOMES:
            maior_diferenca = max(maior_diferenca, abs(hms[no] / python[no] - 1))
        linhas.append({"grupo_de_solo": g, "tempo_de_concentracao_h": tc, "tempo_de_retorno_anos": tr, "duracao_h": d,
                       "chuva_mm": round(float(chuvas[f"TR{tr}_{d}h"].sum()), 1), "pico_m3s": {n: round(hms[n], 1) for n in NOMES}})
    print(f"HEC-HMS x conta em Python: diferença máxima de {100 * maior_diferenca:.2f}%")
    if maior_diferenca > 0.03:
        sys.exit("Diferença acima de 3%. Nada foi gravado.")
    faixas = [{"tempo_de_retorno_anos": tr, "pico_m3s": {n: {
        **{g: [min(v), max(v)] for g in "AB" for v in [[x["pico_m3s"][n] for x in linhas if x["tempo_de_retorno_anos"] == tr and x["grupo_de_solo"] == g]]}} for n in NOMES}}
        for tr in TEMPOS_DE_RETORNO]
    SAIDA.write_text(json.dumps({
        "situacao": "TESTE, sem calibração. Os parâmetros ainda podem mudar. Não usar para decisão.",
        "programa": "HEC-HMS 4.14 (USACE)", "natureza": "Modelado",
        "hipoteses": {
            "chuva": "IDF de Manaus (SGB/CPRM, 2015), blocos alternados de 10 min, igual em toda a bacia, sem redução por área",
            "perdas": "SCS, umidade antecedente II, Ia = 0,2 S; CN do TR-55 por classe do MapBiomas 2024",
            "cn_por_classe": {str(k): {"uso": v[0], "A": v[1], "B": v[2]} for k, v in CN.items()},
            "hidrograma": "unitário do SCS, retardo de 0,6 do tempo de concentração",
            "canal": "só translação (Lag), sem amortecimento por planície, reservatório ou represamento do Rio Negro",
            "escoamento_de_base": "não incluído"},
        "sub_bacias": {n: {"area_km2": round(b["area_km2"], 2), "urbanizada_pct": round(b["urbanizada_pct"], 1), "cn_A": round(b["cn"]["A"], 1), "cn_B": round(b["cn"]["B"], 1)} for n, b in bacias.items()},
        "locais": NOMES, "conferencia_python_diferenca_max_pct": round(100 * maior_diferenca, 2), "faixas": faixas, "rodadas": linhas}, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in faixas:
        print(f["tempo_de_retorno_anos"], f["pico_m3s"])
