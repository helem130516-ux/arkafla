# Tarefa: Monitoramento diário do rebanho – Fazenda ARCAFLA (Castro – PR)

Documento de passagem de contexto para outro Claude. Ele descreve a tarefa, as regras de cálculo, o modelo do PDF
aprovado, a automação diária e as preferências da usuária. Atualizado em 29/10/2026. Para instalar em outro lugar, veja `instalacao/LEIA-ME_INSTALACAO.md`.

---

## 1. Como trabalhar com a usuária

- **Responder sempre em português do Brasil**, inclusive nas mensagens de andamento.
- O nome da fazenda é **ARCAFLA**, com C. A grafia antiga "ARKAFLA" aparece só em nomes de arquivos antigos.
- **Não criar coisas novas sem pedido**: nada de colunas, indicadores ou gráficos extras. Ajustar só o que for pedido.
- O **modelo do PDF está aprovado como padrão** (seção 6). Não mudar o layout sem pedido explícito.
- Ao terminar cada mudança, mandar a **imagem da página 1** (PNG), o PDF e, quando mudar, a planilha.
  O app do celular nem sempre mostra o PDF, por isso a imagem vai junto.
- Imagens coladas no texto não chegam como arquivo. Pedir que a usuária **anexe pelo clipe**.
- **Segurança**:
  - Nunca gravar login, senha, tokens ou telefones em arquivo.
  - Nunca pedir senha no chat.
  - O login do BoviSync fica nas variáveis de ambiente `BOV_USER` e `BOV_PASS`, já cadastradas pela usuária.
  - A usuária **não vai trocar a senha**; não insistir nisso.
- O caminho pago do WhatsApp (Z-API) foi **recusado** pela usuária. O script existe, mas fica inativo.

---

## 2. Onde está tudo

- **Repositório GitHub**: `helem130516-ux/arkafla`
- **Branch de trabalho**: `claude/tender-clarke-13z0dx`. Todo o trabalho e os pushes vão para ele.
- **Notas detalhadas, com o histórico de cada decisão**: `claude/notas_analise_ARKAFLA.md`, nas seções de
  monitoramento diário e "PADRÃO DO PDF".

| Arquivo | Função |
|---|---|
| `scripts/baixa_bovisync.py` | Baixa o relatório "Zootécnico Jorge atualizado" do BoviSync (Playwright + Chromium; desde 02/11 o relatório `report_uuid=6ca8ee06680b46ad90a1f3873a1cafa5`, que tem a coluna DtIMPL) e grava `dados/zootecnico/Zootecnico_AAAA-MM-DD.xlsx`. Não sobrescreve um dia que já existe; só troca com `--substituir`. |
| `scripts/le_leite_vendido.py` | Lê o PDF "Demonstrativo das Coletas de Leite" da cooperativa e grava `dados/leite_vendido.json` (litros por dia) e `dados/coletas_leite.json`. Os PDFs ficam em `dados/leite_vendido/`. |
| `dados/analise_tanque.json` | Análises do tanque do laticínio (gordura, proteína, lactose, ST, CCS, CPP/CBT, ureia), em grupos por mensagem recebida. As imagens ficam em `dados/analise_tanque/`. |
| `scripts/monitor_diario.py` | Monta a planilha `monitoramento/Monitoramento_Diario_ARCAFLA.xlsx` só com fórmulas, nas abas Monitoramento, Análises do tanque, Parâmetros, Dados e Notas. |
| `scripts/monitor_pdf.py` | Gera `monitoramento/Monitoramento_Diario_ARCAFLA_AAAA-MM-DD.pdf`, A4 paisagem com 2 páginas. Confere que saíram exatamente 2 páginas. |
| `dados/logo_arcafla.png` | Logo da fazenda, já recortada, que aparece só na página 1. |
| `monitoramento/imagens/` | PNG das páginas, enviados à usuária. |
| `scripts/quartas_quintas.py` | Acompanhamento **fora do relatório** da produção nas quartas e quintas-feiras (dias de cio): `monitoramento/analises/Quartas_Quintas_ARCAFLA.xlsx`. Atualizado pela rotina; só enviar se a usuária pedir. |
| `scripts/envia_whatsapp.py` | Envio pelo WhatsApp via Z-API. Inativo, porque a usuária recusou. |

