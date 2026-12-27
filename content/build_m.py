import json
PAT = [1, 3, 0, 2, 2, 0, 3, 1]
CNT = [0]

def Q(cid, n, typ, q, code, correct, wrong, why):
    assert len(wrong) == 3
    idx = PAT[CNT[0] % 8]; CNT[0] += 1
    opts = list(wrong); opts.insert(idx, correct)
    return {"id": f"{cid}-{n}", "type": typ, "q": q, "code": code, "options": opts, "answer": idx, "why": why}

def C(cid, name, theme, summary, syntax, example, inp, res, use, pitfall, qs):
    return {"id": cid, "name": name, "theme": theme, "summary": summary, "syntax": syntax,
            "example": example, "input": {"cols": inp[0], "rows": inp[1]},
            "result": {"cols": res[0], "rows": res[1]}, "use": use, "pitfall": pitfall,
            "questions": [Q(cid, i + 1, *x) for i, x in enumerate(qs)]}

V4 = (["Cidade", "Valor"], [["Lisboa", 40], ["Porto", 30], ["Lisboa", 15], ["Faro", 20]])
cmds = []

cmds.append(C("let-in", "let ... in", "Base",
 "Define passos nomeados com let e devolve com in o passo que forma o resultado final da query.",
 "let Passo1 = expr1, Passo2 = expr2 in Passo2",
 "let\n    Origem = Vendas,\n    Filtrado = Table.SelectRows(\n        Origem, each [Valor] > 20),\n    Total = Table.RowCount(Filtrado)\nin\n    Total",
 V4, (["Total"], [[2]]),
 "Cada passo aplicado no Editor do Power Query é uma linha dentro de let, o que permite ler e editar a query no Editor Avançado.",
 "Os passos separam-se por vírgula, mas não pode haver vírgula depois do último. As palavras let e in são minúsculas, porque o M diferencia maiúsculas de minúsculas.",
 [("escolha", "O que faz a palavra in no fim de uma expressão let?", "", "Indica qual o passo devolvido como resultado final", ["Termina o ciclo de repetição do let", "Importa uma tabela de outro ficheiro", "Aplica todos os passos em simultâneo"], "O in escolhe a expressão cujo valor é o resultado da query; os restantes passos servem de apoio."),
  ("resultado", "Que valor devolve esta expressão?", "let\n    a = 2,\n    b = a * 3,\n    c = b + 1\nin\n    b", "6", ["7", "2", "8"], "O in devolve b, que é 2 * 3 = 6. O passo c é calculado apenas se for pedido e não afeta o resultado."),
  ("completar", "Complete para que a query devolva o total.", "let\n    Origem = Vendas,\n    Soma = List.Sum(Origem[Valor])\n___\n    Soma", "in", ["return", "then", "out"], "Depois do último passo escreve-se in seguido do nome do passo a devolver."),
  ("erro", "Esta query dá erro de sintaxe. Porquê?", "let\n    a = 1,\n    b = a + 1,\nin\n    b", "Há uma vírgula a mais depois do último passo", ["O passo b não pode usar o passo a", "O in devia estar em maiúsculas", "Falta um ponto e vírgula no fim"], "Entre passos usa-se vírgula, mas o último passo não leva vírgula antes de in."),
  ("escolha", "Como se escreve um passo cujo nome tem espaços?", "", "#\"Valor Total\" = List.Sum(...)", ["\"Valor Total\" = List.Sum(...)", "[Valor Total] = List.Sum(...)", "'Valor Total' = List.Sum(...)"], "Nomes com espaços ou carateres especiais usam a sintaxe #\"nome\". É o que o Power Query gera para passos como #\"Linhas Filtradas\".")]))

cmds.append(C("each-underscore", "each e _", "Base",
 "each cria uma função de um argumento, e _ é esse argumento: a linha atual, o item atual da lista ou o valor atual.",
 "each expressão   // equivale a (_) => expressão",
 "Table.AddColumn(\n    Vendas,\n    \"Dobro\",\n    each [Valor] * 2\n)",
 V4, (["Cidade", "Valor", "Dobro"], [["Lisboa", 40, 80], ["Porto", 30, 60], ["Lisboa", 15, 30], ["Faro", 20, 40]]),
 "Escrever condições e cálculos linha a linha em Table.SelectRows, Table.AddColumn e List.Transform sem declarar a função.",
 "Em funções de tabela, _ é a linha inteira (um registo), por isso _ * 2 falha; [Valor] * 2 é uma abreviatura de _[Valor] * 2. Em funções de lista, _ é o item.",
 [("escolha", "Qual é equivalente a each [Valor] * 2?", "", "(_) => _[Valor] * 2", ["(Valor) => Valor * 2", "_ => [Valor] * 2 * _", "function(_) { [Valor] * 2 }"], "O each é açúcar sintático para uma função com parâmetro chamado _, e [Valor] é a abreviatura de _[Valor]."),
  ("resultado", "Que lista devolve esta expressão?", "List.Transform(\n    {1, 2, 3},\n    each _ * 10\n)", "{10, 20, 30}", ["{1, 2, 3}", "{10}", "{11, 12, 13}"], "O _ toma cada item da lista, um de cada vez, e multiplica-o por 10."),
  ("completar", "Complete para manter os números maiores que 4.", "List.Select(\n    {1, 5, 8, 3},\n    each ___ > 4\n)", "_", ["[_]", "Valor", "this"], "Numa lista, _ é o item atual, pelo que each _ > 4 devolve {5, 8}."),
  ("erro", "Este código dá erro. Porquê?", "Table.AddColumn(\n    Vendas, \"Dobro\",\n    each _ * 2\n)", "_ é a linha inteira, não o valor; devia ser [Valor] * 2", ["each não pode ser usado em Table.AddColumn", "O nome Dobro é reservado", "Falta indicar o tipo da coluna"], "Em Table.AddColumn, _ é um registo com todas as colunas da linha. Multiplicar um registo por 2 não é possível."),
  ("escolha", "Em List.Transform({\"a\", \"b\"}, each Text.Upper(_)), o que é _?", "", "O item atual da lista", ["A lista inteira", "O índice do item", "A primeira coluna da tabela"], "Em listas, o each recebe um item de cada vez. O resultado é {\"A\", \"B\"}.")]))

