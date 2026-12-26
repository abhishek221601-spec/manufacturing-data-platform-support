let
    Source = Csv.Document(File.Contents("C:\Data\shift_comparison.csv"),[Delimiter=",",Columns=10,Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers,{{"Stage",type text},{"Line",type text},{"Shift",type text},{"Expected",Int64.Type},{"Missing",Int64.Type},{"Duplicates",Int64.Type},{"Blanks",Int64.Type},{"Valid",Int64.Type},{"Exceptions",Int64.Type},{"Rate",type number}},"en-US")
in
    Typed