### Sequência para atualizar o relatório

Usar sempre `/usr/bin/python3`, o Python 3.13 que tem pandas, openpyxl, reportlab, pypdf e PIL.

```bash
/usr/bin/python3 scripts/baixa_bovisync.py              # ou salvar o Excel enviado pela usuária
/usr/bin/python3 scripts/le_leite_vendido.py [novo.pdf] # quando chegar PDF de coletas
/usr/bin/python3 scripts/monitor_diario.py
/usr/bin/python3 scripts/recalcula.py monitoramento/Monitoramento_Diario_ARCAFLA.xlsx 600     # precisa: success, 0 erros
/usr/bin/python3 scripts/monitor_pdf.py                  # precisa: 2 páginas
pdftoppm -r 130 -png monitoramento/Monitoramento_Diario_ARCAFLA_AAAA-MM-DD.pdf monitoramento/imagens/ARCAFLA_AAAA-MM-DD_pagina
```

Depois:
1. Registrar o dia nas notas.
2. Fazer commit em português e `git push -u origin claude/tender-clarke-13z0dx`.
3. Mandar à usuária a imagem da página 1, o PDF e a planilha.

---

## 3. O que a usuária manda e o que fazer com cada coisa

1. **Excel "Zootécnico Jorge atualizado"**, se ela mandar à mão.
   - A data do relatório é **ref − 1**: o BoviSync calcula idade e DEL no dia da exportação, então o relatório é do
     dia anterior. A ref sai de DtNasc + IdadeDias.
   - Salvar como `dados/zootecnico/Zootecnico_AAAA-MM-DD.xlsx`.
2. **PDF de coletas da cooperativa**: rodar `le_leite_vendido.py arquivo.pdf`.
   - A cooperativa **não lança no fim de semana**; na segunda vem tudo.
3. **Prints das análises do tanque ou PDF mensal "Resultado Análise Leite" da Castrolanda** (no PDF, ligar a data da
   análise à data de coleta do mesmo tanque pelo item DE NOVO; ácidos graxos não são usados): acrescentar um **grupo novo** em `dados/analise_tanque.json`, transcrevendo
   os valores e guardando a imagem.

**Tentativa de automatizar os itens 2 e 3 (22/10).** As análises e o PDF ficam no portal do cooperado Castrolanda
(`https://cooperado.castrolanda.coop.br/specuario-resultados-analises`; ali se entra no mês de referência e se veem
os dias).
- A usuária cadastrou `CASTROLANDA_USER` e `CASTROLANDA_PASS` nas variáveis de ambiente.
- O **servidor da Castrolanda derruba a conexão** vinda do ambiente em nuvem (o próprio castrolanda.coop.br também),
  enquanto outros sites abrem normalmente. Provavelmente é um firewall do lado deles.
- Alternativas sugeridas:
  - envio automático por e-mail pelo portal, para ler pelo conector de e-mail;
  - pedir liberação ou API ao TI da Castrolanda.
- Até lá, a usuária manda os arquivos pelo clipe.

---

**Cuidados com os dados (aprendidos em outubro/2026):**
- **Pesagens:** conferir sempre a mediana de Leite ÷ Leite7 nas vacas do tanque (normal ≈ 1,0).
  - Em 25/10 deu 0,42, porque as ordenhas entraram incompletas no BoviSync.
  - A pedido da usuária, a coluna Leite de 25/10 foi trocada, vaca a vaca, pela de 26/10. O original ficou em
    `dados/zootecnico_original/` e o registro em `dados/correcoes_leite.json`.
  - **Não rodar `--substituir` em 25/10.**
