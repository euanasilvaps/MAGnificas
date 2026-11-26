import pandas as pd

#tabela qualidade dos mags
arquivo_qualidade = r"C:\MAGS\dados\Bin_refinement_stats.xlsx"
dados_qualidade = pd.read_excel(
    arquivo_qualidade,
    sheet_name="All samples"
)

# TABELAEstatísticas dos genomas
arquivo_genoma = r"C:\Mags\dados\genome_stats.tsv"
dados_genoma = pd.read_csv(
    arquivo_genoma,
    sep="\t"
)

arquivo_master = r"C:\Mags\dados\master_table_168MAGs (2).tsv"
dados_master = pd.read_csv(
    arquivo_master,
    sep="\t"
)

arquivo_gtdbtk = r"C:\Mags\dados\gtdbtk.bac120.summary (1).tsv"
dados_gtdbtk = pd.read_csv(
    arquivo_gtdbtk,
    sep="\t"
)

def explorar_tabela(nome, tabela):
    print(f"\n===== {nome} =====")

    print("\nDimensões:")
    print(tabela.shape)

    print("\nColunas:")
    print(tabela.columns.tolist())

    print("\nInformações:")
    tabela.info()

    print("\nValores ausentes:")
    print(tabela.isnull().sum())

    print("\nLinhas duplicadas:")
    print(tabela.duplicated().sum())


#EXPLORAR TODAS AS TABELAS
tabelas = {
    "Qualidade dos MAGs": dados_qualidade,
    "Estatísticas dos genomas": dados_genoma,
    "Tabela principal": dados_master,
    "Classificação GTDB-Tk": dados_gtdbtk
}

for nome, tabela in tabelas.items():
    explorar_tabela(nome, tabela)
