import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from search_engine import executar_busca


class TestMotorBuscaIntegracao(unittest.TestCase):
    def test_multiplos_repositorios_unicode_e_arquivos_ignorados(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo1 = base / "org_demo"
            repo2 = base / "org_vazio"
            repo1.mkdir()
            repo2.mkdir()

            (repo1 / "exemplo.txt").write_text("ABABABA\nsegunda linha\n", encoding="utf-8")
            (repo1 / "acento.py").write_text("# café\nvalor = 'ABA'\n", encoding="utf-8")
            (repo1 / "binario.dat").write_bytes(b"\x00\x01ABA\xff\xfe")
            (repo2 / "outro.txt").write_text("nenhum padrao aqui\n", encoding="utf-8")

            repos = [
                {"id": "org/demo", "local_path": str(repo1)},
                {"id": "org/vazio", "local_path": str(repo2)},
            ]

            arquivos_por_repo = {
                str(repo1): ["exemplo.txt", "acento.py", "binario.dat"],
                str(repo2): ["outro.txt"],
            }

            res_kmp = executar_busca(repos, "ABA", "kmp", lambda p: arquivos_por_repo[str(p)])
            res_naive = executar_busca(repos, "ABA", "naive", lambda p: arquivos_por_repo[str(p)])

            self.assertEqual(res_kmp.total_geral, 4)
            self.assertEqual(res_naive.total_geral, 4)
            self.assertEqual(res_kmp.total_arquivos_pesquisados, 3)
            self.assertEqual(res_kmp.total_arquivos_ignorados, 1)

            r1 = res_kmp.repositorios[0]
            self.assertEqual(r1.total_ocorrencias, 4)
            oc_ex = r1.arquivos_com_resultado[0].ocorrencias
            self.assertEqual([(o.linha, o.coluna) for o in oc_ex], [(1, 1), (1, 3), (1, 5)])

            oc_ac = r1.arquivos_com_resultado[1].ocorrencias
            self.assertEqual([(o.linha, o.coluna) for o in oc_ac], [(2, 10)])

            r2 = res_kmp.repositorios[1]
            self.assertEqual(r2.total_ocorrencias, 0)


if __name__ == "__main__":
    unittest.main()