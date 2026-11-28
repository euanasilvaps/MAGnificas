import pandas as pd
import seaborn as sns
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.lines import Line2D
import os
import argparse


#################################################################################################################
# ARGUMENTOS DE ENTRADA
# Exemplo de uso: 
#   python bubble_plot.py -q bin_refinement_stats.xlsx -o .
# Para ver ajuda: 
#   python bubble_plot.py --help
#################################################################################################################

# 1. Cria o "recepcionista" (parser), que vai ler o que foi digitado no terminal.
#    A description aparece quando alguem roda o script com --help.
parser = argparse.ArgumentParser(description="Script para gerar um bubbleplot de qualidade das MAGs")

# 2. Diz ao parser quais argumentos ele deve esperar (um add_argument por argumento).
parser.add_argument("--quality", "-q", required=True, help="arquivo em formato xlsx que contem as metricas de qualidade das MAGs (dados na primeira aba). Colunas obrigatorias: Completeness, Contamination, N_contigs, Size")
parser.add_argument("--output", "-o", default = "." , help="caminho da pasta de saida. Padrao: pasta atual")

# 3. Le o que foi digitado no terminal, confere os obrigatorios e guarda tudo em "args".
args = parser.parse_args()

# Pasta onde os graficos (png e pdf) serao salvos
pasta_saida = args.output
# Ele cria a pasta se ela nao existir, mas se ela existir ele so continuar, nao da erro
os.makedirs(pasta_saida, exist_ok=True)

###################################################################################################################

# 1. Carregando e filtrando os dados (MAGs HQ)
colunas_num = ["Completeness", "Contamination", "N_contigs", "Size"]
df = pd.read_excel(args.quality, usecols = colunas_num)

print(df.shape)


for col in colunas_num:
    df[col] = pd.to_numeric(df[col], errors= "coerce")
df["Size_Mb"] = df["Size"]/ 1e6

# Filtro de alta qualidade (Completeness > 90% e Contamination <5%)
dhq = df[(df["Completeness"] > 90) & (df["Contamination"] < 5)].copy()
number_hq = len(dhq)
print(f"Total de MAGs HQ : {number_hq}") # Numero de HQ MAGs

# 2. Estilo e paleta de cores (escala raiz quadrada)
sns.set_theme(style="whitegrid")
# Mesma sequencia de tons (coral -> rosa -> lilas -> roxo), mais saturados e com mais contraste
cores = ["#e63950", "#ff4f8b", "#f59ad0", "#9a6bff", "#5e0b7a"]
paleta = mcolors.LinearSegmentedColormap.from_list("mag_cmap", cores)
escala_cor = mcolors.PowerNorm(
    gamma=0.5,
    vmin=dhq["N_contigs"].min(),
    vmax=dhq["N_contigs"].max()
)
# 3. Criando o Bubble Plot
plt.figure(figsize=(11,6))

# Faixa de tamanho das bolhas (area em pontos^2) e limites de Size_Mb usados no mapeamento
tamanhos = (20, 200)
size_min, size_max = dhq["Size_Mb"].min(), dhq["Size_Mb"].max()

# Bolhas maiores desenhadas primeiro: as menores ficam por cima e nao somem
dhq = dhq.sort_values("Size_Mb", ascending=False)

ax = sns.scatterplot(
    data=dhq,
    x="Completeness",
    y="Contamination",
    size="Size_Mb",
    hue="N_contigs",
    sizes=tamanhos,
    size_norm=(size_min, size_max),
    palette=paleta,
    hue_norm=escala_cor,
    edgecolor="black",
    linewidth=0.4,
    alpha=0.85
)

# Linhas de referencia (HQ MAGs)
plt.axvline(x=90, linestyle="--", color="#666666", linewidth=1)
plt.axhline(y=5, linestyle="--", color="#666666", linewidth=1)

# 4. Eixos, limites e titulos (iguais ao ultimo grafico em R) ---
plt.xlim(89.5, 100.5)
plt.ylim(-0.2, 5.2)
plt.xticks([90, 92, 94, 96, 98, 100])

plt.xlabel("Completeness (%)", fontweight="bold", fontsize=12)
plt.ylabel("Contamination (%)", fontweight="bold", fontsize=12)
plt.title(
    "High-quality metagenome-assembled genomes (MAGs)",
    loc="left",
    fontweight="bold",
    fontsize=13
)

# Legenda a direita, fora da area do grafico
# Mantem a parte de cor (N_contigs) gerada pelo seaborn e refaz a de tamanho com 4 valores inteiros
handles, labels = ax.get_legend_handles_labels()
corte = labels.index("Size_Mb")
handles, labels = handles[:corte], labels[:corte]

valores_size = np.unique(np.linspace(np.ceil(size_min), np.floor(size_max), 4).round().astype(int))
handles.append(Line2D([], [], linestyle="none"))  # titulo da secao de tamanho
labels.append("Size (Mb)")
for v in valores_size:
    area = tamanhos[0] + (v - size_min) / (size_max - size_min) * (tamanhos[1] - tamanhos[0])
    handles.append(Line2D([], [], marker="o", linestyle="none", color="#888888",
                          markeredgecolor="black", markersize=np.sqrt(area)))
    labels.append(str(v))

plt.legend(handles, labels, bbox_to_anchor=(1.02, 1), loc="upper left",
           frameon=False, labelspacing=1.1)
sns.despine(left=True, bottom=True)

# 5. Salvando em alta resolucao (PNG e EPS) ---
plt.tight_layout()
plt.savefig(os.path.join(pasta_saida, "Bubble_plot_HQ_MAGs.png"), dpi=300, bbox_inches="tight", facecolor="white")
plt.savefig(os.path.join(pasta_saida, "Bubble_plot_HQ_MAGs.eps"), format="eps", bbox_inches="tight", facecolor="white")
plt.show()