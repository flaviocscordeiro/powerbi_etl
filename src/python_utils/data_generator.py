import os
import pandas as pd
import random
from faker import Faker
import textwrap

# Configurações do Projeto
NOME_PROJETO = "Retail-Analytics-ETL-Optimization"
AUTOR = "Flávio Cordeiro"
LINKEDIN = "https://www.linkedin.com/in/flaviocscordeiro/"  

# Inicializa Faker
fake = Faker('pt_BR')

def criar_estrutura_pastas():
    pastas = [
        "data/raw",          # Dados brutos (o CSV gerado)
        "data/processed",    # Onde ficariam dados tratados (conceitual)
        "docs/images",       # Para você colocar prints do dashboard depois
        "src/m_scripts",     # Códigos da Linguagem M extraídos para versionamento
        "src/python_utils"   # Scripts auxiliares
    ]
    for pasta in pastas:
        os.makedirs(pasta, exist_ok=True)
    print(f"[OK] Estrutura de pastas criada.")

def gerar_dataset_bruto():
    print(f"[...] Gerando dataset volumoso simulado...")
    num_registros = 50000  # Tamanho da amostra
    
    produtos = [
        {"id": "P001", "nome": "Notebook Dell G15", "cat": "Eletrônicos", "custo": 3500},
        {"id": "P002", "nome": "Mouse Logitech MX", "cat": "Periféricos", "custo": 120},
        {"id": "P003", "nome": "Monitor LG Ultrawide", "cat": "Monitores", "custo": 1100},
        {"id": "P004", "nome": "Teclado Mecânico Keychron", "cat": "Periféricos", "custo": 450},
        {"id": "P005", "nome": "Cadeira Gamer DX", "cat": "Móveis", "custo": 1200},
        {"id": "P006", "nome": "SSD NVMe 1TB", "cat": "Armazenamento", "custo": 600},
    ]
    lojas = ["SP-Matriz", "RJ-Centro", "MG-BeloHorizonte", "RS-PortoAlegre", "BA-Salvador"]
    status_list = ["Concluído"] * 70 + ["Devolvido"] * 10 + ["Cancelado"] * 20
    
    dados = []
    for _ in range(num_registros):
        prod = random.choice(produtos)
        qtd = random.randint(1, 10)
        
        registro = {
            "SYS_LOG_ID": fake.uuid4(),
            "DATA_HORA_TRANSACAO": fake.date_time_between(start_date='-1y', end_date='now').isoformat(),
            # Simula coluna "suja" concatenada comum em ERPs antigos
            "INFO_PRODUTO_FULL": f"{prod['id']}|{prod['nome']}|{prod['cat']}", 
            "LOJA_ORIGEM": random.choice(lojas),
            "CLIENTE_NOME": fake.name(),
            "CLIENTE_EMAIL": fake.email(),
            "QTD_VENDIDA": qtd,
            "VALOR_UNIT_TABELA": prod['custo'],
            "STATUS_PEDIDO": random.choice(status_list),
            "LOG_AUDITORIA": f"USR:{random.randint(100,999)}|SESSION:{fake.sha1()[:8]}" # Lixo de memória
        }
        dados.append(registro)
        
    df = pd.DataFrame(dados)
    caminho = "data/raw/vendas_erp_export.csv"
    df.to_csv(caminho, index=False, encoding='utf-8')
    print(f"[OK] Dataset gerado em: {caminho}")

def criar_readme():
    conteudo = f"""# 🚀 Otimização de ETL com Power BI e Linguagem M

**Autor:** {AUTOR}  
**Domínio:** Varejo / Retail Analytics  
**Ferramentas:** Power BI, Power Query (M), Python (Geração de Dados)

## 🎯 O Desafio de Negócio
O time de vendas utilizava uma exportação bruta de um ERP legado. O arquivo CSV continha **50.000+ linhas diárias** com dados denormalizados, colunas de log de sistema desnecessárias e informações de produtos concatenadas em uma única string de texto.

**Problemas identificados:**
1. **Performance:** O relatório demorava excessivamente para atualizar.
2. **Usabilidade:** Filtros de produtos eram impossíveis de usar devido à concatenação (ID + Nome + Categoria).
3. **Memória:** O modelo carregava colunas de auditoria de sistema que não serviam para análise de negócio.

## 🛠️ A Solução Técnica
Foi implementada uma arquitetura de transformação robusta utilizando **Linguagem M** (Power Query) para converter o arquivo "flat" em um **Modelo Star Schema** otimizado.

### Principais Técnicas Aplicadas:
* **Staging Queries:** Criação de consultas base para evitar múltiplas leituras no disco.
* **Split & Trim:** Lógica de extração de texto para separar `INFO_PRODUTO_FULL` em dimensões úteis.
* **Vertical Partitioning:** Remoção agressiva de colunas de alta cardinalidade (`LOG_AUDITORIA`, `SYS_LOG_ID`) antes da carga no modelo.
* **Tipagem Forte:** Conversão de tipos numéricos para `Fixed Decimal` e `Int64` para otimização da engine VertiPaq.

## 📂 Estrutura do Repositório
* `/data`: Contém o dataset simulado (gerado via Python).
* `/src/m_scripts`: Contém a lógica de transformação (código M) extraída para documentação e versionamento.
* `/src/python_utils`: Scripts utilizados para geração da massa de dados.

## 📊 Como Reproduzir
1. Utilize o arquivo CSV na pasta `data/raw`.
2. Copie os scripts da pasta `src/m_scripts` para o Editor Avançado do Power Query.
3. Observe a redução drástica no tamanho do arquivo .pbix final comparado à carga bruta.

---
*Projeto desenvolvido para fins de portfólio de Engenharia de Dados.*
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"[OK] README.md criado com sucesso.")

def criar_codigos_m():
    # Código M da Tabela Fato
    codigo_fato = """