- **"Rodar de novo com os partos lançados":** baixar numa cópia separada e levar ao relatório oficial **só**
  DtÚltParto e LACT dos animais com parto até o dia do relatório (feito em 27/10: brincos 5945, 3693 e 4723).
- **Saltos grandes:** conferir no arquivo bruto antes de enviar. Exemplos já vistos:
  - lote de IATF cruzando os 35 dias (vazias com IA > 35 d);
  - diagnóstico de prenhez (24 novilhas em 28/10);
  - tratamento em lote (32 entradas no lote 10 em 26/10);
  - secagem (22 vacas para o lote 7 em 27/10).
- **Portal Castrolanda:** recusa conexão da nuvem; PDF das coletas e análises continuam vindo pela usuária.

## 4. Regras dos indicadores (planilha e PDF)

- **10 dias mais recentes como colunas** e indicadores como linhas, mais a coluna "Média 10 dias" e a coluna
  "Variação (último − anterior)".
  - A variação é **arredondada às casas exibidas**: o que aparece como "= 0" fica sem cor.
  - A coluna "Melhor" indica o sentido bom: ↑ bom quando sobe, ↓ bom quando desce, 0 bom perto de zero, vazio sem
    sentido definido. Ela decide a cor verde ou vermelha da variação.
- **Machos fora de tudo** (StatRepro = Male); nem todos são cadastrados.
- **Lote 20 conta como lote 2, e lote 30 como lote 3.**
- **Em lactação** = lotes 1–6 e 10; **desde 03/11/2026 também o lote 7** (antes era o das secas). O lote 10 é
  tratamento, com leite descartado. **Tanque** = lactação menos o lote 10 (lotes 1–7). **Secas**: desde 03/11/2026
  ficam no lote 15.

### Adultas (LACT > 0)

- **Rebanho e movimentação**:
  - vacas adultas, vacas em lactação, em lactação no tanque, lote 10 e vacas secas;
  - paridas há até 21 dias;
  - partos: contados pela DtÚltParto do relatório **mais recente**, porque o parto pode ser lançado com atraso;
  - saída de adultas;
  - lote 10: entradas, saídas e saldo;
  - DEL médio da lactação (a linha "DEL médio dos lotes 1 a 6" foi retirada em 02/11).
- **Produção**:
  - produção média nas últimas 24 h com DP entre parênteses;
  - ECM;
  - produção média dos lotes 1 a 6, cada uma com DP;
  - média do tanque, de primíparas e de multíparas;
  - vacas com leite < 20 kg no tanque;
  - vacas com pesagem e % com leitura de leite.
- **ECM** = prod × (0,327 + 0,1295·G + 0,0765·P), com G e P da **análise do tanque**, que substitui os valores do
  DairyPlan.
