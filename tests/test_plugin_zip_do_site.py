"""O ZIP que o site oferece precisa ter o código atual do plugin e abrir como o QGIS espera."""

import json
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLUGIN = RAIZ / "qgis" / "sigweb_mindu"
ZIP = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "downloads" / "sigweb_mindu.zip"


class TestZipDoSite(unittest.TestCase):
    def test_codigo_igual_ao_do_repositorio(self):
        with zipfile.ZipFile(ZIP) as z:
            no_zip = {n.split("/")[-1]: z.read(n) for n in z.namelist() if "/dados/" not in n}
        # O Windows grava com CRLF e o CI lê com LF
        atual = {a.name: a.read_bytes() for a in PLUGIN.iterdir() if a.suffix in (".py", ".txt", ".svg")}
        self.assertEqual(set(no_zip), set(atual))
        for nome, conteudo in atual.items():
            self.assertEqual(no_zip[nome].replace(b"\r\n", b"\n"), conteudo.replace(b"\r\n", b"\n"),
                             f"{nome} mudou: rode python qgis/empacotar.py")

    def test_domicilios_do_cnefe(self):
        with zipfile.ZipFile(ZIP) as z:
            pontos = json.loads(z.read("sigweb_mindu/dados/domicilios_inundacao.geojson"))
        self.assertEqual(len(pontos["features"]), 15372)


if __name__ == "__main__":
    unittest.main()
