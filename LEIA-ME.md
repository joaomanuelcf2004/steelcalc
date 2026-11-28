# SteelCalc — versão web

Site estático: os cálculos rodam no navegador de quem acessa (Python via Pyodide,
incluído na pasta `pyodide/`). Não há servidor, banco de dados nem envio de dados.

## Arquivos
| Arquivo | O que é |
|---|---|
| `index.html` | a página (tela inicial, ambiente de dimensionamento, relatório, histórico, gráfico) |
| `steelcalc_core.py` | núcleo de cálculo — **gerado automaticamente** do `SteelCalc_V3_5_Beta.py` (Motor, Validador, catálogo, campos) |
| `steelcalc_web.py` | ponte entre a página e o núcleo (carregar bitola, validar, calcular) |
| `pyodide/` | Python para navegador (Pyodide 0.29.5), ~12 MB |
| `ferramentas/gerar_core.py` | regenera o núcleo quando o programa desktop mudar |

## Quando mudar o cálculo no programa desktop
Na pasta do site:
```
python ferramentas/gerar_core.py "..\SteelCalc - Beta\SteelCalc_V3_5_Beta.py" steelcalc_core.py
```
Assim o site continua usando exatamente o mesmo código do programa.

## Testar no computador
Na pasta do site: `python -m http.server 8000` e abrir http://localhost:8000
(abrir o index.html com dois cliques não funciona: o navegador bloqueia o carregamento do Python).

## Verificação feita em 28/11/2026
- 510 combinações (perfis × verificações × bitolas do catálogo × 3 níveis de esforço):
  resultados e memória de cálculo do navegador idênticos aos do Python.
- As mesmas 510 combinações comparadas com o programa desktop (SteelCalc_V3_5_Beta.py): 0 diferenças (resultados, memória de cálculo, carregamento de bitolas e mensagens de erro).
