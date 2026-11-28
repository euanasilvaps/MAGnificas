from matplotlib import pyplot as plt
import pandas as pd
import os
import argparse


#################################################################################################################
# ARGUMENTOS DE ENTRADA
# Exemplo de uso: 
#   python taxonomy.py -t gtdbtk.bac120.summary.tsv -o . -l 5
# Para ver ajuda: 
#   python taxonomy.py --help
#################################################################################################################

# 1. Cria o "recepcionista" (parser), que vai ler o que foi digitado no terminal.
#    A description aparece quando alguem roda o script com --help.
parser = argparse.ArgumentParser(description="Script para gerar um grafico de pizza integrado com quatro niveis taxonomicos")

# 2. Diz ao parser quais argumentos ele deve esperar (um add_argument por argumento).
parser.add_argument("--taxonomy", "-t", required=True, help="arquivo de saida do gtdbtk em formato tsv que contem a classificacao taxonomica; Nome padrao no gtdb: gtdbtk.bac120.summary.tsv")
parser.add_argument("--output", "-o", default = "." , help="caminho da pasta de saida. Padrao: pasta atual")
parser.add_argument("--min_pct", "-l", type=float, default=3 , help="porcentagem minima (0 a 100) para um taxon aparecer como fatia propria; taxons abaixo desse valor sao somados em 'Outros'. Padrao: 3")

# 3. Le o que foi digitado no terminal, confere os obrigatorios e guarda tudo em "args".
args = parser.parse_args()

# Pasta onde os graficos (png e eps) serao salvos
pasta_saida = args.output
# Ele cria a pasta se ela nao existir, mas se ela existir ele so continuar, nao da erro
os.makedirs(pasta_saida, exist_ok=True)

###################################################################################################################

# 1. Abre o arquivo TSV
df = pd.read_csv(args.taxonomy, sep="\t")
tax = df["classification"].str.split(";", expand=True)
print(tax.head(3))

# 2. Criar as 4 colunas limpas na tabela df
df["Filo"] = tax[1].str.replace("p__", "", regex=False).replace("", "Nao classificado").fillna("Nao classificado")
df["Ordem"] = tax[3].str.replace("o__", "", regex=False).replace("", "Nao classificado").fillna("Nao classificado")
df["Familia"] = tax[4].str.replace("f__", "", regex=False).replace("", "Nao classificado").fillna("Nao classificado")
df["Genero"] = tax[5].str.replace("g__", "", regex=False).replace("", "Nao classificado").fillna("Nao classificado")

# Salva a tabela de taxonomia (MAG_ID e genus) para usar como entrada do heatmap_funcional.py (-t)
df[["user_genome", "Genero"]].rename(columns={"user_genome": "MAG_ID", "Genero": "genus"}).to_csv(
    os.path.join(pasta_saida, "taxonomia_MAGs.tsv"), sep="\t", index=False)

# 2. Paleta de cores suaves (estilo Set3 / pastel cientifico)
cores_pastel = [
    "#8dd3c7", "#ffffb3", "#bebada", "#fb8072", "#80b1d3",
    "#fdb462", "#b3de69", "#fccde5", "#d9d9d9", "#bc80bd",
    "#ccebc5", "#ffed6f", "#a6cee3", "#b2df8a"
]
# 3. Criar a figura unica 2x2 (4 paineis)
fig, axes = plt.subplots(2, 2, figsize=(15, 11), facecolor="white")
axes = axes.flatten() 
 
# Facilita percorrer os 4 quadros (0, 1, 2, 3) no laco for

niveis = [
    ("Filo", "Filo"),
    ("Ordem", "Ordem"),
    ("Familia", "Familia"),
    ("Genero", "Genero")
]

for i, (coluna, titulo) in enumerate(niveis):
    ax = axes[i]

    # Conta e calcula a porcentagem de cada taxon
    contagem = df[coluna].value_counts()
    pct = (contagem / contagem.sum()) * 100

    # Separa quem tem >= 3%  e soma quem tem < 3% em "Outros (<3%)" (ou o minimo de porcentagem escolhida. Default = 3%)
    # "Nao classificado" sempre aparece como fatia propria, mesmo abaixo do limite
    nao_class = contagem.index == "Nao classificado"
    principais = contagem[(pct >= args.min_pct) | nao_class].sort_index()  # Ordena alfabeticamente como na imagem
    outros_soma = contagem[(pct < args.min_pct) & ~nao_class].sum()

    if outros_soma > 0:
        principais[f"Outros (<{args.min_pct}%)"] = outros_soma
# Desenha o grafico de rosca (Donut)
    wedges, texts, autotexts = ax.pie(
        principais.values,
        autopct="%1.1f%%",
        startangle=90,
        counterclock=False,
        pctdistance=1.16,
        colors=cores_pastel[:len(principais)],
        wedgeprops=dict(width=0.45, edgecolor="white", linewidth=1.2),
        textprops=dict(fontsize=9, fontweight="bold", color="#222222")
    )
# Titulo de cada subgrafico e legenda lateral limpa
    ax.set_title(titulo, fontweight="bold", fontsize=13, pad=18)
    ax.legend(
        wedges,
        principais.index,
        title=coluna,
        title_fontproperties={"weight": "bold", "size": 10},
        loc="center left",
        bbox_to_anchor=(1.08, 0.5),
        frameon=False,
        fontsize=9.5
    )
    # 4. Titulo principal no topo e salvamento em alta resolucao
fig.suptitle(
    f"Composicao Taxonomica Integrada dos {len(df)} MAGs",
    fontsize=16,
    fontweight="bold",
    y=0.98
)

plt.tight_layout(rect=[0, 0, 0.92, 0.94])
plt.savefig(os.path.join(pasta_saida,"Composicao_Taxonomica_MAGs.png"), dpi=300, bbox_inches="tight", facecolor="white")
plt.savefig(os.path.join(pasta_saida,"Composicao_Taxonomica_MAGs.eps"), format="eps", bbox_inches="tight", facecolor="white")
plt.show()