cmds.append(C("table-selectrows", "Table.SelectRows", "Linhas",
 "Mantém apenas as linhas da tabela para as quais a condição devolve verdadeiro.",
 "Table.SelectRows(table as table, condition as function) as table",
 "Table.SelectRows(\n    Vendas,\n    each [Cidade] = \"Lisboa\"\n        and [Valor] >= 20\n)",
 (["Cidade", "Quantidade", "Valor"], [["Lisboa", 2, 40], ["Porto", 1, 30], ["Lisboa", 3, 15], ["Faro", 1, 20]]),
 (["Cidade", "Quantidade", "Valor"], [["Lisboa", 2, 40]]),
 "Filtrar vendas de uma cidade ou acima de um valor mínimo antes de calcular totais.",
 "Os textos são comparados com distinção entre maiúsculas e minúsculas: \"lisboa\" não é igual a \"Lisboa\". Para combinar condições usa-se and, or e not, não && nem ||.",
 [("escolha", "O que devolve Table.SelectRows se nenhuma linha cumprir a condição?", "", "Uma tabela vazia com as mesmas colunas", ["Um erro", "O valor null", "A tabela original sem filtro"], "Não ocorre erro: o resultado é uma tabela com zero linhas e a estrutura de colunas mantida."),
  ("resultado", "A tabela tem Cidade e Valor: (Lisboa, 40), (Porto, 30), (Faro, 20), (Lisboa, 15). Quantas linhas devolve?", "Table.RowCount(\n    Table.SelectRows(T, each\n        [Valor] > 20\n        or [Cidade] = \"Faro\")\n)", "3", ["1", "2", "4"], "Lisboa 40 e Porto 30 passam por Valor > 20, Faro passa pela segunda condição. Lisboa 15 falha ambas."),
  ("completar", "Complete para excluir a cidade Porto.", "Table.SelectRows(\n    Vendas,\n    each [Cidade] ___ \"Porto\"\n)", "<>", ["!=", "not =", "=!"], "O operador de diferença em M é <>. O != não existe."),
  ("erro", "A tabela tem linhas de Lisboa, mas este código devolve 0 linhas. Porquê?", "Table.SelectRows(\n    Vendas,\n    each [Cidade] = \"lisboa\"\n)", "A comparação distingue maiúsculas: \"lisboa\" difere de \"Lisboa\"", ["Falta a palavra and no fim", "[Cidade] devia ser Cidade", "Table.SelectRows só filtra números"], "Em M a igualdade de texto é sensível a maiúsculas. Seria preciso \"Lisboa\" ou normalizar com Text.Lower."),
  ("escolha", "Como se combinam duas condições que têm de ser ambas verdadeiras?", "", "[Valor] > 20 and [Cidade] = \"Faro\"", ["[Valor] > 20 && [Cidade] = \"Faro\"", "[Valor] > 20 AND [Cidade] = \"Faro\"", "[Valor] > 20 & [Cidade] = \"Faro\""], "Os operadores lógicos de M são and, or e not, em minúsculas. O & é concatenação.")]))

cmds.append(C("table-sort", "Table.Sort", "Linhas",
 "Ordena as linhas por uma ou mais colunas, cada uma ascendente ou descendente.",
 "Table.Sort(table as table, comparisonCriteria as any) as table",
 "Table.Sort(\n    Vendas,\n    {{\"Cidade\", Order.Ascending},\n     {\"Valor\", Order.Descending}}\n)",
 (["Cidade", "Valor"], [["Lisboa", 15], ["Porto", 30], ["Lisboa", 40], ["Faro", 20]]),
 (["Cidade", "Valor"], [["Faro", 20], ["Lisboa", 40], ["Lisboa", 15], ["Porto", 30]]),
 "Ordenar as vendas por cidade e, dentro de cada cidade, da maior para a menor, antes de mostrar um top.",
 "A ordem não é garantida depois de passos posteriores como junções ou agrupamentos, por isso ordene o mais tarde possível. Cada critério é uma lista própria: {{\"Cidade\", Order.Descending}}.",
 [("escolha", "Que ordem é usada se só indicar o nome da coluna, como em Table.Sort(Vendas, {\"Valor\"})?", "", "Ascendente", ["Descendente", "A ordem em que as linhas estão", "Dá erro"], "Sem Order.Descending, a ordem por omissão é ascendente (Order.Ascending)."),
  ("resultado", "A tabela T tem Valor = 40, 15, 30, 20 (por esta ordem). Que lista devolve?", "Table.Sort(T,\n    {{\"Valor\", Order.Descending}}\n)[Valor]", "{40, 30, 20, 15}", ["{15, 20, 30, 40}", "{40, 15, 30, 20}", "{40}"], "Ordena do maior para o menor e [Valor] extrai a coluna como lista."),
  ("completar", "Complete para ter o maior valor primeiro.", "Table.Sort(\n    Vendas,\n    {{\"Valor\", ___}}\n)", "Order.Descending", ["Order.Desc", "Order.Max", "Descending"], "A constante correta é Order.Descending, com D maiúsculo, como todos os nomes M."),
  ("erro", "Este código dá erro. Porquê?", "Table.Sort(\n    Vendas,\n    {\"Cidade\", Order.Descending}\n)", "Falta uma lista dentro da lista: {{\"Cidade\", Order.Descending}}", ["Order.Descending só funciona com números", "Falta o argumento Order.Ascending", "A coluna Cidade não pode ser ordenada"], "Cada critério é um par {coluna, ordem}; os pares vão dentro de outra lista. Assim, o M lê dois critérios soltos e rejeita o segundo."),
  ("escolha", "O que faz {{\"Cidade\", Order.Ascending}, {\"Valor\", Order.Descending}}?", "", "Ordena por Cidade e, em empate, por Valor decrescente", ["Ordena por Valor e, em empate, por Cidade", "Ordena as duas colunas em separado", "Ordena Cidade a descer e Valor a subir"], "A ordem dos critérios na lista define a prioridade: o primeiro é o critério principal.")]))

cmds.append(C("table-distinct", "Table.Distinct", "Linhas",
 "Remove linhas duplicadas, comparando todas as colunas ou apenas as indicadas.",
 "Table.Distinct(table as table, optional equationCriteria as any) as table",
 "Table.Distinct(\n    Vendas,\n    {\"ClienteID\"}\n)",
 (["ClienteID", "Cidade", "Valor"], [[101, "Lisboa", 40], [102, "Porto", 30], [101, "Lisboa", 15], [103, "Faro", 20]]),
 (["ClienteID", "Cidade", "Valor"], [[101, "Lisboa", 40], [102, "Porto", 30], [103, "Faro", 20]]),
 "Obter um cliente por linha, ou uma lista de cidades sem repetições, para usar como dimensão.",
 "Com a lista de colunas, o resto das colunas é mantido e fica a primeira linha de cada grupo. Para obter só a coluna, selecione-a primeiro. A comparação distingue maiúsculas.",
 [("escolha", "O que compara Table.Distinct(Vendas) sem o segundo argumento?", "", "Todas as colunas da linha", ["Apenas a primeira coluna", "Apenas colunas de texto", "Só o ClienteID"], "Sem critério, duas linhas são duplicadas apenas se todas as colunas forem iguais."),
  ("resultado", "A tabela T tem (ClienteID, Valor): (101, 40), (102, 30), (101, 40), (101, 15). Que valor devolve?", "Table.RowCount(\n    Table.Distinct(T)\n)", "3", ["2", "4", "1"], "Só a terceira linha repete a primeira por completo. As linhas (101, 40), (102, 30) e (101, 15) ficam."),
  ("completar", "Complete para ficar com uma linha por cidade.", "Table.Distinct(\n    Vendas, {___}\n)", "\"Cidade\"", ["Cidade", "[Cidade]", "\"cidade\""], "A lista leva os nomes das colunas como texto, e o nome tem de coincidir em maiúsculas."),
  ("erro", "O colega espera só a coluna ClienteID, mas recebe todas as colunas. Qual é o equívoco?", "Table.Distinct(\n    Vendas, {\"ClienteID\"}\n)", "A lista só define a comparação; as colunas todas são mantidas", ["Falta o argumento optional", "Distinct devolve sempre a tabela original", "ClienteID tem de ser número"], "Para ficar com uma coluna sem repetições, use Table.SelectColumns antes de Table.Distinct."),
  ("escolha", "Cidade tem os valores \"Lisboa\" e \"lisboa\". Quantas linhas ficam após Table.Distinct(T, {\"Cidade\"})?", "", "2", ["1", "0", "Dá erro"], "A comparação por omissão distingue maiúsculas de minúsculas, por isso os dois valores são diferentes.")]))

