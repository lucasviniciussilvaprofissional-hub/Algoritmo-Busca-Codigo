# Relatório Técnico: Análise Comparativa entre os Algoritmos KMP e Ingênuo em Busca Literal de Código-Fonte

**Integrante:** Lucas Vinicius  
**Repositório GitHub:** https://github.com/lucasviniciussilvaprofissional-hub/Algoritmo-Busca-Codigo

---

## 1. Introdução e Objetivo

Este relatório apresenta o desenvolvimento, a validação e a análise experimental de um motor de busca literal em código-fonte de múltiplos repositórios Git. O objetivo central é comparar empiricamente e teoricamente o desempenho do algoritmo **Knuth-Morris-Pratt (KMP)** frente ao algoritmo **Ingênuo (Força Bruta)** medindo o número exato de comparações de caracteres em código-fonte real.

---

## 2. Metodologia e Corpus Experimental

### 2.1 Repositórios Utilizados
Para compor o corpus de teste, foram clonados localmente três repositórios públicos consolidados em Python, fixados nos seguintes commits para reprodutibilidade:

| Repositório | URL | Hash do Commit |
| :--- | :--- | :--- |
| `pallets/click` | `https://github.com/pallets/click` | `08b803cf32ceb2ae6a772c62d5da42757a897d44` |
| `pallets/flask` | `https://github.com/pallets/flask` | `49943b5a94413a530761350f04e896f76e8d620e` |
| `psf/requests` | `https://github.com/psf/requests` | `76dfda3dbbe33933fa68700320ad889a3b97aa6a` |

### 2.2 Regras de Varredura e Métricas
* **Arquivos considerados:** Apenas arquivos rastreados pelo Git (`git ls-files`), ignorando o diretório `.git`, links simbólicos e arquivos binários ou inválidos em UTF-8 estrito (`532` arquivos textuais pesquisados e `13` arquivos binários/não-UTF-8 ignorados no corpus completo).
* **Indexação Unicode:** Todas as posições de linha e coluna (base 1) são calculadas sobre caracteres Unicode decodificados (`str` em Python), garantindo precisão mesmo na presença de acentos e símbolos.
* **Contagem de comparações:** Cada igualdade ou desigualdade avaliada entre dois caracteres (`texto[i] == padrao[j]` ou `padrao[i] == padrao[len_lps]`) incrementa exatamente 1 unidade no contador. No KMP, o pré-processamento da tabela LPS é calculado uma única vez por consulta e contabilizado separadamente da fase de busca.

---

## 3. Análise Teórica de Complexidade Assintótica

Seja $N$ o número total de caracteres do corpus textual pesquisado e $m$ o comprimento do padrão buscado ($m \ge 1$):

| Algoritmo | Pré-processamento (Tempo) | Busca (Melhor / Caso Médio) | Busca (Pior Caso) | Espaço Auxiliar |
| :--- | :---: | :---: | :---: | :---: |
| **Ingênuo (Naive)** | $\Theta(1)$ | $\Theta(N)$ | $\Theta(N \cdot m)$ | $\Theta(1)$ |
| **KMP** | $\Theta(m)$ | $\Theta(N)$ | $\Theta(N + m)$ | $\Theta(m)$ |

* **Algoritmo Ingênuo:** Testa cada alinhamento inicial $s \in [0, n - m]$ de uma linha de tamanho $n$. Quando ocorre uma falha após $k$ caracteres coincidentes, o ponteiro do texto retrocede para $s + 1$, reavaliando caracteres já lidos. Em textos altamente repetitivos (ex.: texto `"AAAA...AB"` e padrão `"AAA...AB"`), realiza $(n - m + 1) \cdot m = \Theta(N \cdot m)$ comparações.
* **Algoritmo KMP:** Constrói em $\Theta(m)$ o vetor **LPS** (*Longest Proper Prefix which is also Suffix*), que armazena, para cada posição $j$, o comprimento do maior prefixo próprio de `padrao[0..j]` que também é sufixo de `padrao[0..j]`. Durante a busca, o índice $i$ do texto **nunca retrocede**: a cada comparação, ou $i$ avança ($i \leftarrow i + 1$) ou $j$ recua via `lps[j - 1]`, limitando o total de comparações a no máximo $2N$ na busca e $2m$ no pré-processamento, garantindo complexidade linear $\Theta(N + m)$ no pior caso.

---

## 4. Resultados Experimentais

Em todos os cenários avaliados, **KMP e Ingênuo encontraram exatamente o mesmo conjunto de ocorrências**, confirmando a corretude funcional de ambas as implementações.

### 4.1 Experimento 1: Variação do Tamanho do Corpus ($N$)
Mantendo o padrão fixo `"import os"` ($m = 9$, pré-processamento KMP = $8$ comparações) e expandindo progressivamente o corpus de 1 para 3 repositórios:

