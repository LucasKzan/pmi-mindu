"""HAND (altura acima da drenagem mais próxima) só com numpy, sem depender do QGIS.

Mesmo método de analysis/15_hand_anadem.py: preenchimento de depressões por fila de prioridade
(Wang e Liu, 2006), direção D8 saída do próprio preenchimento e HAND ao longo do fluxo
(Rennó et al., 2008; Nobre et al., 2011).
"""

import heapq
from collections import namedtuple

import numpy as np

# corrigido: relevo sem depressões; jusante: índice da célula seguinte (a saída aponta para si mesma);
# ordem: índices das células válidas, sempre de jusante para montante
Fluxo = namedtuple("Fluxo", "corrigido jusante ordem")

PASSO_AVISO = 20_000


def direcionar(mde, validas, avisar=None):
    """Preenche as depressões e define para onde cada célula escoa.

    `avisar(fracao)` é chamada durante o cálculo; para cancelar, basta que ela levante uma exceção.
    """
    linhas, colunas = mde.shape
    # Moldura inválida: dispensa conferir os limites da grade a cada vizinho
    largura = colunas + 2
    moldura = np.zeros((linhas + 2, largura), dtype=bool)
    moldura[1:-1, 1:-1] = validas
    alturas = np.zeros(moldura.shape)
    alturas[1:-1, 1:-1] = np.where(validas, mde, 0.0)

    # Saídas: células válidas encostadas na borda ou em célula sem dado
    cercada = np.ones(mde.shape, dtype=bool)
    for i in (0, 1, 2):
        for j in (0, 1, 2):
            cercada &= moldura[i:i + linhas, j:j + colunas]
    saidas = np.zeros(moldura.shape, dtype=bool)
    saidas[1:-1, 1:-1] = validas & ~cercada

    z = alturas.ravel().tolist()
    pendente = (moldura & ~saidas).ravel().tolist()
    borda = saidas.ravel().tolist()
    jusante = list(range(len(z)))
    vizinhos = (-largura, -1, 1, largura, -largura - 1, -largura + 1, largura - 1, largura + 1)
    fila = [(z[i], n, i) for n, i in enumerate(np.flatnonzero(saidas).tolist())]
    heapq.heapify(fila)
    contador, total = len(fila), max(int(validas.sum()), 1)
    ordem = []
    while fila:
        altura, _, i = heapq.heappop(fila)
        if avisar and len(ordem) % PASSO_AVISO == 0:
            avisar(len(ordem) / total)
        ordem.append(i)
        for d in vizinhos:
            k = i + d
            if pendente[k]:
                pendente[k] = False
                jusante[k] = i
                if z[k] < altura:
                    z[k] = altura
                contador += 1
                heapq.heappush(fila, (z[k], contador, k))
            elif borda[k] and jusante[k] == k and z[k] > altura:
                jusante[k] = i  # a borda só é saída se não houver vizinho mais baixo dentro da grade

    # Retira a moldura dos índices
    ordem = np.array(ordem, dtype=np.int64)
    destino = np.array(jusante, dtype=np.int64)[ordem]

    def sem_moldura(i):
        return (i // largura - 1) * colunas + i % largura - 1

    ordem, destino = sem_moldura(ordem), sem_moldura(destino)
    jusante = np.arange(mde.size, dtype=np.int64)
    jusante[ordem] = destino
    corrigido = np.array(z).reshape(moldura.shape)[1:-1, 1:-1]
    return Fluxo(np.where(validas, corrigido, np.nan), jusante, ordem)


def area_acumulada(fluxo, area_celula):
    """Área de contribuição de cada célula, incluindo a própria, na unidade de `area_celula`."""
    soma = np.zeros(area_celula.size)
    soma[fluxo.ordem] = area_celula.ravel()[fluxo.ordem]
    soma, jusante = soma.tolist(), fluxo.jusante.tolist()
    for i in reversed(fluxo.ordem.tolist()):
        if jusante[i] != i:
            soma[jusante[i]] += soma[i]
    return np.array(soma).reshape(area_celula.shape)


def calcular_hand(fluxo, drenagem):
    """Altura sobre a célula de drenagem para onde cada uma escoa; NaN se o fluxo não chega à drenagem."""
    z, canal, jusante = fluxo.corrigido.ravel().tolist(), drenagem.ravel().tolist(), fluxo.jusante.tolist()
    base = [float("nan")] * len(z)
    for i in fluxo.ordem.tolist():
        base[i] = z[i] if canal[i] else base[jusante[i]]
    return fluxo.corrigido - np.array(base).reshape(drenagem.shape)
