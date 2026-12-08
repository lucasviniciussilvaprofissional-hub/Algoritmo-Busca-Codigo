from bisect import bisect_right
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from algorithms import buscar_ingenuo, buscar_kmp, calcular_lps, validar_padrao


@dataclass
class Ocorrencia:
    repo_id: str
    caminho_relativo: str
    linha: int
    coluna: int
    conteudo_linha: str


@dataclass
class ResultadoArquivo:
    caminho_relativo: str
    ocorrencias: List[Ocorrencia] = field(default_factory=list)


@dataclass
class ResultadoRepositorio:
    repo_id: str
    total_ocorrencias: int = 0
    arquivos_com_resultado: List[ResultadoArquivo] = field(default_factory=list)
    arquivos_pesquisados: int = 0
    arquivos_ignorados: int = 0


@dataclass
class ResultadoBusca:
    padrao: str
    algoritmo: str
    repositorios: List[ResultadoRepositorio] = field(default_factory=list)
    total_geral: int = 0
    total_arquivos_pesquisados: int = 0
    total_arquivos_ignorados: int = 0
    comparacoes_preprocessamento: int = 0
    comparacoes_busca: int = 0
    total_caracteres_corpus: int = 0


def ler_arquivo_textual(caminho: Path) -> Optional[str]:
    """
    Lê um arquivo regular em UTF-8 estrito.
    Retorna None para links simbólicos, arquivos binários ou falha de decodificação.
    """
    try:
        if caminho.is_symlink() or not caminho.is_file():
            return None
        dados = caminho.read_bytes()
        if b"\x00" in dados:
            return None
        return dados.decode("utf-8", errors="strict")
    except (UnicodeDecodeError, OSError):
        return None


def _indexar_linhas(texto: str) -> Tuple[List[int], List[str]]:
    """Mapeia os índices de início de cada linha e o texto limpo de cada linha."""
    linhas_brutas = texto.split("\n")
    inicios: List[int] = []
    linhas_limpas: List[str] = []
    pos = 0

    for bruto in linhas_brutas:
        inicios.append(pos)
        linhas_limpas.append(bruto[:-1] if bruto.endswith("\r") else bruto)
        pos += len(bruto) + 1

    return inicios, linhas_limpas


def _converter_posicoes(
    texto: str,
    indices: List[int],
    repo_id: str,
    caminho_relativo: str,
) -> List[Ocorrencia]:
    """Converte índices base 0 em (linha, coluna) base 1 em caracteres Unicode."""
    if not indices:
        return []

    inicios, linhas_limpas = _indexar_linhas(texto)
    ocorrencias: List[Ocorrencia] = []

    for idx in indices:
        idx_linha = bisect_right(inicios, idx) - 1
        linha_num = idx_linha + 1
        coluna_num = (idx - inicios[idx_linha]) + 1
        ocorrencias.append(
            Ocorrencia(
                repo_id=repo_id,
                caminho_relativo=caminho_relativo,
                linha=linha_num,
                coluna=coluna_num,
                conteudo_linha=linhas_limpas[idx_linha],
            )
        )

    return ocorrencias


def executar_busca(
    repositorios: List[dict],
    padrao: str,
    algoritmo: str,
    listar_arquivos_fn: Callable[[Path], List[str]],
) -> ResultadoBusca:
    """
    Executa a busca sobre todos os repositórios informados.
    Para KMP, calcula a tabela LPS uma única vez antes de varrer os arquivos.
    """
    validar_padrao(padrao)
    alg = algoritmo.lower()
    if alg not in ("kmp", "naive"):
        raise ValueError(f"Algoritmo inválido: '{algoritmo}'. Use 'kmp' ou 'naive'.")

    if alg == "kmp":
        lps, comp_pre = calcular_lps(padrao)
    else:
        lps, comp_pre = None, 0

    resultado = ResultadoBusca(
        padrao=padrao,
        algoritmo=alg,
        comparacoes_preprocessamento=comp_pre,
    )

    for repo in repositorios:
        repo_id = repo["id"]
        repo_path = Path(repo["local_path"])
        res_repo = ResultadoRepositorio(repo_id=repo_id)

        try:
            arquivos_rel = listar_arquivos_fn(repo_path)
        except RuntimeError:
            resultado.repositorios.append(res_repo)
            continue

        for rel in arquivos_rel:
            caminho_abs = repo_path / rel
            conteudo = ler_arquivo_textual(caminho_abs)

            if conteudo is None:
                res_repo.arquivos_ignorados += 1
                continue

            res_repo.arquivos_pesquisados += 1
            resultado.total_caracteres_corpus += len(conteudo)

            if alg == "kmp" and lps is not None:
                indices, comp_arq = buscar_kmp(conteudo, padrao, lps)
            else:
                indices, comp_arq = buscar_ingenuo(conteudo, padrao)

            resultado.comparacoes_busca += comp_arq

            if indices:
                ocorrencias = _converter_posicoes(conteudo, indices, repo_id, rel)
                res_repo.arquivos_com_resultado.append(
                    ResultadoArquivo(caminho_relativo=rel, ocorrencias=ocorrencias)
                )
                res_repo.total_ocorrencias += len(ocorrencias)

        resultado.repositorios.append(res_repo)
        resultado.total_geral += res_repo.total_ocorrencias
        resultado.total_arquivos_pesquisados += res_repo.arquivos_pesquisados
        resultado.total_arquivos_ignorados += res_repo.arquivos_ignorados

    return resultado