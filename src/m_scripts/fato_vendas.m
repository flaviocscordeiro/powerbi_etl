
let
    Fonte = Csv.Document(File.Contents("C:\Caminho\Para\Seu\Arquivo\vendas_erp_export.csv"),[Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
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
    