cmds.append(C("table-selectcolumns", "Table.SelectColumns", "Colunas",
 "Devolve só as colunas indicadas, pela ordem em que as indicar.",
 "Table.SelectColumns(table as table, columns as any, optional missingField as nullable number) as table",
 "Table.SelectColumns(\n    Vendas,\n    {\"Valor\", \"Cidade\"}\n)",
 (["Data", "Cidade", "Quantidade", "Valor"], [["2026-01-05", "Lisboa", 2, 40], ["2026-01-06", "Porto", 1, 30]]),
 (["Valor", "Cidade"], [[40, "Lisboa"], [30, "Porto"]]),
 "Ficar só com as colunas necessárias antes de carregar para o modelo, o que reduz o tamanho do ficheiro.",
 "Se uma coluna não existir dá erro, a não ser que use MissingField.Ignore ou MissingField.UseNull. Os nomes são sensíveis a maiúsculas.",
 [("escolha", "Em que ordem ficam as colunas de Table.SelectColumns(Vendas, {\"Valor\", \"Cidade\"})?", "", "Valor, Cidade", ["Cidade, Valor", "A ordem original da tabela", "Alfabética"], "A ordem do resultado segue a ordem da lista, não a da tabela de origem."),
  ("resultado", "T tem as colunas A, B e C. Que lista devolve?", "Table.ColumnNames(\n    Table.SelectColumns(\n        T, {\"C\", \"A\"}))", "{\"C\", \"A\"}", ["{\"A\", \"C\"}", "{\"A\", \"B\", \"C\"}", "{\"B\"}"], "O resultado tem as colunas C e A, nessa ordem."),
  ("completar", "Complete para ignorar a coluna Desconto se não existir.", "Table.SelectColumns(\n    Vendas,\n    {\"Desconto\", \"Valor\"},\n    ___\n)", "MissingField.Ignore", ["MissingField.Skip", "MissingField.Null", "Ignore.Missing"], "MissingField.Ignore omite as colunas em falta; só Valor ficaria no resultado."),
  ("erro", "A tabela tem a coluna Valor, mas este código dá erro. Porquê?", "Table.SelectColumns(\n    Vendas, {\"valor\"}\n)", "Os nomes de colunas distinguem maiúsculas: valor não existe", ["SelectColumns exige duas colunas ou mais", "Falta o argumento MissingField", "Valor é uma palavra reservada"], "O erro \"coluna não encontrada\" resulta de valor ser diferente de Valor."),
  ("escolha", "O que faz MissingField.UseNull quando uma coluna pedida não existe?", "", "Cria a coluna preenchida com null", ["Ignora a coluna", "Devolve uma tabela vazia", "Dá erro na mesma"], "Com UseNull o esquema do resultado fica estável, com a coluna em falta a null.")]))

cmds.append(C("table-removecolumns", "Table.RemoveColumns", "Colunas",
 "Remove as colunas indicadas e mantém todas as outras.",
 "Table.RemoveColumns(table as table, columns as any, optional missingField as nullable number) as table",
 "Table.RemoveColumns(\n    Vendas,\n    {\"ClienteID\", \"ProdutoID\"}\n)",
 (["Data", "ClienteID", "ProdutoID", "Valor"], [["2026-01-05", 101, 1, 40], ["2026-01-06", 102, 2, 30]]),
 (["Data", "Valor"], [["2026-01-05", 40], ["2026-01-06", 30]]),
 "Eliminar chaves técnicas e colunas de apoio que não são precisas no relatório.",
 "Se a coluna não existir dá erro (use MissingField.Ignore). Remover colunas mantém as colunas novas da origem, ao contrário de Table.SelectColumns, que as descarta.",
 [("escolha", "Qual a diferença quando a origem ganha uma coluna nova?", "", "RemoveColumns mantém-na; SelectColumns descarta-a", ["Ambas a mantêm", "Ambas a descartam", "RemoveColumns dá erro"], "RemoveColumns lista o que sai, por isso o resto fica. SelectColumns lista o que fica, por isso o resto sai."),
  ("resultado", "T tem as colunas A, B, C e D. Que lista devolve?", "Table.ColumnNames(\n    Table.RemoveColumns(\n        T, {\"B\", \"D\"}))", "{\"A\", \"C\"}", ["{\"B\", \"D\"}", "{\"A\", \"B\", \"C\", \"D\"}", "{\"C\", \"A\"}"], "Saem B e D; ficam A e C pela ordem original."),
  ("completar", "Complete para remover só a coluna Cidade.", "Table.RemoveColumns(\n    Vendas, ___\n)", "{\"Cidade\"}", ["{Cidade}", "[\"Cidade\"]", "[Cidade]"], "Os nomes são texto e vão numa lista. {Cidade} sem aspas seria um identificador inexistente."),
  ("erro", "A coluna Desconto já não existe na origem e a query falha. Qual é a correção?", "Table.RemoveColumns(\n    Vendas, {\"Desconto\"}\n)", "Acrescentar MissingField.Ignore como terceiro argumento", ["Trocar por Table.Remove", "Escrever Desconto sem aspas", "Usar each antes da lista"], "Por omissão, uma coluna em falta é um erro. O terceiro argumento permite ignorá-la."),
  ("escolha", "Qual a função gerada pelo comando Remover Outras Colunas do ecrã do Power Query?", "", "Table.SelectColumns", ["Table.RemoveColumns", "Table.Distinct", "Table.Skip"], "Remover outras colunas indica as colunas a manter, que é o papel de Table.SelectColumns.")]))

