# Motor de Busca em Código-Fonte (KMP vs. Ingênuo)

**Autor:** Lucas Vinicius  
**Repositório:** https://github.com/lucasviniciussilvaprofissional-hub/Algoritmo-Busca-Codigo

Ferramenta de linha de comando (CLI) desenvolvida em Python para indexar repositórios públicos do GitHub localmente e realizar buscas literais exatas comparando o algoritmo **Knuth-Morris-Pratt (KMP)** e o algoritmo **Ingênuo (Força Bruta)**.

## Estrutura do Projeto

```text
ALGORITMO BUSCA/
├── busca.py                     # Ponto de entrada da interface de linha de comando (CLI)
├── src/
│   ├── algorithms.py            # Implementação do KMP (com tabela LPS) e do algoritmo Ingênuo
│   ├── cli.py                   # Parser de subcomandos (add, list, search) e formatação de saída
│   ├── repo_manager.py          # Clonagem via Git, registro local e listagem de arquivos versionados
│   └── search_engine.py         # Varredura de arquivos UTF-8, mapeamento de linha/coluna e métricas
├── tests/
│   ├── test_algorithms.py       # Testes unitários dos algoritmos e casos de borda
│   └── test_search.py           # Testes de integração com múltiplos repositórios, Unicode e binários
├── experiments/
│   ├── run_bench.py             # Script automatizado de benchmark e geração de gráficos
│   ├── experimento_N.csv        # Dados coletados variando o tamanho do corpus (N)
│   ├── experimento_m.csv        # Dados coletados variando o comprimento do padrão (m)
│   ├── grafico_corpus_N.png     # Gráfico de comparações vs. tamanho do corpus (N)
│   └── grafico_padrao_m.png     # Gráfico de comparações vs. comprimento do padrão (m)
├── README.md                    # Instruções de uso e reprodução
└── RELATORIO.md                 # Relatório técnico com análise assintótica e resultados
```

## Requisitos

* **Python 3.10+**
* **Git** instalado e disponível no `PATH` do sistema
* **Matplotlib** (apenas para gerar os gráficos PNG em `experiments/run_bench.py`):
  ```bash
  pip install matplotlib
  ```

## Como Usar

### 1. Cadastrar e clonar repositórios públicos do GitHub
```bash
python busca.py add [https://github.com/pallets/click](https://github.com/pallets/click)
python busca.py add [https://github.com/pallets/flask](https://github.com/pallets/flask)
python busca.py add [https://github.com/psf/requests](https://github.com/psf/requests)
```

### 2. Listar repositórios cadastrados
```bash
python busca.py list
```

### 3. Buscar um padrão literal nos repositórios
Usando **KMP** (padrão):
```bash
python busca.py search "import os" --algorithm kmp
```

Usando o algoritmo **Ingênuo**:
```bash
python busca.py search "import os" --algorithm naive
```

Formato de saída de cada ocorrência encontrada:
```text
<repositório>:<caminho_relativo>:<linha>:<coluna>: <conteúdo_da_linha>
```
Ao final, são exibidos os totais por arquivo, por repositório, o total geral, o número de arquivos pesquisados/ignorados e a contagem de comparações de caracteres (separando pré-processamento e busca).

## Executar Testes Automatizados

```bash
python -m unittest discover -s tests -v
```

## Reproduzir os Experimentos

Com os 3 repositórios cadastrados, execute:
```bash
python experiments/run_bench.py
```
O script valida que ambos os algoritmos encontram exatamente as mesmas ocorrências e salva os arquivos `.csv` e `.png` dentro de `experiments/`.

## Relatório Técnico

A análise teórica de complexidade assintótica, a metodologia experimental e a discussão detalhada dos resultados estão disponíveis em [`RELATORIO.md`](RELATORIO.md).