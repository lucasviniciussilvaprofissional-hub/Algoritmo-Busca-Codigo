from typing import List, Tuple


def validar_padrao(padrao: str) -> None:
    """Valida o padrão conforme o contrato da busca."""
    if not padrao:
        raise ValueError("O padrão de busca não pode ser vazio.")
    if "\n" in padrao or "\r" in padrao:
        raise ValueError("O padrão de busca não pode conter quebras de linha.")


def calcular_lps(padrao: str) -> Tuple[List[int], int]:
    """
    Calcula a tabela de prefixos (Longest Prefix Suffix - LPS) para o KMP.
    Retorna (tabela_lps, comparacoes_caracteres).
    """
    validar_padrao(padrao)
    m = len(padrao)
    lps = [0] * m
    comparacoes = 0

    comprimento = 0
    i = 1

    while i < m:
        comparacoes += 1
        if padrao[i] == padrao[comprimento]:
            comprimento += 1
            lps[i] = comprimento
            i += 1
        else:
            if comprimento != 0:
                comprimento = lps[comprimento - 1]
            else:
                lps[i] = 0
                i += 1

    return lps, comparacoes


def buscar_kmp(texto: str, padrao: str, lps: List[int]) -> Tuple[List[int], int]:
    """
    Executa a busca KMP em um texto usando a tabela LPS pré-calculada.
    Retorna (lista_indices_base_0, comparacoes_caracteres_na_busca).
    """
    validar_padrao(padrao)
    n = len(texto)
    m = len(padrao)
    ocorrencias: List[int] = []
    comparacoes = 0

    if m > n:
        return ocorrencias, comparacoes

    i = 0
    j = 0

    while i < n:
        comparacoes += 1
        if texto[i] == padrao[j]:
            i += 1
            j += 1

            if j == m:
                ocorrencias.append(i - j)
                j = lps[j - 1]
        else:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return ocorrencias, comparacoes


def buscar_ingenuo(texto: str, padrao: str) -> Tuple[List[int], int]:
    """
    Executa a busca ingênua testando todos os alinhamentos possíveis.
    Retorna (lista_indices_base_0, comparacoes_caracteres).
    """
    validar_padrao(padrao)
    n = len(texto)
    m = len(padrao)
    ocorrencias: List[int] = []
    comparacoes = 0

    if m > n:
        return ocorrencias, comparacoes

    for i in range(n - m + 1):
        j = 0
        while j < m:
            comparacoes += 1
            if texto[i + j] != padrao[j]:
                break
            j += 1

        if j == m:
            ocorrencias.append(i)

    return ocorrencias, comparacoes