cmds.append(C("table-renamecolumns", "Table.RenameColumns", "Colunas",
 "Muda o nome de uma ou mais colunas, com uma lista de pares {nomeAntigo, nomeNovo}.",
 "Table.RenameColumns(table as table, renames as list, optional missingField as nullable number) as table",
 "Table.RenameColumns(\n    Vendas,\n    {{\"Valor\", \"Receita\"},\n     {\"Cidade\", \"Localidade\"}}\n)",
 (["Cidade", "Valor"], [["Lisboa", 40], ["Porto", 30]]),
 (["Localidade", "Receita"], [["Lisboa", 40], ["Porto", 30]]),
 "Dar nomes legíveis e consistentes às colunas antes de as usar no modelo e nas medidas DAX.",
 "Cada renomeação é uma lista de dois textos dentro da lista exterior. Os passos seguintes que usem o nome antigo deixam de funcionar. O novo nome não pode já existir.",
 [("escolha", "Qual o formato do segundo argumento?", "", "Lista de pares {antigo, novo}", ["Registo [antigo = novo]", "Texto \"antigo=novo\"", "Lista simples dos novos nomes"], "Mesmo para uma só coluna o argumento é uma lista que contém um par."),
  ("resultado", "T tem as colunas Valor e Qtd. Que lista devolve?", "Table.ColumnNames(\n    Table.RenameColumns(T,\n        {{\"Valor\", \"Receita\"}}))", "{\"Receita\", \"Qtd\"}", ["{\"Valor\", \"Receita\"}", "{\"Receita\"}", "{\"Qtd\", \"Receita\"}"], "Só Valor muda de nome; a posição das colunas é mantida."),
  ("completar", "Complete para renomear Valor para Receita.", "Table.RenameColumns(\n    Vendas, {___}\n)", "{\"Valor\", \"Receita\"}", ["\"Valor\", \"Receita\"", "{\"Receita\", \"Valor\"}", "{\"Valor\" = \"Receita\"}"], "Um par {antigo, novo} dentro da lista exterior. A ordem antigo, novo é obrigatória."),
  ("erro", "Este código dá erro. Porquê?", "Table.RenameColumns(\n    Vendas,\n    {\"Valor\", \"Receita\"}\n)", "Falta uma lista dentro da lista: {{\"Valor\", \"Receita\"}}", ["Receita é um nome reservado", "Falta o terceiro argumento", "Só se pode renomear uma coluna de cada vez"], "Cada elemento da lista tem de ser um par; aqui os elementos são dois textos soltos."),
  ("escolha", "A tabela já tem uma coluna Receita. O que acontece ao renomear Valor para Receita?", "", "Erro por nome de coluna duplicado", ["As duas colunas são fundidas", "A coluna Receita antiga é substituída", "O nome fica Receita2"], "As colunas de uma tabela têm nomes únicos; o M não os renomeia automaticamente.")]))

cmds.append(C("table-transformcolumntypes", "Table.TransformColumnTypes", "Colunas",
 "Converte o tipo de dados de colunas, opcionalmente com uma cultura para interpretar números e datas em texto.",
 "Table.TransformColumnTypes(table as table, typeTransformations as list, optional culture as nullable text) as table",
 "Table.TransformColumnTypes(\n    Vendas,\n    {{\"Valor\", type number}},\n    \"pt-PT\"\n)",
 (["Cidade", "Valor"], [["Lisboa", "12,50"], ["Porto", "7,00"]]),
 (["Cidade", "Valor"], [["Lisboa", 12.5], ["Porto", 7]]),
 "Garantir tipos corretos (número, data, texto) depois de importar ficheiros CSV, onde tudo chega como texto.",
 "Sem a cultura certa, \"12,50\" pode ser lido com a convenção errada. Os valores que não convertem ficam como Error na célula, sem falhar a query inteira.",
 [("escolha", "Para que serve o terceiro argumento, por exemplo \"pt-PT\"?", "", "Define as regras para ler números e datas em texto", ["Muda o idioma dos nomes das colunas", "Traduz os valores de texto", "Define o separador de colunas do ficheiro"], "Com pt-PT, a vírgula é separador decimal. Com en-US seria separador de milhares."),
  ("resultado", "Que valor devolve a expressão?", "Table.TransformColumnTypes(\n    #table({\"V\"}, {{\"3,5\"}}),\n    {{\"V\", type number}},\n    \"pt-PT\"\n)[V]{0}", "3.5", ["35", "\"3,5\"", "Erro"], "Em pt-PT a vírgula é decimal, pelo que \"3,5\" passa a 3,5."),
  ("completar", "Complete para Quantidade ficar como número inteiro.", "Table.TransformColumnTypes(\n    Vendas,\n    {{\"Quantidade\", ___}}\n)", "Int64.Type", ["type integer", "Integer", "type int"], "Int64.Type é o tipo inteiro de 64 bits. O M não tem type integer."),
  ("erro", "Este código dá erro de nome não reconhecido. Porquê?", "Table.TransformColumnTypes(\n    Vendas,\n    {{\"Valor\", number}}\n)", "Falta a palavra type: type number", ["Valor devia estar sem aspas", "Falta a cultura", "number exige maiúscula inicial"], "Os tipos primitivos escrevem-se com type: type number, type text, type date."),
  ("escolha", "Uma célula de texto \"abc\" é convertida para type number. O que acontece?", "", "Essa célula fica com Error; as outras convertem-se", ["A query falha de imediato", "A célula passa a 0", "A célula passa a null"], "O erro fica na célula. Pode tratá-lo com try ... otherwise ou removê-lo com Table.RemoveRowsWithErrors.")]))

cmds.append(C("table-addcolumn", "Table.AddColumn", "Colunas",
 "Acrescenta uma coluna nova calculada linha a linha.",
 "Table.AddColumn(table as table, newColumnName as text, columnGenerator as function, optional columnType as nullable type) as table",
 "Table.AddColumn(\n    Vendas,\n    \"PrecoUnit\",\n    each [Valor] / [Quantidade],\n    type number\n)",
 (["Quantidade", "Valor"], [[2, 40], [1, 30], [3, 15], [1, 20]]),
 (["Quantidade", "Valor", "PrecoUnit"], [[2, 40, 20], [1, 30, 30], [3, 15, 5], [1, 20, 20]]),
 "Criar colunas calculadas como preço unitário, escalões ou chaves compostas antes de carregar para o modelo.",
 "Sem o quarto argumento a coluna fica com tipo any e convém definir o tipo. O nome da nova coluna não pode já existir; para alterar uma coluna existente use Table.TransformColumns.",
 [("escolha", "O que faz o quarto argumento, type number?", "", "Define o tipo de dados da nova coluna", ["Converte as outras colunas para número", "Obriga o cálculo a devolver inteiros", "Define a posição da coluna"], "O argumento é opcional, mas evita ter de converter o tipo num passo à parte."),
  ("resultado", "T tem Valor = 40, 30, 15 (por esta ordem). Que lista devolve?", "Table.AddColumn(T, \"N\", each\n    if [Valor] >= 30\n    then \"Alto\" else \"Baixo\"\n)[N]", "{\"Alto\", \"Alto\", \"Baixo\"}", ["{\"Alto\", \"Baixo\", \"Baixo\"}", "{\"Baixo\", \"Alto\", \"Alto\"}", "{\"Alto\", \"Alto\", \"Alto\"}"], "30 >= 30 é verdadeiro, por isso só o 15 fica Baixo."),
  ("completar", "Complete para juntar Cidade e ClienteID numa chave.", "Table.AddColumn(Vendas, \"Chave\",\n    each [Cidade] ___\n        Text.From([ClienteID]))", "&", ["+", "||", ","], "Em M concatena-se texto com &. O + só funciona com números."),
  ("erro", "Este código dá erro. Porquê?", "Table.AddColumn(\n    Vendas, \"Valor\",\n    each [Valor] * 2\n)", "Já existe uma coluna Valor; o nome da nova tem de ser único", ["Falta o tipo da coluna", "[Valor] não pode ser multiplicado", "Falta a palavra and"], "Para modificar uma coluna existente use Table.TransformColumns, ou dê outro nome à coluna nova."),
  ("escolha", "Que tipo tem a coluna nova se omitir o quarto argumento?", "", "any (sem tipo definido)", ["number", "text", "O tipo do primeiro valor calculado"], "O M não infere o tipo; a coluna fica any e deve ser convertida depois.")]))

