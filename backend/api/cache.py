"""Cache em memória, com validade, para consultas a fontes externas.

Resposta boa fica guardada pelo prazo da fonte. Falha fica só por FALHA_S, para não fazer cada
visitante esperar o tempo-limite de uma fonte fora do ar, e sem esconder a volta dela por muito tempo.
Uma falha nunca é substituída por dado antigo: o campo continua aparecendo como indisponível.
"""
import copy
import functools
import time

FALHA_S = 60
_GUARDADOS = []


def com_cache(validade_s: int, deu_certo):
    def decorar(funcao):
        valores = {}
        _GUARDADOS.append(valores)

        @functools.wraps(funcao)
        def consultar(*args, **kwargs):
            chave = (args, tuple(sorted(kwargs.items())))
            agora = time.monotonic()
            item = valores.get(chave)
            if item and agora < item[0]:
                return copy.deepcopy(item[1])
            resultado = funcao(*args, **kwargs)
            valores[chave] = (agora + (validade_s if deu_certo(resultado) else FALHA_S), resultado)
            return copy.deepcopy(resultado)

        return consultar

    return decorar


def limpar_cache():
    for valores in _GUARDADOS:
        valores.clear()
