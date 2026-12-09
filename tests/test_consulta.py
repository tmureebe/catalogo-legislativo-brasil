import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from validar import ROOT


class Consulta(unittest.TestCase):
    def test_busca_filtros_e_links(self):
        motor = shutil.which("node") or shutil.which("gjs")
        self.assertTrue(motor, "Instale Node.js ou GJS para testar a consulta.")
        with tempfile.TemporaryDirectory() as pasta:
            programa = Path(pasta) / "teste.js"
            programa.write_text("\n".join((ROOT / p).read_text(encoding="utf8")
                                          for p in ["site/consulta.js", "tests/consulta.js"]), encoding="utf8")
            subprocess.run([motor, str(programa)], check=True)