cmds.append(C("table-transformcolumns", "Table.TransformColumns", "Colunas",
 "Aplica uma função ao valor de cada célula de colunas existentes, sem criar colunas novas.",
 "Table.TransformColumns(table as table, transformOperations as list, optional defaultTransformation as nullable function, optional missingField as nullable number) as table",
 "Table.TransformColumns(\n    Vendas,\n    {{\"Cidade\", Text.Upper, type text},\n     {\"Valor\", each _ * 1.23,\n      type number}}\n)",
 (["Cidade", "Valor"], [["Lisboa", 10], ["Porto", 20]]),
 (["Cidade", "Valor"], [["LISBOA", 12.3], ["PORTO", 24.6]]),
 "Limpar texto (maiúsculas, espaços) ou ajustar valores, por exemplo acrescentar IVA, na própria coluna.",
 "A função recebe o valor da célula (use _), não a linha, por isso [Valor] falha. Sem o tipo no terceiro elemento do par, o tipo da coluna pode ficar any.",
 [("escolha", "O que recebe a função em {\"Valor\", each _ * 2}?", "", "O valor da célula da coluna Valor", ["A linha inteira como registo", "A coluna inteira como lista", "O nome da coluna"], "Em Table.TransformColumns a função é aplicada a cada célula individual."),
  ("resultado", "T tem N = \"ab\", \"Cd\". Que lista devolve?", "Table.TransformColumns(\n    T, {{\"N\", Text.Upper}}\n)[N]", "{\"AB\", \"CD\"}", ["{\"ab\", \"Cd\"}", "{\"Ab\", \"Cd\"}", "{\"AB\"}"], "Text.Upper passa todas as letras a maiúsculas, em cada célula."),
  ("completar", "Complete para duplicar o valor de cada célula.", "Table.TransformColumns(\n    Vendas,\n    {{\"Valor\", each ___ * 2}}\n)", "_", ["[Valor]", "Valor", "[_]"], "Aqui _ é o valor da célula; [Valor] só funciona quando _ é um registo."),
  ("erro", "Este código dá erro. Porquê?", "Table.TransformColumns(\n    Vendas,\n    {{\"Valor\", each [Valor] * 2}}\n)", "_ é um número, não um registo: devia ser _ * 2", ["Falta type number no fim", "Valor não pode ser transformado", "Falta o argumento defaultTransformation"], "[Valor] aplica-se a registos. A função recebe o número da célula, por isso o acesso a campo falha."),
  ("escolha", "Em {\"Cidade\", Text.Trim, type text}, para que serve type text?", "", "Define o tipo da coluna após a transformação", ["Converte o resultado para texto antes de Trim", "Obriga a coluna a ter texto no início", "Define o idioma do texto"], "O terceiro elemento do par é opcional e fixa o tipo do resultado.")]))

cmds.append(C("table-nestedjoin", "Table.NestedJoin", "Combinar",
 "Junta duas tabelas por colunas-chave, guardando as linhas correspondentes numa coluna de tabelas aninhadas.",
 "Table.NestedJoin(table1 as table, key1 as any, table2 as any, key2 as any, newColumnName as text, optional joinKind as nullable number, optional keyEqualityComparers as nullable list) as table",
 "Table.NestedJoin(\n    Vendas, {\"ProdutoID\"},\n    Produtos, {\"ProdutoID\"},\n    \"Prod\", JoinKind.LeftOuter\n)",
 (["ProdutoID", "Valor"], [[1, 40], [2, 30], [9, 15]]),
 (["ProdutoID", "Valor", "Prod"], [[1, 40, "Table"], [2, 30, "Table"], [9, 15, "Table (vazia)"]]),
 "Ligar as vendas ao catálogo de produtos para obter o nome e a categoria (Móvel, Fibra, TV).",
 "O resultado traz uma coluna de tabelas, não colunas planas: falta expandir com Table.ExpandTableColumn. Se omitir joinKind, é usado JoinKind.LeftOuter.",
 [("escolha", "Que tipo de junção é usado se omitir o argumento joinKind?", "", "JoinKind.LeftOuter", ["JoinKind.Inner", "JoinKind.FullOuter", "JoinKind.RightOuter"], "Por omissão mantêm-se todas as linhas da primeira tabela, com ou sem correspondência."),
  ("resultado", "Vendas tem ProdutoID 1, 2, 9. Produtos tem ProdutoID 1, 2. Que valor devolve?", "Table.RowCount(\n    Table.NestedJoin(\n        Vendas, {\"ProdutoID\"},\n        Produtos, {\"ProdutoID\"},\n        \"P\", JoinKind.Inner))", "2", ["3", "1", "5"], "A junção interior só mantém as linhas com correspondência; o produto 9 sai."),
  ("completar", "Complete para obter as vendas sem produto correspondente.", "Table.NestedJoin(\n    Vendas, {\"ProdutoID\"},\n    Produtos, {\"ProdutoID\"},\n    \"P\", ___\n)", "JoinKind.LeftAnti", ["JoinKind.RightAnti", "JoinKind.Inner", "JoinKind.FullOuter"], "LeftAnti devolve as linhas da tabela da esquerda que não têm correspondência na da direita."),
  ("erro", "Este código dá erro. Porquê?", "Table.NestedJoin(\n    Vendas,\n    {\"ProdutoID\", \"Cidade\"},\n    Produtos, {\"ProdutoID\"},\n    \"P\"\n)", "As listas de chaves têm tamanhos diferentes", ["Falta o argumento joinKind", "A coluna P é reservada", "Cidade não pode ser chave"], "Cada coluna-chave de uma tabela é comparada com a da outra, por isso o número de chaves tem de coincidir."),
  ("escolha", "Depois de Table.NestedJoin, cada célula da nova coluna mostra Table. Que função planifica a coluna?", "", "Table.ExpandTableColumn", ["Table.Combine", "Table.Pivot", "Table.TransformColumns"], "Table.ExpandTableColumn transforma a coluna de tabelas em colunas normais.")]))