| Cenário | Tamanho $N$ (chars) | Ocorrências | KMP (Pré-proc.) | KMP (Busca) | KMP (Total) | Ingênuo (Busca) | Redução KMP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 repo (`click`) | 1.604.787 | 29 | 8 | 1.657.995 | 1.658.003 | 1.663.885 | +0,35% |
| 2 repos (`click + flask`) | 3.088.407 | 51 | 8 | 3.190.633 | 3.190.641 | 3.203.752 | +0,41% |
| 3 repos (`click + flask + requests`) | 4.655.144 | 59 | 8 | 4.783.096 | 4.783.104 | 4.798.440 | +0,32% |

![Comparações vs. Tamanho do Corpus N](experiments/grafico_corpus_N.png)

### 4.2 Experimento 2: Variação do Comprimento ($m$) e Frequência do Padrão
Utilizando o corpus completo dos 3 repositórios ($N = 4.655.144$ caracteres em $532$ arquivos):

| Padrão | Categoria | $m$ | Ocorrências | KMP (Pré-proc.) | KMP (Busca) | KMP (Total) | Ingênuo (Busca) | Redução KMP |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `"def "` | curto / frequente | 4 | 4.638 | 3 | 4.735.951 | 4.735.954 | 4.766.871 | +0,65% |
| `"import os"` | médio / frequente | 9 | 59 | 8 | 4.783.096 | 4.783.104 | 4.798.440 | +0,32% |
| `"HTTPConnectionPool"` | longo / raro | 18 | 6 | 17 | 4.657.664 | 4.657.681 | 4.650.779 | -0,15% |
| `"padrao_inexistente_teste_kmp"` | muito longo / ausente | 28 | 0 | 27 | 4.739.342 | 4.739.369 | 4.741.062 | +0,04% |

![Comparações vs. Comprimento do Padrão m](experiments/grafico_padrao_m.png)

---

## 5. Discussão e Análise Crítica

1. **Crescimento Linear com $N$:** No Experimento 1, ambos os algoritmos apresentam crescimento estritamente linear em relação ao tamanho do corpus $N$, realizando aproximadamente $1,03$ comparações por caractere do texto. O custo de pré-processamento do KMP ($8$ comparações) torna-se desprezível frente a milhões de comparações de busca.
2. **Comportamento em Código-Fonte Real (Alfabeto Rico):** Diferentemente de sequências binárias ou genômicas (alfabeto pequeno), código-fonte em Python possui dezenas de caracteres distintos (letras, dígitos, espaços e pontuação). Por isso, na maioria das posições de alinhamento, a falha ocorre logo no **primeiro caractere** (`j = 0`), fazendo com que o algoritmo Ingênuo avance imediatamente sem retrocesso expressivo.
3. **Por que o KMP venceu nos padrões frequentes e perdeu por 0,15% em `"HTTPConnectionPool"`:**
   * Em padrões curtos e muito frequentes como `"def "` ($4.638$ ocorrências), há muitos prefixos parciais no código (como palavras iniciadas em `d`, `de` ou `def` em identificadores como `default`), permitindo que o KMP evite recomparações repetidas e economize $30.917$ comparações ($0,65\%$).
   * Já em `"HTTPConnectionPool"` ($m = 18$, raro), quando ocorre uma coincidência parcial seguida de falha em `j > 0` com `lps[j - 1] = 0`, o KMP recua `j` para `0` e **reavalia o mesmo caractere `texto[i]` contra `padrao[0]`**, enquanto o algoritmo Ingênuo descarta o alinhamento e avança diretamente para `s + 1`. Em padrões longos sem auto-sobreposição de prefixos, essa rechecagem pontual gera uma diferença residual de $-0,15\%$.
4. **Garantia de Pior Caso:** Apesar do desempenho próximo no caso médio em código natural, apenas o KMP oferece garantia assintótica $\Theta(N + m)$ contra entradas adversariais ou arquivos altamente repetitivos (como longas sequências de espaços, separadores ou comentários repetidos), tornando-o a escolha mais robusta para motores de busca em produção.

---

## 6. Validação Automatizada

A suíte de testes unitários e de integração (`tests/test_algorithms.py` e `tests/test_search.py`) executa 8 cenários automatizados cobrindo texto vazio, rejeição de padrão vazio ou multilinhas, padrão maior que o texto, ocorrências sobrepostas (`"ABA"` em `"ABABABA"`), sensibilidade a maiúsculas/minúsculas, acentuação UTF-8, múltiplos repositórios e descarte seguro de arquivos binários. Todos os testes foram aprovados com sucesso.