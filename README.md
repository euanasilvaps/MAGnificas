# Bem-vinda ao MAGnificas 👋
![Versão](https://img.shields.io/badge/version-0.1.0-blue.svg?cacheSeconds=2592000)

> Scripts em Python para gerar figuras de qualidade e heatmaps de KOs de interesse a partir de uma master table de MAGs

### 🏠 [Página do projeto](https://github.com/euanasilvaps/MAGnificas/tree/main)

## Sobre o projeto

O MAGnificas reúne scripts para visualizar genomas montados a partir de metagenomas (MAGs, *metagenome-assembled genomes*). Ele foi desenvolvido no projeto prático do PyLadies 2026-2, com MAGs de biofilmes de painéis fotovoltaicos, mas pode ser usado com qualquer conjunto de MAGs que tenha os arquivos de entrada no formato descrito abaixo.

O projeto faz duas coisas:

- **Bubble plot de qualidade:** mostra a completude e a contaminação das MAGs de alta qualidade, com o tamanho do genoma e o número de contigs de cada uma.
- **Heatmaps funcionais:** mostram a presença/ausência e o número de cópias de uma lista de KOs de interesse (KEGG Orthology), por MAG e por gênero.

O MAGnificas **começa de tabelas já prontas** (veja [Dados de entrada](#dados-de-entrada)). Ele não roda o binning, a classificação taxonômica nem a anotação funcional.

## Requisitos e instalação

- Python 3.10 ou superior
- Pacotes: pandas, seaborn, matplotlib, numpy e openpyxl

```sh
pip install pandas seaborn matplotlib numpy openpyxl
```

Para baixar o repositório:

```sh
git clone https://github.com/euanasilvaps/MAGnificas.git
cd MAGnificas
```

## Estrutura do repositório

```
MAGnificas/
├── README.md
└── scripts/
    ├── bubble_plot.py          # bubble plot de qualidade das MAGs
    └── heatmap_funcional.py    # heatmaps de KOs de interesse
```

## Dados de entrada

### 1. Tabela de qualidade das MAGs (para o `bubble_plot.py`)

Arquivo Excel (`.xlsx`) com uma aba chamada exatamente **`All samples`**, com uma linha por MAG (ou bin). O script lê as **12 primeiras colunas** da aba. As colunas obrigatórias são:

| Coluna | Conteúdo | Unidade |
|---|---|---|
| `Completeness` | completude estimada | % |
| `Contamination` | contaminação estimada | % |
| `N_contigs` | número de contigs da MAG | contagem |
| `Size` | tamanho do genoma | pares de base (pb) |

Os nomes precisam ser **idênticos**, com as mesmas letras maiúsculas e minúsculas. Outras colunas podem existir e são ignoradas.

O script seleciona sozinho as MAGs de **alta qualidade**, pelo critério MIMAG (Bowers et al., 2017): **completude > 90% e contaminação < 5%**.

### 2. Anotação funcional do DRAM (para o `heatmap_funcional.py`)

O arquivo `annotations.tsv` gerado pelo **DRAM** (`DRAM.py annotate`), separado por tabulação. O script usa duas colunas:

| Coluna | Conteúdo |
|---|---|
| `fasta` | identificador da MAG (o nome do arquivo FASTA, sem a extensão) |
| `ko_id` | KO atribuído a cada gene (por exemplo, `K02014`) |

### 3. Tabela de taxonomia (para o `heatmap_funcional.py`)

Arquivo `.tsv`, separado por tabulação, com as colunas:

| Coluna | Conteúdo |
|---|---|
| `MAG_ID` | identificador da MAG |
| `genus` | gênero da MAG (por exemplo, a partir da classificação do GTDB-Tk) |

> ⚠️ **Os identificadores precisam ser iguais entre os arquivos.** O valor da coluna `fasta` do DRAM precisa ser o mesmo da coluna `MAG_ID` da taxonomia (por exemplo, `MAG_15` nos dois). O `heatmap_funcional.py` confere isso e avisa quais IDs não batem.

### Como as tabelas de entrada foram montadas no projeto original

As tabelas usadas no desenvolvimento foram preparadas antes do MAGnificas, em parte manualmente:

1. As estatísticas de cada bin vieram do **metaWRAP** (`bin_refinement`, arquivo `metawrap_70_10_bins.stats` de cada amostra) e foram reunidas numa única aba (`All samples`).
2. O número de contigs de cada bin foi contado a partir do FASTA (número de linhas que começam com `>`), já que o metaWRAP não informa esse valor.
3. Cada MAG recebeu um identificador único (`MAG_1`, `MAG_2`, ...) **manualmente**, com as de alta qualidade numeradas primeiro. Os arquivos FASTA foram renomeados com esses IDs antes de rodar o GTDB-Tk e o DRAM.
4. O gênero de cada MAG veio do resumo do **GTDB-Tk** (`gtdbtk.bac120.summary.tsv`).

**Recomendação:** como a montagem é manual, antes de usar as tabelas confira se não há uma mesma combinação de amostra + bin repetida e se cada ID aparece uma única vez.

## Uso

Rode os comandos a partir da pasta `MAGnificas`. Para ver a ajuda de cada script, use `--help`.

### Bubble plot de qualidade

```sh
python scripts/bubble_plot.py -q tabela_qualidade.xlsx -o resultados
```

| Argumento | Obrigatório | Descrição |
|---|---|---|
| `-q`, `--quality` | sim | tabela de qualidade em `.xlsx` (veja [Dados de entrada](#1-tabela-de-qualidade-das-mags-para-o-bubble_plotpy)) |
| `-o`, `--output` | não | pasta de saída (padrão: pasta atual). É criada se não existir |

**Saídas:** `Bubble_plot_HQ_MAGs.png` (300 dpi) e `Bubble_plot_HQ_MAGs.eps`.

No gráfico, o eixo x é a completude e o eixo y é a contaminação. O tamanho de cada bolha representa o tamanho do genoma (Mb) e a cor representa o número de contigs. As linhas tracejadas marcam os limites de alta qualidade (90% e 5%).

### Heatmaps funcionais

```sh
python scripts/heatmap_funcional.py -a annotations.tsv -t taxonomia.tsv -o resultados
```

| Argumento | Obrigatório | Descrição |
|---|---|---|
| `-a`, `--annotations` | sim | `annotations.tsv` do DRAM |
| `-t`, `--taxonomy` | sim | tabela com as colunas `MAG_ID` e `genus` |
| `-o`, `--output` | não | pasta de saída (padrão: pasta atual) |

**Saídas** (cada uma em `.png` e `.pdf`):

| Arquivo | Conteúdo |
|---|---|
| `heatmap_genero` | média do número de cópias de cada KO, por gênero |
| `heatmap_completo` | número de cópias de cada KO, por MAG |
| `heatmap_agregado_PA` | presença/ausência de cada KO, por gênero |
| `heatmap_completo_PA` | presença/ausência de cada KO, por MAG |

#### Como mudar os KOs de interesse

Os KOs analisados e as categorias a que pertencem estão definidos no dicionário `ko_list`, no começo do `heatmap_funcional.py` (seção "PASSO 0 - DICIONARIO CATEGORIAS").

Se quiser analisar a sua própria lista de KOs, abra o script e substitua o `ko_list` pelo seu próprio dicionário, mantendo o mesmo nome (`ko_list`) e a mesma estrutura: cada chave é o nome de uma categoria, e dentro dela vão os pares `"KO": "nome do gene"`. Por exemplo:

```python
ko_list = {
    "Transporte_Fe": {
        "K04758": "feoA",
        "K04759": "feoB",
    },
    "Biofilme_EPS": {
        "K11935": "pgaA",
    },
}
```

Você pode criar quantas categorias e KOs quiser. As categorias definem como os KOs são agrupados nos heatmaps, e o nome do gene aparece como rótulo. KOs da lista que não aparecem em nenhuma MAG são removidos automaticamente dos heatmaps.

## Limitações conhecidas

- O `bubble_plot.py` exige uma aba chamada `All samples` e lê só as 12 primeiras colunas dela.
- Os limites dos eixos do bubble plot são fixos (completude de 90% a 100% e contaminação de 0% a 5%), porque o gráfico mostra apenas as MAGs de alta qualidade.
- A lista de KOs de interesse fica dentro do código, e não num arquivo separado.

## Autoras

👤 **Viviane Jotta**

* GitHub: [@jottaviviane](https://github.com/jottaviviane)

👤 **Ana Beatriz Pereira**

👤 **Ana Flávia**

* GitHub: [@flaviaanasjdr-ai](https://github.com/flaviaanasjdr-ai)

* GitHub do projeto: [@euanasilvaps](https://github.com/euanasilvaps)

## Mostre seu apoio

Dê uma ⭐️ se este projeto te ajudou!


***
_Este README foi gerado com ❤️ pelo [readme-md-generator](https://github.com/kefranabg/readme-md-generator)_