cmds.append(C("table-expandtablecolumn", "Table.ExpandTableColumn", "Combinar",
 "Expande uma coluna de tabelas aninhadas em colunas normais, com a opção de as renomear.",
 "Table.ExpandTableColumn(table as table, column as text, columnNames as list, optional newColumnNames as nullable list) as table",
 "Table.ExpandTableColumn(\n    Juncao, \"Prod\",\n    {\"Produto\", \"Categoria\"},\n    {\"Produto\", \"Categoria\"}\n)",
 (["ProdutoID", "Valor", "Prod"], [[1, 40, "Table"], [2, 30, "Table"], [9, 15, "Table (vazia)"]]),
 (["ProdutoID", "Valor", "Produto", "Categoria"], [[1, 40, "Plano M", "Móvel"], [2, 30, "Fibra 500", "Fibra"], [9, 15, None, None]]),
 "Trazer o nome e a categoria do produto para a tabela de vendas depois de um merge.",
 "Se a tabela aninhada tiver várias linhas, a linha exterior repete-se. Se um nome expandido já existir na tabela exterior, dá erro, a não ser que o renomeie no quarto argumento.",
 [("escolha", "A tabela aninhada de uma linha de Vendas tem 2 linhas. Quantas linhas resultam dessa linha ao expandir?", "", "2, com os dados da linha exterior repetidos", ["1, com os valores somados", "1, só a primeira linha", "Dá erro"], "A expansão multiplica a linha exterior por cada linha da tabela aninhada."),
  ("resultado", "A tabela tem 2 linhas: a primeira tem uma tabela aninhada com 3 linhas, a segunda uma tabela vazia. Quantas linhas tem após expandir?", "Table.RowCount(\n    Table.ExpandTableColumn(\n        T, \"X\", {\"A\"}))", "4", ["3", "5", "2"], "3 linhas da primeira e 1 da segunda, que fica com null, porque a expansão não elimina linhas."),
  ("completar", "Complete para a coluna expandida se chamar CategoriaProd.", "Table.ExpandTableColumn(\n    Juncao, \"Prod\",\n    {\"Categoria\"},\n    ___\n)", "{\"CategoriaProd\"}", ["\"CategoriaProd\"", "{\"Categoria\", \"CategoriaProd\"}", "{CategoriaProd}"], "O quarto argumento é uma lista de novos nomes, na mesma ordem da lista de colunas a expandir."),
  ("erro", "A tabela exterior já tem ProdutoID. Este código dá erro. Porquê?", "Table.ExpandTableColumn(\n    Juncao, \"Prod\",\n    {\"ProdutoID\", \"Produto\"}\n)", "ProdutoID já existe; é preciso renomear no quarto argumento", ["Produto não pode ser expandido", "Falta o nome da coluna em lista", "Falta each"], "Os nomes das colunas têm de ser únicos. O quarto argumento permite dar outro nome, como Prod.ProdutoID."),
  ("escolha", "O que identifica o segundo argumento, \"Prod\"?", "", "O nome, em texto, da coluna com as tabelas aninhadas", ["A tabela a juntar", "O prefixo das colunas novas", "O nome da tabela de origem"], "É o nome da coluna de tabelas na tabela exterior, escrito como texto.")]))

cmds.append(C("table-combine", "Table.Combine", "Combinar",
 "Empilha várias tabelas, uma a seguir à outra, alinhando as colunas pelo nome.",
 "Table.Combine(tables as list, optional columns as any) as table",
 "Table.Combine(\n    {Vendas2025, Vendas2026}\n)",
 (["Origem", "Cidade", "Valor"], [["Vendas2025", "Lisboa", 40], ["Vendas2025", "Porto", 30], ["Vendas2026", "Lisboa", 15]]),
 (["Cidade", "Valor"], [["Lisboa", 40], ["Porto", 30], ["Lisboa", 15]]),
 "Juntar ficheiros mensais ou anuais com a mesma estrutura numa única tabela de vendas.",
 "As colunas são emparelhadas pelo nome (com maiúsculas e minúsculas) e não pela posição. Uma coluna com nome diferente cria uma coluna nova, com null nas outras linhas. Não remove duplicados.",
 [("escolha", "Como emparelha Table.Combine as colunas de tabelas diferentes?", "", "Pelo nome", ["Pela posição", "Pelo tipo de dados", "Só pela primeira tabela"], "Colunas com o mesmo nome ficam alinhadas; as que faltam numa tabela ficam a null."),
  ("resultado", "T1 tem as colunas A e B. T2 tem as colunas B e C. Que lista devolve?", "Table.ColumnNames(\n    Table.Combine({T1, T2})\n)", "{\"A\", \"B\", \"C\"}", ["{\"A\", \"B\"}", "{\"B\"}", "{\"A\", \"B\", \"B\", \"C\"}"], "O resultado tem a união das colunas: A, B e C. Os valores em falta ficam a null."),
  ("completar", "Complete para juntar Vendas2025 e Vendas2026.", "Table.Combine(\n    ___\n)", "{Vendas2025, Vendas2026}", ["Vendas2025, Vendas2026", "[Vendas2025, Vendas2026]", "(Vendas2025, Vendas2026)"], "O primeiro argumento é uma lista de tabelas, escrita entre chavetas."),
  ("erro", "Depois deste passo, Valor tem null nas linhas de 2026 e surgiu uma coluna valor. Qual é a causa?", "Table.Combine(\n    {Vendas2025, Vendas2026}\n)", "Na tabela de 2026 a coluna chama-se valor; os nomes distinguem maiúsculas", ["Table.Combine ignora a segunda tabela", "Falta o argumento columns", "A coluna Valor tem tipo diferente"], "Valor e valor são nomes diferentes. Renomeie a coluna antes de combinar."),
  ("escolha", "A tabela A tem 3 linhas e a B tem 2, com uma linha igual. Quantas linhas tem Table.Combine({A, B})?", "", "5", ["4", "3", "2"], "Table.Combine só empilha; não elimina duplicados. Para isso use Table.Distinct.")]))

cmds.append(C("table-group", "Table.Group", "Agrupar",
 "Agrupa as linhas por uma ou mais colunas-chave e calcula agregações para cada grupo.",
 "Table.Group(table as table, key as any, aggregatedColumns as list, optional groupKind as nullable number, optional comparer as nullable function) as table",
 "Table.Group(\n    Vendas, {\"Cidade\"},\n    {{\"Total\",\n      each List.Sum([Valor]),\n      type number},\n     {\"Linhas\",\n      each Table.RowCount(_),\n      Int64.Type}}\n)",
 V4,
 (["Cidade", "Total", "Linhas"], [["Lisboa", 55, 2], ["Porto", 30, 1], ["Faro", 20, 1]]),
 "Obter o total de vendas e o número de linhas por cidade, equivalente a uma tabela dinâmica fixa.",
 "Dentro do each, _ é a sub-tabela do grupo, por isso [Valor] é a lista de valores desse grupo. Por omissão o agrupamento é global (GroupKind.Global); GroupKind.Local agrupa só linhas consecutivas.",
 [("escolha", "Dentro de each List.Sum([Valor]) numa agregação de Table.Group, o que é [Valor]?", "", "A lista dos valores da coluna Valor desse grupo", ["Um único número", "A coluna Valor da tabela inteira", "O nome da coluna em texto"], "O each recebe a sub-tabela do grupo; a coluna dessa sub-tabela é uma lista, por isso se usa List.Sum."),
  ("resultado", "T tem Cidade: Lisboa, Porto, Lisboa, Lisboa. Que valor tem N para Lisboa?", "Table.Group(T, {\"Cidade\"},\n    {{\"N\",\n      each Table.RowCount(_),\n      Int64.Type}})", "3", ["1", "2", "4"], "Lisboa aparece em três linhas e o agrupamento é global, por isso N = 3."),
  ("completar", "Complete para obter o maior valor de cada grupo.", "{{\"Maior\",\n  each ___([Valor]),\n  type number}}", "List.Max", ["Table.Max", "Number.Max", "Max"], "Sobre a lista de valores do grupo usa-se List.Max."),
  ("erro", "Este código dá erro. Porquê?", "Table.Group(\n    Vendas, {\"Cidade\"},\n    {{\"Total\",\n      each Sum([Valor])}}\n)", "Não existe a função Sum; é List.Sum", ["Falta o argumento GroupKind", "Cidade tem de ser uma lista", "[Valor] não pode estar dentro de each"], "Em M as funções têm o prefixo do tipo: List.Sum, List.Max, Table.RowCount."),
  ("escolha", "Cidade tem os valores A, A, B, A. Quantos grupos devolve Table.Group com GroupKind.Local na chave Cidade?", "", "3", ["2", "1", "4"], "O agrupamento local só junta linhas consecutivas: A, A | B | A.")]))

