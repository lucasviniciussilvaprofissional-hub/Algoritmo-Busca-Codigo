import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from algorithms import buscar_ingenuo, buscar_kmp, calcular_lps


class TestAlgoritmosBusca(unittest.TestCase):
    def verificar_ambos(self, texto: str, padrao: str, esperado: list[int]) -> tuple[int, int, int]:
        lps, comp_pre = calcular_lps(padrao)
        ocorr_kmp, comp_kmp = buscar_kmp(texto, padrao, lps)
        ocorr_ing, comp_ing = buscar_ingenuo(texto, padrao)

        self.assertEqual(ocorr_kmp, esperado)
        self.assertEqual(ocorr_ing, esperado)
        self.assertEqual(ocorr_kmp, ocorr_ing)
        return comp_pre, comp_kmp, comp_ing

    def test_texto_vazio_e_padrao_maior(self):
        self.verificar_ambos("", "abc", [])
        self.verificar_ambos("ab", "abc", [])

    def test_padrao_invalido(self):
        with self.assertRaises(ValueError):
            calcular_lps("")
        with self.assertRaises(ValueError):
            buscar_ingenuo("abc", "")
        with self.assertRaises(ValueError):
            calcular_lps("linha1\nlinha2")

    def test_padrao_igual_e_um_caractere(self):
        self.verificar_ambos("def main():", "def main():", [0])
        self.verificar_ambos("banana", "a", [1, 3, 5])

    def test_ocorrencias_sobrepostas(self):
        comp_pre, comp_kmp, comp_ing = self.verificar_ambos("ABABABA", "ABA", [0, 2, 4])
        self.assertEqual(comp_pre, 2)
        self.assertEqual(comp_kmp, 7)
        self.assertEqual(comp_ing, 11)

    def test_prefixos_sufixos_repetidos(self):
        self.verificar_ambos("ABABDABACDABABCABAB", "ABABCABAB", [10])
        self.verificar_ambos("AAAAA", "AAA", [0, 1, 2])

    def test_padrao_ausente_e_diferenca_caixa(self):
        self.verificar_ambos("import os", "sys", [])
        self.verificar_ambos("Import os", "import", [])

    def test_espacos_pontuacao_e_acentos(self):
        texto = "função_teste('ação!') + função_teste('ação!')"
        self.verificar_ambos(texto, "função_teste('ação!')", [0, 24])


if __name__ == "__main__":
    unittest.main()