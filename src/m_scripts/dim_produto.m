
let
    // Referência à fonte bruta (staging)
    Fonte = Csv.Document(File.Contents("C:\Caminho\Para\Seu\Arquivo\vendas_erp_export.csv"),[Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Cabeçalhos Promovidos" = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    
    // Seleciona apenas a coluna composta
    #"Colunas Selecionadas" = Table.SelectColumns(#"Cabeçalhos Promovidos",{"INFO_PRODUTO_FULL"}),
    #"Duplicatas Removidas" = Table.Distinct(#"Colunas Selecionadas"),
    
    // Lógica de Parse (Separar ID | Nome | Categoria)
    #"Dividir Coluna por Delimitador" = Table.SplitColumn(#"Duplicatas Removidas", "INFO_PRODUTO_FULL", Splitter.SplitTextByDelimiter("|", QuoteStyle.Csv), {"ID_PRODUTO", "NOME_PRODUTO", "CATEGORIA"}),
    
    #"Tipo Alterado" = Table.TransformColumnTypes(#"Dividir Coluna por Delimitador",{{"ID_PRODUTO", type text}, {"NOME_PRODUTO", type text}, {"CATEGORIA", type text}})
in
    #"Tipo Alterado"
    