cmds.append(C("table-pivot", "Table.Pivot", "Agrupar",
 "Transforma os valores de uma coluna em colunas novas, agregando os valores de outra coluna.",
 "Table.Pivot(table as table, pivotValues as list, attributeColumn as text, valueColumn as text, optional aggregationFunction as nullable function) as table",
 "Table.Pivot(\n    Dados,\n    {\"Móvel\", \"Fibra\", \"TV\"},\n    \"Categoria\",\n    \"Valor\",\n    List.Sum\n)",
 (["Cidade", "Categoria", "Valor"], [["Lisboa", "Móvel", 40], ["Lisboa", "Fibra", 30], ["Porto", "Móvel", 20], ["Porto", "TV", 15]]),
 (["Cidade", "Móvel", "Fibra", "TV"], [["Lisboa", 40, 30, None], ["Porto", 20, None, 15]]),
 "Obter uma matriz com as cidades em linhas e as categorias em colunas, pronta para comparar vendas.",
 "As outras colunas definem cada linha do resultado. Sem função de agregação, se houver duas linhas para a mesma combinação dá erro. A lista pivotValues tem de existir; costuma usar-se List.Distinct.",
 [("escolha", "Para que serve o argumento pivotValues?", "", "Lista os valores que passam a ser nomes de colunas", ["Lista as colunas a somar", "Lista as cidades a manter", "Define a ordem das linhas"], "Cada valor da lista (por exemplo Móvel, Fibra, TV) origina uma coluna no resultado."),
  ("resultado", "Dados tem (Cidade, Categoria, Valor): (Lisboa, Móvel, 40), (Lisboa, Móvel, 10), (Porto, Fibra, 5). Com pivotValues {\"Móvel\", \"Fibra\"} e List.Sum, qual o valor de Móvel em Lisboa?", "Table.Pivot(\n    Dados, {\"Móvel\", \"Fibra\"},\n    \"Categoria\", \"Valor\",\n    List.Sum)", "50", ["40", "10", "null"], "As duas linhas de Lisboa e Móvel são agregadas com List.Sum: 40 + 10 = 50."),
  ("completar", "Complete para obter os valores distintos de Categoria.", "Table.Pivot(\n    Dados,\n    List.Distinct(Dados[___]),\n    \"Categoria\", \"Valor\",\n    List.Sum)", "Categoria", ["\"Categoria\"", "[Categoria]", "Valor"], "Dados[Categoria] devolve a coluna como lista; List.Distinct remove repetições."),
  ("erro", "Este código dá erro, porque há duas linhas com Lisboa e Móvel. Qual é a correção?", "Table.Pivot(\n    Dados, {\"Móvel\", \"Fibra\"},\n    \"Categoria\", \"Valor\"\n)", "Acrescentar uma função de agregação, como List.Sum", ["Remover o argumento \"Valor\"", "Trocar Table.Pivot por Table.Group", "Escrever Móvel sem acento"], "Sem agregação, duas linhas para a mesma célula do resultado são ambíguas e dão erro."),
  ("escolha", "pivotValues inclui \"TV\", mas nenhuma linha de Dados tem Categoria = \"TV\". Que acontece?", "", "Existe a coluna TV com valores null", ["Dá erro", "A coluna TV não é criada", "A coluna TV fica com zeros"], "As colunas vêm da lista pivotValues; sem dados, as células ficam a null.")]))

cmds.append(C("table-unpivototherColumns".replace("C", "c", 1) if False else "table-unpivotothercolumns", "Table.UnpivotOtherColumns", "Agrupar",
 "Converte todas as colunas, exceto as indicadas, em pares atributo-valor (formato longo).",
 "Table.UnpivotOtherColumns(table as table, pivotColumns as list, attributeColumn as text, valueColumn as text) as table",
 "Table.UnpivotOtherColumns(\n    Larga, {\"Cidade\"},\n    \"Categoria\", \"Valor\"\n)",
 (["Cidade", "Móvel", "Fibra", "TV"], [["Lisboa", 40, 30, 10], ["Porto", 20, None, 15]]),
 (["Cidade", "Categoria", "Valor"], [["Lisboa", "Móvel", 40], ["Lisboa", "Fibra", 30], ["Lisboa", "TV", 10], ["Porto", "Móvel", 20], ["Porto", "TV", 15]]),
 "Passar uma tabela com um mês ou categoria por coluna a um formato com uma coluna de categoria, adequado ao modelo.",
 "A lista indica as colunas que ficam como estão, e não as que são despivotadas. As células null desaparecem do resultado. Por isso, colunas novas na origem também são despivotadas.",
 [("escolha", "O que indica a lista {\"Cidade\"}?", "", "A coluna que se mantém, sem ser despivotada", ["A coluna que vai ser despivotada", "O nome da nova coluna de atributos", "A coluna a ordenar"], "É o inverso de Table.Unpivot: aqui a lista contém as colunas que ficam fixas."),
  ("resultado", "T tem as colunas Cidade, A e B, com 3 linhas e sem nulos. Quantas linhas devolve?", "Table.RowCount(\n    Table.UnpivotOtherColumns(\n        T, {\"Cidade\"}, \"Cat\", \"V\"))", "6", ["3", "5", "9"], "Cada linha gera uma linha por coluna despivotada (A e B): 3 * 2 = 6."),
  ("completar", "Complete para manter Cidade e despivotar todas as outras colunas, incluindo as futuras.", "Table.___(\n    Larga, {\"Cidade\"},\n    \"Categoria\", \"Valor\"\n)", "UnpivotOtherColumns", ["Unpivot", "Pivot", "Transpose"], "Table.Unpivot exige listar as colunas a despivotar; UnpivotOtherColumns lista as que ficam."),
  ("erro", "O colega queria despivotar Móvel, Fibra e TV, mas Cidade é que foi despivotada. Porquê?", "Table.UnpivotOtherColumns(\n    Larga,\n    {\"Móvel\", \"Fibra\", \"TV\"},\n    \"Categoria\", \"Valor\"\n)", "A lista tem as colunas a manter, não as a despivotar", ["Falta o argumento joinKind", "Categoria já existe", "Móvel não pode ter acento"], "Com UnpivotOtherColumns, as colunas listadas ficam fixas e todas as outras (aqui Cidade) são despivotadas."),
  ("escolha", "Uma linha tem Porto com Fibra = null. O que acontece à combinação Porto e Fibra?", "", "Não aparece no resultado", ["Aparece com Valor = 0", "Aparece com Valor = null", "Dá erro"], "O despivot elimina os pares cujo valor é null.")]))

