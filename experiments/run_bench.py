import csv
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from repo_manager import RepoManager
from search_engine import executar_busca


def rodar_par(repos: list[dict], padrao: str, manager: RepoManager) -> dict:
    res_kmp = executar_busca(repos, padrao, "kmp", manager.listar_arquivos_versionados)
    res_naive = executar_busca(repos, padrao, "naive", manager.listar_arquivos_versionados)

    assert res_kmp.total_geral == res_naive.total_geral, (
        f"Divergência de ocorrências para '{padrao}': "
        f"KMP={res_kmp.total_geral} vs Naive={res_naive.total_geral}"
    )

    kmp_total = res_kmp.comparacoes_preprocessamento + res_kmp.comparacoes_busca
    naive_total = res_naive.comparacoes_busca
    economia = ((naive_total - kmp_total) / naive_total * 100) if naive_total > 0 else 0.0

    return {
        "N_caracteres": res_kmp.total_caracteres_corpus,
        "arquivos": res_kmp.total_arquivos_pesquisados,
        "padrao": padrao,
        "m": len(padrao),
        "ocorrencias": res_kmp.total_geral,
        "kmp_preprocessamento": res_kmp.comparacoes_preprocessamento,
        "kmp_busca": res_kmp.comparacoes_busca,
        "kmp_total": kmp_total,
        "naive_busca": naive_total,
        "economia_pct": round(economia, 2),
    }


def gerar_graficos(resultados_n: list[dict], resultados_m: list[dict], out_dir: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nAviso: biblioteca 'matplotlib' não instalada. Tabelas salvas sem imagens PNG.")
        print("Para gerar os gráficos PNG, rode: pip install matplotlib")
        return

    # Gráfico 1: Comparações em função do tamanho do corpus N
    ns = [r["N_caracteres"] for r in resultados_n]
    kmp_n = [r["kmp_total"] for r in resultados_n]
    naive_n = [r["naive_busca"] for r in resultados_n]

    plt.figure(figsize=(8, 5))
    plt.plot(ns, naive_n, marker="o", linewidth=2, label="Ingênuo (Naive)")
    plt.plot(ns, kmp_n, marker="s", linewidth=2, label="KMP (Pré-proc. + Busca)")
    plt.title("Comparações de Caracteres vs. Tamanho do Corpus (N)")
    plt.xlabel("Tamanho do Corpus N (caracteres)")
    plt.ylabel("Número de Comparações de Caracteres")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "grafico_corpus_N.png", dpi=150)
    plt.close()

    # Gráfico 2: Comparações em função do comprimento do padrão m
    labels_m = [f"m={r['m']}\n({r['categoria']})" for r in resultados_m]
    kmp_m = [r["kmp_total"] for r in resultados_m]
    naive_m = [r["naive_busca"] for r in resultados_m]

    x = range(len(labels_m))
    largura = 0.35

    plt.figure(figsize=(9, 5))
    plt.bar([i - largura / 2 for i in x], naive_m, width=largura, label="Ingênuo (Naive)")
    plt.bar([i + largura / 2 for i in x], kmp_m, width=largura, label="KMP (Pré-proc. + Busca)")
    plt.xticks(list(x), labels_m)
    plt.title("Comparações de Caracteres vs. Comprimento e Tipo do Padrão (m)")
    plt.xlabel("Comprimento (m) e Categoria do Padrão")
    plt.ylabel("Número de Comparações de Caracteres")
    plt.grid(True, axis="y", linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "grafico_padrao_m.png", dpi=150)
    plt.close()

    print(f"Gráficos salvos em: {out_dir / 'grafico_corpus_N.png'} e {out_dir / 'grafico_padrao_m.png'}")


def main() -> None:
    manager = RepoManager()
    repos = manager.listar_repositorios()

    if len(repos) < 3:
        print("Erro: cadastre pelo menos 3 repositórios antes de rodar os experimentos.")
        sys.exit(1)

    out_dir = Path(__file__).resolve().parent

    # Experimento 1: Variando o tamanho do corpus N (1, 2 e 3 repositórios) com padrão fixo
    padrao_fixo = "import os"
    subconjuntos = [
        ("1 repo (click)", repos[:1]),
        ("2 repos (click + flask)", repos[:2]),
        ("3 repos (click + flask + requests)", repos[:3]),
    ]

    resultados_n = []
    print("=== EXPERIMENTO 1: VARIANDO TAMANHO DO CORPUS (N) ===")
    for nome_sub, sub_repos in subconjuntos:
        dados = rodar_par(sub_repos, padrao_fixo, manager)
        dados["cenario"] = nome_sub
        resultados_n.append(dados)
        print(
            f"{nome_sub} | N={dados['N_caracteres']} | Ocorrências={dados['ocorrencias']} | "
            f"KMP={dados['kmp_total']} (pre={dados['kmp_preprocessamento']}) | "
            f"Naive={dados['naive_busca']} | Redução={dados['economia_pct']}%"
        )

    # Experimento 2: Variando o comprimento m e frequência no corpus completo (3 repos)
    padroes_teste = [
        ("def ", "curto / frequente"),
        ("import os", "médio / frequente"),
        ("HTTPConnectionPool", "longo / raro"),
        ("padrao_inexistente_teste_kmp", "muito longo / ausente"),
    ]

    resultados_m = []
    print("\n=== EXPERIMENTO 2: VARIANDO COMPRIMENTO E FREQUÊNCIA DO PADRÃO (m) ===")
    for padrao, categoria in padroes_teste:
        dados = rodar_par(repos[:3], padrao, manager)
        dados["categoria"] = categoria
        resultados_m.append(dados)
        print(
            f"m={dados['m']} ({categoria}) | Ocorrências={dados['ocorrencias']} | "
            f"KMP={dados['kmp_total']} (pre={dados['kmp_preprocessamento']}) | "
            f"Naive={dados['naive_busca']} | Redução={dados['economia_pct']}%"
        )

    # Salvar CSVs para consulta e relatório
    with (out_dir / "experimento_N.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(resultados_n[0].keys()))
        writer.writeheader()
        writer.writerows(resultados_n)

    with (out_dir / "experimento_m.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(resultados_m[0].keys()))
        writer.writeheader()
        writer.writerows(resultados_m)

    gerar_graficos(resultados_n, resultados_m, out_dir)


if __name__ == "__main__":
    main()