#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cache das fontes externas: reaproveita o que deu certo e não esconde falhas por muito tempo."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "backend", "api"))

import cache


class TestCache(unittest.TestCase):
    def setUp(self):
        self.agora = 1000.0
        relogio = mock.patch.object(cache.time, "monotonic", lambda: self.agora)
        relogio.start()
        self.addCleanup(relogio.stop)
        self.respostas = []
        self.chamadas = 0

        def fonte():
            self.chamadas += 1
            return dict(self.respostas.pop(0))

        self.consultar = cache.com_cache(600, lambda r: r["online"])(fonte)

    def test_resposta_boa_vale_pelo_prazo(self):
        self.respostas = [{"online": True, "v": 1}, {"online": True, "v": 2}]
        self.assertEqual(self.consultar()["v"], 1)
        self.agora += 599
        self.assertEqual(self.consultar()["v"], 1)
        self.agora += 2
        self.assertEqual(self.consultar()["v"], 2)
        self.assertEqual(self.chamadas, 2)

    def test_falha_vale_pouco_e_nao_devolve_dado_antigo(self):
        self.respostas = [{"online": True, "v": 1}, {"online": False, "v": None}, {"online": True, "v": 3}]
        self.consultar()
        self.agora += 601
        self.assertIsNone(self.consultar()["v"])  # venceu e a fonte falhou: indisponível, não o valor velho
        self.agora += cache.FALHA_S + 1
        self.assertEqual(self.consultar()["v"], 3)

    def test_quem_recebe_nao_altera_o_que_esta_guardado(self):
        self.respostas = [{"online": True, "v": 1}]
        self.consultar()["v"] = 99
        self.assertEqual(self.consultar()["v"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)