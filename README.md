# 🚀 Otimização de ETL com Power BI e Linguagem M

**Autor:** Flávio Cordeiro  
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