let
    Fonte = Csv.Document(File.Contents("C:\\Caminho\\Para\\Seu\\Arquivo\\vendas_erp_export.csv"),[Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Cabeçalhos Promovidos" = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    
    // OTIMIZAÇÃO 1: Filtrar linhas irrelevantes antes de qualquer transformação pesada
    #"Filtrar Apenas Concluidos" = Table.SelectRows(#"Cabeçalhos Promovidos", each ([STATUS_PEDIDO] = "Concluído")),
    
    // OTIMIZAÇÃO 2: Selecionar apenas colunas de negócio (Remove Logs e Dados de Cliente PII se não necessário)
    #"Colunas Selecionadas" = Table.SelectColumns(#"Filtrar Apenas Concluidos",{"DATA_HORA_TRANSACAO", "INFO_PRODUTO_FULL", "LOJA_ORIGEM", "QTD_VENDIDA", "VALOR_UNIT_TABELA"}),
    
    // TRANSFORMAÇÃO: Extrair chave estrangeira para o Produto
    #"Extrair ID Produto" = Table.TransformColumns(#"Colunas Selecionadas", {{"INFO_PRODUTO_FULL", each Text.BeforeDelimiter(_, "|"), type text}}),
    #"Renomear Colunas" = Table.RenameColumns(#"Extrair ID Produto",{{"INFO_PRODUTO_FULL", "ID_PRODUTO"}}),
    
    // OTIMIZAÇÃO 3: Tipagem correta para o motor VertiPaq
    #"Tipo Alterado" = Table.TransformColumnTypes(#"Renomear Colunas",{
        {"DATA_HORA_TRANSACAO", type datetime},
        {"QTD_VENDIDA", Int64.Type},
        {"VALOR_UNIT_TABELA", Currency.Type}
    })
in
    #"Tipo Alterado"
    """
    
    # Código M da Dimensão Produto
    codigo_dimensao = """
let
    // Referência à fonte bruta (staging)
    Fonte = Csv.Document(File.Contents("C:\\Caminho\\Para\\Seu\\Arquivo\\vendas_erp_export.csv"),[Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Cabeçalhos Promovidos" = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    
    // Seleciona apenas a coluna composta
    #"Colunas Selecionadas" = Table.SelectColumns(#"Cabeçalhos Promovidos",{"INFO_PRODUTO_FULL"}),
    #"Duplicatas Removidas" = Table.Distinct(#"Colunas Selecionadas"),
    
    // Lógica de Parse (Separar ID | Nome | Categoria)
    #"Dividir Coluna por Delimitador" = Table.SplitColumn(#"Duplicatas Removidas", "INFO_PRODUTO_FULL", Splitter.SplitTextByDelimiter("|", QuoteStyle.Csv), {"ID_PRODUTO", "NOME_PRODUTO", "CATEGORIA"}),
    
    #"Tipo Alterado" = Table.TransformColumnTypes(#"Dividir Coluna por Delimitador",{{"ID_PRODUTO", type text}, {"NOME_PRODUTO", type text}, {"CATEGORIA", type text}})
in
    #"Tipo Alterado"
    """

    with open("src/m_scripts/fato_vendas.m", "w", encoding="utf-8") as f:
        f.write(codigo_fato)
        
    with open("src/m_scripts/dim_produto.m", "w", encoding="utf-8") as f:
        f.write(codigo_dimensao)
        
    print(f"[OK] Scripts M gerados em src/m_scripts.")

def criar_gitignore():
    conteudo = """
# Ignorar arquivos de dados grandes
data/raw/*.csv
data/processed/*.csv

# Ignorar arquivos temporários do Power BI
*.pbix
*.pbit

# Ignorar cache Python
__pycache__/
*.pyc
    """
    with open(".gitignore", "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"[OK] .gitignore criado.")

def main():
    print(f"--- Iniciando setup do projeto: {NOME_PROJETO} ---")
    criar_estrutura_pastas()
    gerar_dataset_bruto()
    criar_codigos_m()
    criar_readme()
    criar_gitignore()
    
    # Salvar uma cópia deste próprio script na pasta de utils
    with open(__file__, 'r', encoding='utf-8') as src:
        with open("src/python_utils/data_generator.py", 'w', encoding='utf-8') as dst:
            dst.write(src.read())
            
    print(f"\n--- SUCESSO! Projeto criado. ---")
    print(f"Próximos passos:")
    print(f"1. Crie um repositório no GitHub.")
    print(f"2. Rode: git init")
    print(f"3. Rode: git add .")
    print(f"4. Rode: git commit -m 'Initial commit: ETL Optimization Project'")
    print(f"5. Faça o push.")

if __name__ == "__main__":
    main()