cmds.append(C("text-split", "Text.Split", "Texto e erros",
 "Divide um texto por um separador e devolve uma lista de textos.",
 "Text.Split(text as text, separator as text) as list",
 "Text.Split(\n    \"Lisboa;Porto;Faro\", \";\"\n)",
 (["Texto"], [["Lisboa;Porto;Faro"]]),
 (["Item (da lista)"], [["Lisboa"], ["Porto"], ["Faro"]]),
 "Separar um campo com vários valores, como \"Móvel;TV\" num campo de subscrições, para depois expandir para linhas.",
 "O separador é um único texto: \";,\" é procurado como sequência e não como \";\" ou \",\". Para vários separadores use Splitter.SplitTextByAnyDelimiter. O resultado é uma lista, e os itens obtêm-se com {0}.",
 [("escolha", "Que tipo de valor devolve Text.Split?", "", "Uma lista de textos", ["Uma tabela", "Um único texto", "Um registo"], "O resultado é uma lista; para a pôr numa coluna e expandir para linhas, use Table.ExpandListColumn."),
  ("resultado", "Que lista devolve esta expressão?", "Text.Split(\"a;b,c\", \";,\")", "{\"a;b,c\"}", ["{\"a\", \"b\", \"c\"}", "{\"a\", \"b,c\"}", "{\"a;b\", \"c\"}"], "O separador \";,\" é uma sequência de dois carateres e não aparece no texto, por isso não há divisão."),
  ("completar", "Complete para obter o primeiro nome.", "Text.Split(\"Ana Silva\", \" \")___", "{0}", ["{1}", "[0]", "(0)"], "Os itens de uma lista acedem-se com chavetas e índice, começando em 0."),
  ("erro", "Este código dá erro dentro de Table.AddColumn. Porquê?", "Table.AddColumn(\n    Clientes, \"Partes\",\n    each Text.Split(\n        Clientes[Nome], \" \"))", "Clientes[Nome] é uma lista; devia ser [Nome], o texto da linha", ["O separador \" \" é inválido", "Falta o tipo da coluna", "Text.Split só aceita números"], "Text.Split espera um texto. Clientes[Nome] devolve a coluna inteira como lista; dentro do each usa-se [Nome]."),
  ("escolha", "O que devolve Text.Split(\"a--b\", \"-\")?", "", "{\"a\", \"\", \"b\"}", ["{\"a\", \"b\"}", "{\"a--b\"}", "{\"a\", \"-\", \"b\"}"], "Cada separador encontrado divide o texto; entre os dois hífenes fica um texto vazio.")]))

cmds.append(C("try-otherwise", "try ... otherwise", "Texto e erros",
 "Avalia uma expressão e, se der erro, devolve em alternativa o valor indicado em otherwise.",
 "try expressão otherwise valorAlternativo",
 "Table.AddColumn(\n    Vendas, \"Valor\",\n    each try Number.FromText(\n        [ValorTexto])\n    otherwise 0,\n    type number\n)",
 (["ValorTexto"], [["40"], ["abc"], ["15"]]),
 (["ValorTexto", "Valor"], [["40", 40], ["abc", 0], ["15", 15]]),
 "Impedir que uma célula com texto inválido, como \"abc\" numa coluna de números, derrube a query inteira.",
 "O otherwise apanha todos os erros, incluindo os de programação como um nome de coluna errado, e esconde-os. Use-o em expressões pequenas. A divisão por zero não dá erro em M: devolve #infinity.",
 [("escolha", "O que devolve try expressão sem otherwise?", "", "Um registo com HasError e Value ou Error", ["O valor da expressão ou null", "Sempre true ou false", "O texto da mensagem de erro"], "O registo tem HasError e, conforme o caso, Value (sucesso) ou Error (falha)."),
  ("resultado", "Que valor devolve a expressão?", "try 1 / 0 otherwise 99", "#infinity", ["99", "0", "Erro"], "Em M a divisão de um número por zero devolve infinito, não um erro, por isso o otherwise nunca é usado."),
  ("completar", "Complete para devolver 0 quando a conversão falhar.", "each try Number.FromText([T])\n___ 0", "otherwise", ["catch", "else", "default"], "A palavra-chave que acompanha try é otherwise. O catch é outra sintaxe, que usa uma função."),
  ("erro", "A coluna ficou toda a 0 sem avisar. Qual é a causa?", "Table.AddColumn(\n    Vendas, \"V\",\n    each try [Valro] otherwise 0\n)", "[Valro] tem um erro de escrita e o otherwise esconde o erro", ["try só funciona com Number.FromText", "A coluna V já existe", "Falta type number"], "O campo inexistente dá erro, que o otherwise apanha. Por isso convém limitar o try ao menor trecho possível."),
  ("resultado", "Que valor devolve a expressão?", "(try \"a\" + 1)[HasError]", "true", ["false", "null", "\"a1\""], "Somar texto e número dá erro; o try captura-o e HasError fica verdadeiro.")]))

cmds.append(C("list-sum", "List.Sum", "Listas",
 "Soma os valores de uma lista, ignorando os null.",
 "List.Sum(list as list, optional precision as nullable number) as any",
 "List.Sum(Vendas[Valor])",
 V4, (["Total"], [[105]]),
 "Calcular o total de uma coluna, por exemplo o total de vendas, dentro de uma query.",
 "Uma lista vazia, ou só com null, devolve null e não 0; use List.Sum(...) ?? 0 se precisar de zero. Uma lista com texto dá erro, e uma tabela inteira não é uma lista.",
 [("escolha", "O que devolve List.Sum({})?", "", "null", ["0", "Erro", "Uma lista vazia"], "A soma de uma lista vazia é null. Para 0, use List.Sum({}) ?? 0."),
  ("resultado", "Que valor devolve a expressão?", "List.Sum({1, null, 4})", "5", ["null", "Erro", "14"], "Os valores null são ignorados: 1 + 4 = 5."),
  ("completar", "Complete para somar a coluna Valor da tabela Vendas.", "List.Sum(Vendas___)", "[Valor]", ["{Valor}", "(\"Valor\")", ".Valor"], "Tabela[Coluna] devolve a coluna como lista, que é o que List.Sum espera."),
  ("erro", "Este código dá erro. Porquê?", "List.Sum(Vendas)", "Vendas é uma tabela, não uma lista; devia ser Vendas[Valor]", ["Falta o argumento precision", "List.Sum só aceita inteiros", "Vendas devia estar entre aspas"], "Uma tabela não é uma lista em M. Escolha a coluna com Vendas[Valor]."),
  ("escolha", "O que devolve List.Sum({\"1\", \"2\"})?", "", "Erro", ["3", "\"12\"", "null"], "O M não converte texto em número automaticamente. A soma de textos dá erro; converta antes com Number.FromText.")]))

assert len(cmds) == 20
out = {"lang": "m", "commands": cmds}
with open("C:/Users/diasfariap/dax-m-app/content/m.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("ok", sum(len(c["questions"]) for c in cmds))
