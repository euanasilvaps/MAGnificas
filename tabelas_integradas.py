import pandas as pd

# Caminhos dos arquivos
arquivo_qualidade = r"C:\Mags\dados\Bin_refinement_stats.xlsx"
arquivo_genoma = r"C:\Mags\dados\genome_stats.tsv"
arquivo_master = r"C:\Mags\dados\master_table_168MAGs (2).tsv"
arquivo_gtdbtk = r"C:\Mags\dados\gtdbtk.bac120.summary (1).tsv"

# Leitura das tabelas
dados_qualidade = pd.read_excel(
    arquivo_qualidade,
    sheet_name="All samples"
)

dados_genoma = pd.read_csv(
    arquivo_genoma,
    sep="\t"
)

dados_master = pd.read_csv(
    arquivo_master,
    sep="\t"
)

dados_gtdbtk = pd.read_csv(
    arquivo_gtdbtk,
    sep="\t"
)

# Padronização dos identificadores
dados_qualidade = dados_qualidade.rename(
    columns={"ID": "MAG_ID"}
)

dados_genoma = dados_genoma.rename(
    columns={"genome": "MAG_ID"}
)

dados_gtdbtk = dados_gtdbtk.rename(
    columns={"user_genome": "MAG_ID"}
)

# Verificar quantidade de identificadores únicos

tabelas = {
    "Qualidade dos MAGs": dados_qualidade,
    "Estatísticas dos genomas": dados_genoma,
    "Tabela principal": dados_master,
    "Classificação GTDB-Tk": dados_gtdbtk
}

for nome, tabela in tabelas.items():
    print(f"\n{nome}")
    print("MAGs identificados:", tabela.iloc[:, 0].nunique())

ids_master = set(dados_master["MAG_ID"])
ids_qualidade = set(dados_qualidade["MAG_ID"])
ids_genoma = set(dados_genoma["MAG_ID"])
ids_gtdbtk = set(dados_gtdbtk["MAG_ID"])

print("\nComparação dos identificadores:")

print("Qualidade:", len(ids_master & ids_qualidade))
print("Genomas:", len(ids_master & ids_genoma))
print("GTDB-Tk:", len(ids_master & ids_gtdbtk))

# Integração das tabelas

integrada = pd.merge(
    dados_master,
    dados_qualidade,
    on="MAG_ID",
    how="left",
    suffixes=("_master", "_qualidade")
)

integrada = pd.merge(
    integrada,
    dados_genoma,
    on="MAG_ID",
    how="left"
)

integrada = pd.merge(
    integrada,
    dados_gtdbtk,
    on="MAG_ID",
    how="left",
    suffixes=("", "_gtdbtk")
)

# Verificar resultado

print("\nTabela integrada:")
print("Dimensões:", integrada.shape)

print("\nPrimeiras linhas:")
print(integrada.head())

print("\nMAGs únicos:", integrada["MAG_ID"].nunique())

# VALIDAÇÃO DA TABELA INTEGRADA

print("\n===== VALIDAÇÃO =====")

# Verificar identificadores duplicados
print(
    "MAGs duplicados:",
    integrada["MAG_ID"].duplicated().sum()
)

# Verificar quantidade de MAGs
print(
    "Total de MAGs:",
    integrada["MAG_ID"].nunique()
)

# Verificar valores ausentes
print("\nValores ausentes por coluna:")
print(integrada.isnull().sum())

# Verificar colunas totalmente vazias
print("\nColunas totalmente vazias:")
print(integrada.columns[integrada.isnull().all()].tolist())

# VALIDAÇÃO DA TABELA INTEGRADA

print("\n===== VALIDAÇÃO =====")

# Verificar identificadores duplicados
print(
    "MAGs duplicados:",
    integrada["MAG_ID"].duplicated().sum()
)

# Verificar quantidade de MAGs
print(
    "Total de MAGs:",
    integrada["MAG_ID"].nunique()
)

# Verificar valores ausentes
print("\nValores ausentes por coluna:")
print(integrada.isnull().sum())

# Verificar colunas totalmente vazias
print("\nColunas totalmente vazias:")
print(integrada.columns[integrada.isnull().all()].tolist())