- **Leite**:
  - "Leite Total dia DairyPlan" é a soma dos lotes 1–6, em kg.
  - **"Leite comercializado no dia"** vem da cooperativa, em litros, e é **mostrado em kg** (litros × 1,032).
    **Usar sempre "comercializado", nunca "vendido".** É a soma dos volumes por **data de coleta**.
  - Ficam fora a data de emissão do PDF (e as posteriores) e a última data de coleta de cada PDF, porque podem estar
    incompletas.
  - "Diferença DairyPlan × comercializado" = (DP − comercializado) ÷ comercializado, em kg: o
    comercializado é **convertido de litros para kg × 1,032** (parâmetro P_DENSIDADE), por decisão da usuária em 22/10.
  - A diferença diária oscila conforme o horário das coletas (ex.: a coleta das 23h é praticamente leite do dia
    seguinte).
  - **Média do período** (pedido da usuária em 11/11/2026): (soma do DP − soma do comercializado) ÷ soma do
    comercializado, só nos dias com coleta. É a coluna "Média" dessa linha na planilha, o "dif. méd." do gráfico e o
    **valor grande do cartão "DairyPlan × comercializado"** (sem selo "vs ontem"; embaixo "média de dd/mm a dd/mm
    (N dias)" e "méd./dia: DP × comercializado kg").
  - Leite descartado do lote 10 e % do leite produzido que foi descartado.
- **Análise do tanque**:
  - Todas as análises de uma mesma mensagem formam um grupo, ponderado pelo volume de cada tanque.
  - O grupo vale a partir da primeira data de coleta e continua valendo até chegar o próximo.
- **Reprodução**:
  - Gestantes = DDP ≥ 1, sem DNB. % gestantes = gestantes ÷ (adultas − DNB).
  - DEL > 150 não gestantes (sem DNB) e a % sobre as vacas em lactação.
  - DNB (StatRepro DNB ou Dry DNB) fica fora dos indicadores de reprodução.
  - DEL > 70 sem IA (NumIAs = 0, sem DNB).
  - Inseminadas (Bred) e Vazias com IA há mais de 35 dias. A última inseminação é a **mais recente entre DATA da IA
    e DtIMPL** (data do implante de embrião, coluna incluída em 02/11/2026).

### Jovens (LACT = 0)

- Total; animais com < 3 meses; nascidas há até 7 dias; **% de fêmeas nascidas ÷ partos (últimos 7 dias)** = fêmeas
  com idade ≤ 7 dias ÷ partos (DtÚltParto) nos últimos 7 dias (criada em 02/11; machos fora, pois nem todos são
  cadastrados).
- Novilhas gestantes; novilhas > 15 meses não gestantes.
- Novilhas Bred e Vazias com IA há mais de 35 dias.

---

## 5. Automação diária (Routine)

- **Routine ativa**: `trig_01Ebntwen6FKHeU9uyxqdMZi`, "Monitoramento diário ARCAFLA (nesta conversa)".
  - Roda todo dia às **10h48 (America/Sao_Paulo)**, **dentro da conversa principal**, que já tem permissão de
    gravação no repositório.
  - Passos:
    1. `git pull` do branch.
    2. Baixar do BoviSync.
    3. Rodar `le_leite_vendido.py`, `monitor_diario.py`, `recalc.py` e `monitor_pdf.py`, e gerar os PNG.
    4. Conferir números estranhos.
    5. Mandar ao celular a imagem da página 1, o PDF e a planilha.
    6. Registrar nas notas, fazer commit e push.
    7. Escrever um resumo de 4 a 6 linhas.
- **Atualização da tarde**: `trig_01NS4miGnNSiY4d6HbGKRdUq`, todo dia às **15h53**, na conversa principal
  (pedido da usuária em 23/10).
  - Desde 25/10 roda em **modo aviso**: baixa o BoviSync numa cópia separada, compara e só avisa. **Não troca o
    relatório oficial.**
  - Motivo: o BoviSync é uma foto do momento. O download da tarde do dia D (gravado como D−1) já traz os
    movimentos de D, como secagens e entradas no lote 10, e os jogaria no dia errado.
  - Os partos não precisam disso: são contados pela DtÚltParto do relatório mais recente e entram sozinhos no
    dia certo no relatório seguinte.
  - A usuária ainda não respondeu se quer "desliga", "só aviso" ou "sim, só partos" (atualizar só
    DtÚltParto e LACT).
- **Routine antiga**: `trig_016TMVvrfCBFKNtTAUKUc2Jd`, **desativada** em 22/10 (não apagada).
  - Ela abria uma sessão nova a cada dia, e essa sessão nascia sem permissão de gravação no GitHub.
  - Em 22/10 o push falhou com 403. Para gravar, ela precisava que a usuária aprovasse o "Add Repo" no app, o que
    não funciona às 11h sem ninguém olhando.

## 6. PADRÃO DO PDF (aprovado pela usuária)

- **Página e cores**:
  - A4 paisagem, **2 páginas**.
  - Cor principal cinza-escuro `#2E3338`; fundo da página `#F3F4F5`; caixas brancas com **cantos arredondados**.
  - Fonte Liberation Sans, com DejaVu para as setas.
- **Cores dos lotes**: L1 amarelo `#EDA100`, L2 azul `#2A78D6`, L3 vermelho `#E34948`, L4 verde `#008300`,
  L5 roxo `#6250D6`, L6 laranja `#EB6834`, L7 rosa `#D6409F` (desde 03/11).
- **Séries dos gráficos**: azul `#2A78D6`, laranja `#EB6834`, verde `#1BAF7A`.

### Página 1 (painel)

1. **Cabeçalho escuro arredondado**:
   - Logo à esquerda, numa faixa branca.
   - Título **"Monitoramento diário"**, sem "ARCAFLA" no título.
   - Subtítulo "Rebanho · N dia(s): dd/mm a dd/mm"; à direita, "Dados de dd/mm/aaaa".
2. **6 cartões**: Vacas em lactação · Produção 24 h (kg/vaca) · DairyPlan × comercializado ·
   Gestantes (sem DNB) · Em tratamento (lote 10) · Vazias com IA há > 35 dias.
   - **Grade fixa**: título, valor, média e linha extra nas mesmas alturas.
   - Título e valor com **um só tamanho para os 6**.
   - Faixa lateral na cor do juízo: verde melhorou, vermelho piorou, cinza neutro.
   - Selo arredondado de **largura fixa** com a variação, e "vs ontem" centrado embaixo dele, na linha da
     "média 10 dias".
   - Linha extra com o número em negrito: no tanque, ECM, vacas gestantes, leite descartado, inseminadas > 35 d.
   - Sparkline embaixo, terminando alinhada à borda do selo.
3. **Gráficos da linha de cima**:
   - **Produção por vaca nos últimos dias**: azul = produção 24 h, verde = ECM. Área suave e valores em cada ponto;
     curva monotônica, que não ultrapassa os dados.
   - **Produção por lote** no último dia: barras arredondadas nas cores dos lotes, com ± DP.
4. **Gráficos da linha de baixo**:
   - **Leite DairyPlan × comercializado**: azul/verde, em mil kg, com a linha **"dif."** de % por dia embaixo
     das datas. A linha alterna em duas alturas quando não cabe.
     **Desde 11/11/2026 (pedido da usuária): média acumulada** — cada ponto é a média do 1º dia do período até
     aquele dia (DairyPlan em todos os dias; comercializado só nos dias com coleta) e a "dif." é Σ DP ÷ Σ
     comercializado − 1 até aquele dia; o último ponto da dif. é igual ao cartão.
   - **Vacas com leite abaixo de 20 kg**: barras, último dia em destaque.
   - **Vacas gestantes (% sem DNB)**.
   - **Atrasos reprodutivos**: vazias IA > 35 d e DEL > 150 não gestantes.
   - Subtítulos **sem** "bom quando sobe/cai".
   - Em gráficos estreitos, datas são puladas conforme a largura, mantendo sempre a última.
5. **Quadro "⚠ Atenção hoje"**: os 6 indicadores que mais pioraram, em duas colunas.

### Página 2 (tabela completa)

- Cabeçalho "Monitoramento diário · Tabela completa dos indicadores", sem logo.
- Tabela ocupando a largura toda, sem sobra de espaço, com números maiores.
- Cabeçalho da tabela escuro; o último dia em azul.
- Blocos à esquerda: Rebanho e movimentação, Produção por vaca, Leite produzido e entregue, Qualidade do leite do
  tanque, Reprodução, Recria.
- **Linhas dos lotes 1–6** no tom claro da cor do lote, com marca colorida à esquerda.
- **Linha "Leite comercializado no dia" em destaque**: marca verde, fundo verde-claro e números em negrito.
- Variação com fundo verde ou vermelho-claro; "= 0" sem cor.
- Rodapé "Como ler" e "página N de 2".

---

## 7. Pontos em aberto

1. Confirmar se o push da rotina passou a funcionar (primeira execução na conversa principal: 23/10).
2. Automatizar o PDF de coletas e as análises do tanque (portal Castrolanda bloqueia o acesso; ver seção 3).
3. Cadastro a corrigir no DairyPlan/BoviSync:
   - 4 vacas "Bred" sem DATA da IA (brincos 5557, 3291, 5541, 5791).
   - A 5791 tem a 1ª IA com 16 DEL, o que parece erro de lançamento.
4. O teste do PDF com 10 dias (o máximo) ainda não foi feito. Com 8 dias está ok, em 2 páginas.
5. A imagem da análise do tanque de 21/10 não foi arquivada: os valores foram transcritos, mas falta o arquivo.

---

## 8. Últimos números (relatório de 28/10/2026)

- Lactação: 1.648 vacas. Lote 10: 66 animais (12 entradas, 10 saídas).
- Produção 24 h: 44,6 kg/vaca; ECM 45,6. Vacas < 20 kg: 48. DairyPlan: 70.000 kg.
- Partos de 28/10: 4 no relatório (mais 2 lançados à tarde, que entram no relatório seguinte).
- Novilhas gestantes: 547 (+20). Vazias com IA > 35 d: 66.
- Leite comercializado até 27/10 (68.233 kg, +2,9%); média de 10 dias −0,6%.


## Consumo (OneFeed) e ruminação (SenseHub) por lote – desde 04/12/2026 (aprovado pela usuária: "assim ficou perfeito")
- Coleta: `python3 scripts/baixa_alimentacao.py [7|30]` → `dados/alimentacao.json` (só leitura nos dois sistemas).
  - OneFeed (https://onemilc.com, `FEED_USER`/`FEED_PASS`; a variável de e-mail está com "2" no lugar do "@" e o
    script corrige em memória): relatório Consumo de Alimento → MS real por vaca (fornecido − sobra, como o sistema
    calcula), MN por vaca, Sobras (kg MN) e Contagem, por lote e dia.
  - SenseHub (https://st.scrdairy.com, `SENSEHUB_USER`/`SENSEHUB_PASS`/`SENSEHUB_FARM`): Grupos → grupo →
    Consistência → ruminação média diária do grupo (min/dia). Grupos = lotes.
- NÃO entram na planilha principal nem na página 2 (pedido da usuária: "somente guardar o histórico em outra
  pasta"): histórico em monitoramento/historico/Consumo_Sobra_Ruminacao_ARCAFLA.xlsx (scripts/historico_alimentacao.py;
  abas Consumo de MS, Sobra, Ruminação e Tudo; médias dos lotes 1–7 ponderadas pelas vacas).
- PDF página 1: gráfico "Produção por lote" com MS kg / Sobra / Rum. min / Ofeg. min embaixo de cada barra e, no
  título, as médias dos lotes 1–7 e a taxa de saúde do SenseHub (só o valor do dia; sem histórico no sistema).
- Contagem de vacas: a usuária quer sempre a do BoviSync. No OneFeed os lotes 1–8, 10, 13, 14, 15, 16 estão
  vinculados ao HMS (sincronização automática ~06h31); 17, 20 e 30 sem vínculo.
- Cargas do OneFeed (opção c, o Claude corrige): água faltando → previsto da receita; carga de um lote sem baixa →
  100% do carregado; carga dividida → programado de cada lote; sempre encerrar; carga repetida no mesmo trato →
  baixa em só uma; primeira vez listar e aplicar só com o ok. Sobras com erro de digitação (ex.: 3.500 em vez de
  350) → avisar a usuária.

- "Atenção hoje" (página 1): até 3 avisos de alimentação por lote – ruminação caiu ≥ 30 min, ofegação subiu ≥ 30 min ou
  consumo de MS caiu ≥ 10% em relação à média dos 7 dias anteriores do lote (base: correlações de 04/12, ver
  monitoramento/analises/Correlacoes_ARCAFLA.pdf; refazer com `python3 scripts/correlacoes.py`).
