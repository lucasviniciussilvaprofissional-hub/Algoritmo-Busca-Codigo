import argparse
import sys
from typing import List, Optional

from repo_manager import RepoManager
from search_engine import ResultadoBusca, executar_busca


def imprimir_resultado(res: ResultadoBusca) -> None:
    for repo in res.repositorios:
        for arq in repo.arquivos_com_resultado:
            for oc in arq.ocorrencias:
                print(
                    f"{oc.repo_id}:{oc.caminho_relativo}:{oc.linha}:{oc.coluna}: {oc.conteudo_linha}"
                )
            print(f"Total {arq.caminho_relativo}: {len(arq.ocorrencias)}")
        print(f"Total {repo.repo_id}: {repo.total_ocorrencias}")

    print(f"Total geral: {res.total_geral}")
    print(f"Arquivos pesquisados: {res.total_arquivos_pesquisados}")
    print(f"Arquivos ignorados: {res.total_arquivos_ignorados}")
    print(f"Comparações (pré-processamento): {res.comparacoes_preprocessamento}")
    print(f"Comparações (busca): {res.comparacoes_busca}")


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="busca",
        description="Motor de busca em código-fonte de múltiplos repositórios (KMP vs Ingênuo).",
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    parser_add = subparsers.add_parser("add", help="Cadastra e clona um repositório público do GitHub.")
    parser_add.add_argument("url", help="URL pública do repositório (ex: https://github.com/pallets/flask)")

    subparsers.add_parser("list", help="Lista os repositórios cadastrados localmente.")

    parser_search = subparsers.add_parser("search", help="Busca um padrão literal nos repositórios cadastrados.")
    parser_search.add_argument("padrao", help="Cadeia de caracteres a buscar.")
    parser_search.add_argument(
        "--algorithm",
        choices=["kmp", "naive"],
        default="kmp",
        help="Algoritmo de busca: kmp ou naive (padrão: kmp).",
    )

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    manager = RepoManager()

    try:
        if args.comando == "add":
            info = manager.adicionar_repositorio(args.url)
            print(f"Repositório cadastrado: {info['id']} (commit: {info['commit']})")
            return 0

        if args.comando == "list":
            repos = manager.listar_repositorios()
            if not repos:
                print("Nenhum repositório cadastrado.")
                return 0
            for repo in repos:
                print(f"{repo['id']} | commit: {repo['commit']} | url: {repo['url']}")
            return 0

        if args.comando == "search":
            repos = manager.listar_repositorios()
            if not repos:
                print("Nenhum repositório cadastrado. Use 'busca add <url>' primeiro.", file=sys.stderr)
                return 1
            resultado = executar_busca(
                repositorios=repos,
                padrao=args.padrao,
                algoritmo=args.algorithm,
                listar_arquivos_fn=manager.listar_arquivos_versionados,
            )
            imprimir_resultado(resultado)
            return 0

    except (ValueError, RuntimeError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    return 0