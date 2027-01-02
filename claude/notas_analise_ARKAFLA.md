# Notas de análise – Qualidade do Leite ARKAFLA (2026)

**Preferência do usuário:** responder sempre em português.

## Sessão de 30/09/2026

**Dados recebidos:** os 9 Relatórios 2.2 da APCBRH, salvos em `dados/apcbrh/R22_AAAA-MM-DD.xlsx`:
02/02, 17/02, 11/03, 17/04, 19/05 e 18/06 (REB 47238); 17/07, 14/08 e 18/09 (REB 70105).
- O arquivo "r22_janeiro.xlsx" é o controle de 02/02/2026. Não existe controle com data em janeiro.
- O registro de mastite clínica não foi anexado. Os 773 tratamentos saíram do painel publicado
  (DATA.m) e estão em `dados/mastite_clinica.json`.

**Conferências:**
- Em todos os controles, Σ(prod × CCS) ÷ Σ prod bate com a "MÉDIA CCS TANQUE" e o nº de linhas bate com o "No ANIMAIS".
- A reclassificação (`scripts/processa_controles.py`) é idêntica ao painel publicado nos 13.798 registros:
  classe, controles seguidos, recorrente, queda, CCS anterior, lote, DEL, produção e parto.
- As inconsistências conhecidas se confirmam:
  - partos alterados nas mesmas 11 vacas;
  - 9 registros com CCS 9.998;
  - partos em branco entre 6 e 32 por controle.

**Decisões:**
- Queda de produção: compara com o registro anterior da mesma lactação, mesmo que a vaca tenha faltado ao controle anterior (regra do painel).
- CCS antes: último controle com data ≤ início do tratamento. Retratamento ≤ 21 dias: bate 100% com o painel.
- CCS depois: sem a coluna RETORNO original não dá para refazer. Com o retorno = data final + carência, 30 dos 773 casos divergem do painel. É preciso reanexar o registro.

**Resultados-chave (18/09/2026, n = 1.628):**
- CCS estimada do tanque sem o lote 10: 309, contra 341 em 14/08.
- "MÉDIA CCS TANQUE" APCBRH: 325, contra 367.
- Vacas com CCS ≥ 200: 29,5% (481 vacas), o pior valor do ano. O melhor foi 23,8%, em 11/03.
- Base da classificação: 1.438 vacas.
  - Sadias: 61,8% (889).
  - Novas infecções: 11,7% (168). Taxa de NI: 15,9%, ou 13,6% por 30 dias.
  - Crônicas: 18,2% (262). Permanência: 68,8%.
  - Recuperadas: 8,3% (119).
- Recorrência: 49,4% (83 das 168 NI), a maior do ano.
- CCS elevada em ≥ 3 controles seguidos: 190 vacas.
- Cura no período seco: 61,1%. Nova infecção no período seco: 15,1%.

**Entregáveis nesta sessão:**
- Painel (https://claude.ai/artifact/EVFuJezbrx7guHZUvu4MAP): já tinha os 9 controles, com dados idênticos. Não foi republicado.
- Relatório Docs: já cobre fev–set/2026, com os números conferidos.
- Planilha: `scripts/gera_planilha.py` gera o xlsx com fórmulas, mas o recálculo no LibreOffice passou de 10 min.
  - Só a aba Dados já passa de 5 min.
  - Causa provável: as fórmulas em cadeia linha a linha nas 13,8 mil linhas.
  - Próximo passo: tirar a cadeia de "Já teve elevada" e "Seguidos" ou usar valores com fórmula de conferência.
- PDF: o usuário pediu para não gerar.

**Pendências:**
- Cultura microbiológica.
- CCS real do tanque (laticínio).
- Registro de mastite original, com a coluna RETORNO.
- ~~Confirmação da APCBRH sobre REB 47238 → 70105~~ — confirmada em 01/10/2026 (ver abaixo).

## Painel – novo visual do "Painel do mês" (30/09/2026, versão 6)
- Os 4 indicadores principais ganharam cartões com tendência em todos os controles:
  - CCS estimada do tanque sem o lote 10;
  - % de vacas com CCS ≥ 200;
  - % de novas infecções;
  - % de crônicas.
- Os outros 8 indicadores ficaram em cartões compactos, com a variação indicada por seta e sinal, não só pela cor.
- Faixas de CCS e classificação sanitária: faixa de composição de 100% mais barras com marcador do controle anterior e variação.
- Blocos novos:
  - "Lotes: vacas com CCS ≥ 200", com linha da média do rebanho e o lote 10 hachurado;
  - "10 maiores contribuições para a CCS do tanque (sem o lote 10)", com simulação (estimativa). Clicar na vaca abre o histórico dela.
- Dica flutuante (tooltip) em todas as barras.
- Corrigido o "−0,0 p.p." que aparecia quando não havia variação.
- Cópia local do painel em `painel/painel_qualidade_ARKAFLA.html`. O script de alteração é `scripts/patch_painel_mes.py`.

## Culturas microbiológicas 2026 (30/09/2026, painel versão 7)
**OnFarm** (`dados/OnFarm_2026.pdf` → `dados/cultura_onfarm_2026.json`)
- Gráfico com o nº de resultados com agente por mês, de out/25 a set/26 (setembro parcial, impresso em 11/09).
- Total: 634 resultados. Staph não aureus 29,8% (189), Strep. agalactiae/dysgalactiae 29,7% (188), Outros Gram-pos 14,5%, Prototheca/Levedura 8,0% (51, com pico de 17 em ago/26), Staph. aureus 5,0%.
- Transcrevi os rótulos e conferi cada total mensal pelo comprimento da barra.
- Ambiguidade: no PDF, Outros Gram-pos e Staph não aureus têm a mesma cor, assim como Klebsiella e Strep. uberis. Separei esses agentes pela ordem em que aparecem empilhados.
- Os dados não trazem vaca nem antibiograma, e o gráfico não mostra as amostras sem crescimento.

**LabVet (Carambeí)** (`dados/cultura_labvet/LabVet_AAAA-MM-DD.xlsx` → `dados/cultura_labvet.json`, script `scripts/le_cultura_labvet.py`)
- 5 boletins: 24/07, 29/07, 03/08, 15/09 e 22/09. Total de 136 amostras por vaca e quarto, com grau (G1–G3, em 66 amostras) e lote.
- 25 amostras sem crescimento (18%) e 25 com 2 agentes.
- Agentes: Staphylococcus sp. 31, Strep. dysgalactiae 26, Strep. bovis 21, Prototheca 13, E. coli 11, Streptococcus sp. 10, Corynebacterium 10, Strep. uberis 5, Serratia 3, S. aureus 2, e 1 cada de Levedura, Klebsiella, Trueperella e Bacillus.
- Sem antibiograma.
- 8 amostras não se ligam aos controles: vacas 3544, 2825, 3192, 3479 e 4046, e as identificações "Emilia", "Nivea" e "Original". A 5759 veio como "POOL".
- Na vaca 4985, a cultura de 15/09 no PE (E. coli) difere das de 24/07 e 29/07 (Staphylococcus sp., mais Prototheca em 29/07).

**Painel**
- Nova aba "Cultura": seção LabVet por vaca (agentes, CCS antes/depois, classe, tratamento ±7 dias, filtros por agente e boletim) e seção OnFarm mensal (barras por grupo em nº ou %, culturas × tratamentos, tabela completa).
- O "Histórico da vaca" passou a listar as culturas da vaca. O "Relatório do mês" traz o resumo das culturas do intervalo.

## Registro de mastite original (MASTITE_2026.xlsx) – 30/09/2026, painel versão 8
- Aba 2026: 773 tratamentos, iguais aos do painel (vaca, início, data final, carência e quartos).
  - Com a coluna RETORNO, a "CCS depois" (1º controle após o retorno) bate 100% com o painel. A pendência "30 casos divergem" está resolvida.
  - Retorno − (data final + carência): 1 dia em 728 casos, 0–2 dias em 756, e 17 casos fora disso (datas inconsistentes). 7 casos têm retorno antes da data final ou data final antes do início.
- Outras abas lidas (`scripts/le_registro_mastite.py` → `dados/registro_fazenda.json`):
  - HIPERQUERATOSE 26: escore de 01/05/2026 por quarto (1–4) e sujidade, 1.540 vacas.
    - Em 19/05, pelo pior quarto, as vacas com CCS ≥ 200 eram 20,6% no escore 1, 20,5% no 2, 28,0% no 3 e 51,9% no 4.
    - NI (19/05 + 18/06): 10,7%, 8,7%, 13,0% e 29,1%.
    - Em 18/09: escore 4 com 54% das vacas com CCS ≥ 200 (49 de 90) e NI de 35% (15 de 43). Rebanho: 29,5% e 15,9%.
  - SECAGEM: 1.330 secagens (2024–2026), 589 em 2026. Produtos principais: Mamyzin-A e Ciprolac Vaca Seca. Não comparar produtos.
  - DOENÇAS GERAL: 187 registros de 01/07 a 25/08/2026; 70 de mastite com tratamento sistêmico, fora do registro intramamário.
  - Abas 2023, 2024 e 2025 e Plan1 (histórico) não foram usadas.
- Painel:
  - "Painel do mês" ganhou o bloco "Hiperqueratose × CCS" (% ≥ 200 e taxa de NI por escore, no controle selecionado).
  - O "Histórico da vaca" mostra o escore de hiperqueratose, as secagens e os tratamentos sistêmicos.

## Antibiograma e painel automatizado (01/10/2026, painel versão 9)
**Antibiograma LabVet** (`dados/antibiograma/LabVet_ATB_AAAA-MM-DD.xlsx` → `dados/antibiograma.json`, script `scripts/le_antibiograma.py`)
- 2 boletins: coletas de 15/09 (12 isolados) e 22/09 (7 isolados). Cada isolado testado contra 16 antibióticos.
- Os 19 isolados batem com a cultura do mesmo boletim (nº da amostra, vaca e agente).
- % sensível em todos os isolados:

| Antibiótico | % sensível |
|---|---|
| Amoxi + clavulânico | 95% |
| Marbofloxacina | 79% |
| Amoxicilina | 74% |
| Gentamicina | 58% |
| Cefalexina | 53% |
| Ceftiofur | 32% |
| Tetraciclina | 32% |
| Penicilina | 26% |
| Neomicina | 16% (13 resistentes) |
| Estreptomicina | 0% (13 resistentes) |

- Intramamários × antibiograma (princípio ativo a confirmar com o veterinário):
  - Mastjet (tetraciclina + neomicina), 246 tratamentos em 2026: tetraciclina 32% e neomicina 16% sensíveis.
  - Spectramast (ceftiofur): 32% sensível.
- Resultado in vitro, com poucos isolados: só para orientar a conversa com o veterinário.

**Aliases dos boletins** (`dados/aliases_vacas.json`, informado pela fazenda em 01/10): Emilia = 1571, Nivea = 100, Original = 101.
- Ficam 5 amostras sem ligação com os controles: 3544, 2825, 3192, 3479 e 4046.

**Como atualizar a cada novo envio** (o painel agora é montado por script):
1. Salvar o arquivo na pasta certa:
   - controle APCBRH: `dados/apcbrh/R22_AAAA-MM-DD.xlsx`;
   - registro de mastite: `dados/MASTITE_2026.xlsx`;
   - cultura LabVet: `dados/cultura_labvet/LabVet_AAAA-MM-DD.xlsx`;
   - antibiograma: `dados/antibiograma/LabVet_ATB_AAAA-MM-DD.xlsx`;
   - novo apelido de vaca: `dados/aliases_vacas.json`.
2. Rodar `python3 scripts/monta_painel.py`. Ele lê tudo, gera o DATA (`scripts/gera_data_painel.py`) e aplica os patches sobre `painel/base_original.html`.
3. Publicar `painel/painel_qualidade_ARKAFLA.html` no mesmo link.
- Conferido: o DATA gerado pelo script é idêntico ao publicado antes (9 controles, 13.798 registros, 773 tratamentos).
- O OnFarm (PDF de gráfico) continua manual: transcrever para `dados/cultura_onfarm_2026.json`.

## Mapa de pagamento do laticínio – CCS/CPP reais do tanque (01/10/2026, painel versão 10)
- Arquivo: `dados/mapa_leite/mapa_2026-09.pdf` (Pool Leite, mês 09/2026, emitido em 01/10/2026). Script `scripts/le_mapa_leite.py` → `dados/mapa_leite.json`.
  - Lê cada célula pela posição no PDF. Lê vários mapas; o mais recente substitui o mesmo tanque/mês/período.
- Conteúdo: 4 tanques, até 4 períodos por mês, de jul/26 a set/26. São 42 análises de CCS, CPP, gordura, proteína, sólidos e ureia, com o volume de cada período.
  - Faltam períodos: tanque 1 jul 1º; tanque 3 jul 1º; tanque 4 jul 4º, ago 1º e set 1º.
  - CPP só vai até o 1º período de setembro.
- CCS real (média ponderada pelo volume) × controle APCBRH do mês:

| Mês | CCS real | Estimativa sem lote 10 | APCBRH com lote 10 |
|---|---|---|---|
| jul/26 | 250 | 290 (17/07) | 329 |
| ago/26 | 260 | 341 (14/08) | 367 |
| set/26 | 332 | 309 (18/09) | 325 |

  - Em set/26, o real subiu acima da estimativa.
  - Picos de setembro: tanque 4 com 512 (2º período) e tanque 1 com 410 (1º período).
- Médias do mapa: "Média Pagto" CCS 276,21 (POOL 221,62); CPP 10,54 (POOL 9,1).
  - A CCS de 276,21 fica perto da média geométrica dos 3 meses (276,6), mas o mapa não informa o critério.
- Prêmio de CCS em 09/2026: 3,09% (R$ 0,0664/L, R$ 137.888,90). Prêmio de CPP: 5,96%. Preço final: R$ 3,0279/L.
- CPP: tanque 2, jul 1º período = 338 (o único acima de 100); tanques 3 e 4 entre 30 e 36 em julho.
- Painel: nova aba "Tanque (laticínio)". O "Painel do mês" mostra a CCS real do mês do controle ao lado da estimativa, sempre separadas.
- Próximos meses: salvar o novo mapa em `dados/mapa_leite/mapa_AAAA-MM.pdf` e rodar `scripts/monta_painel.py`.

## REB 47238 → 70105 confirmado (01/10/2026)
- A fazenda informou que a APCBRH confirmou: houve mudança no código do produtor. É o mesmo rebanho.
- A análise já tratava os controles de 02/02 a 18/06 (REB 47238) e de 17/07 em diante (REB 70105) como uma série única. Nada muda nos números.

## Monitoramento diário do rebanho (15/10/2026)
- Fonte: relatório zootécnico diário "Zootécnico Jorge atualizado DD-MM-AAAA.xlsx"; a data do arquivo é a do nome.
- Relatórios guardados em `dados/zootecnico/Zootecnico_AAAA-MM-DD.xlsx`; mesma data substitui.
- `python3 scripts/monitor_diario.py <novo.xlsx>` guarda o relatório e refaz
  `monitoramento/Monitoramento_Diario_ARKAFLA.xlsx` (10 dias mais recentes em colunas, indicadores em linhas,
  variação último − anterior). A aba Dados leva 11 dias (o 11º serve às comparações com o dia anterior).
  Depois rodar o recalc.py (11 dias ≈ 1 min, ~390 mil fórmulas, ~7,7 MB).
- Itens definidos pelo usuário (versão 2):
  - Adultos (LACT > 0): vacas adultas; em lactação (lotes 1–6 e 10); DEL médio; produção média 24 h;
    média dos lotes 1 a 6; lote 10 (tratamento); leite vendido (entrada, `dados/leite_vendido.json`,
    virá de PDF); gestantes (DDP ≥ 1); DEL > 150 não gestantes; DNB (+ Dry DNB); DEL > 70 com NumIAs = 0;
    começaram a lactação, saída de adultos e entradas/saídas/saldo do lote 10 (comparação por brinco com o
    relatório anterior).
  - Jovens (LACT = 0): totais; ≥ 3 meses (90 d); novilhas gestantes; > 15 meses (456 d) não gestantes, sem machos.
- Comparações validadas com dias simulados (entradas/saídas conhecidas) e valores conferidos com pandas.
- 14/10/2026: 1.856 adultas, 1.652 em lactação, DEL 188, 43,3 kg/vaca, 57 no lote 10, 988 gestantes,
  274 com DEL > 150 vazias, 59 DNB, 16 com DEL > 70 sem IA; jovens 2.114, novilhas atrasadas 69.
- Versão 3 (15/10/2026): voltaram os indicadores da 1ª versão como blocos "Complementar" (rebanho, produção do
  tanque, reprodução das vacas em lactação e das novilhas, animais por lote). Nova aba "Produção por lote":
  um lote por linha (1 a 6, 10 e todas em lactação), média e desvio padrão amostral por dia (SUMPRODUCT, sem
  fórmula matricial); conferidos com pandas (std, ddof = 1).
- PDF de uma página (A4 retrato) a cada atualização: `python3 scripts/monitor_pdf.py` depois do recalc →
  `monitoramento/Monitoramento_Diario_ARKAFLA_AAAA-MM-DD.pdf` (data do último dia). Testado com 10 dias: cabe em
  uma página; o script falha se passar de uma.
- Fluxo diário: monitor_diario.py <novo.xlsx> → recalc.py → monitor_pdf.py → commit.
- Versão 4 (15/10/2026): a aba/quadro "Produção por lote" saiu. O desvio padrão agora fica na mesma célula da
  média, entre parênteses ("43,6 (10,1)"), nas linhas de produção média geral e dos lotes 1 a 6 (texto via
  FIXED; a coluna Var. compara só as médias). PDF com letra 6,8 e "média (DP)" em 5,6.
- Versão 5 (15/10/2026): saíram os blocos de reprodução complementar (vacas e novilhas) e "Animais por lote";
  o restante dos complementares foi integrado em só duas seções, Adultas e Jovens.
  - Machos (StatRepro = Male) fora de todos os números (coluna auxiliar Fêmea na aba Dados).
  - DNB (DNB e Dry DNB) fora de todos os indicadores de reprodução; só a contagem de DNB os mostra.
  - % gestantes = gestantes (DDP ≥ 1, sem DNB) ÷ (adultas − DNB): 988 ÷ 1.797 = 55,0% em 14/10.
  - % DEL > 150 não gestantes = não gestantes sem DNB ÷ vacas em lactação: 224 ÷ 1.652 = 13,6%.
  - Jovens: "< 3 meses" (IdadeDias < 90) em vez de ≥ 3 meses: 245 em 14/10. Jovens fêmeas: 1.905.
  - Conferido com pandas; recálculo de 10 dias ficou mais lento (≈ 2–3 min).
- Versão 6 (15/10/2026):
  - Saíram a média de leite 7 dias, Youngstock e novilhas em reprodução.
  - Entrou o % de vacas com leitura de leite: com Leite > 0 ÷ vacas dos lotes 1 a 6 (97,0% em 14/10).
  - "Leite total do dia (tanque)" passou a se chamar "Leite Total dia DairyPlan". Logo abaixo vêm o leite
    vendido e a diferença % = (DairyPlan − vendido) ÷ vendido.
  - Nova coluna "Média N dias" com a média dos dias exibidos. Nas linhas média (DP), é a média das médias diárias.
  - PDF em A4 paisagem, só com o título no cabeçalho.
- Leite vendido: "Demonstrativo das Coletas de Leite" (Oracle Reports, LEI0275), lido por
  `python3 scripts/le_leite_vendido.py <pdf>`.
  - Soma o Volume (litros) por Data Coleta, não pela data de recepção.
  - Confere a soma com o "Total Período" do PDF.
  - Grava em `dados/leite_vendido.json` e guarda o PDF em `dados/leite_vendido/`; um PDF novo substitui as datas que traz.
  - PDF de 15/10/2026 12:13: 32 coletas, de 30/09 a 14/10, total de 1.020.426 L.
  - 14/10: 70.310 L vendidos contra 67.643 kg no DairyPlan, diferença de −3,8% (kg contra litros, sem conversão).
  - A última data de coleta de cada PDF pode estar incompleta; o próximo PDF a corrige.
- Fluxo diário: le_leite_vendido.py <pdf> → monitor_diario.py <xlsx> → recalc.py → monitor_pdf.py → commit.
- Versão 7 (15/10/2026): análises do tanque do laticínio (mensagens de WhatsApp com Ref. coleta DD/MM T-n).
  - Transcritas à mão para `dados/analise_tanque.json`; a imagem fica em `dados/analise_tanque/`.
  - Primeira imagem: 04/10 T-2 e T-3, 05/10 T-1 e T-4. Cada uma casa com exatamente uma coleta (mesmo dia e
    tanque) no Demonstrativo. `le_leite_vendido.py` passou a gravar o detalhe das coletas em
    `dados/coletas_leite.json`.
  - Nova aba "Análises do tanque": média geral por data de coleta, ponderada pelo volume do tanque (média
    simples se faltar volume). 05/10: gordura 3,33%, proteína 3,40%, ST 12,43%, CCS 277, CPP 8, ureia 13,4.
  - Cada dia do monitoramento usa a última análise com data de coleta ≤ dia e repete até chegar uma nova.
    Gordura e proteína do tanque substituíram as médias do DairyPlan.
  - Leite ECM = produção média 24 h × (0,327 + 0,1295 × G% + 0,0765 × P%) (Sjaunja et al., 1990):
    44,1 kg em 14/10.
- Versão 8 (15/10/2026), pedido do usuário: as análises de uma mesma mensagem (campo "grupo" em
  analise_tanque.json) contam como uma só coleta. 04/10 e 05/10 viraram um grupo único: 4 tanques, 134.757 L,
  gordura 3,44%, proteína 3,39%, ST 12,54%, CCS 261, CPP 11, ureia 13,4. Vale a partir de 04/10 (primeira coleta
  do grupo) até chegar um grupo novo. ECM em 14/10: 44,7 kg.
- Versão 9 (15/10/2026): o relatório ganhou a coluna "DATA da IA" (última inseminação).
  - O arquivo veio sem data no nome ("Zoot_cnico_Jorge_atualizado_1.xlsx"), mas as outras 21 colunas são
    idênticas às do relatório de 14/10. Por isso substituiu `Zootecnico_2026-10-14.xlsx`.
  - Atenção: 41 vacas têm DATA da IA = 15/10/2026 num relatório de 14/10. Para elas, dias desde a IA = −1;
    não afeta a regra de > 35 dias.
  - Novos indicadores (dias desde IA = data do relatório − DATA da IA; parâmetro P_DIAS_IA = 35; sem DNB).
    Em 14/10:
    - Adultas: Bred ou Dry Bred com IA há > 35 dias = 20; Vazia com IA há > 35 dias = 81.
    - Jovens: Bred com IA há > 35 dias = 3; Vazia com IA há > 35 dias = 2.
  - Dias de relatórios sem a coluna ficam vazios nessas linhas.

## Atualização 16/10/2026
- Zootécnico "Zoot_cnico_Jorge_atualizado_2.xlsx", sem data no nome: IdadeDias = 14/10 + 1 em todos os animais,
  portanto relatório de 15/10/2026 (`Zootecnico_2026-10-15.xlsx`). 3.962 animais; 8 saíram, nenhum entrou.
- Coletas: PDF emitido em 16/10/2026 às 14:02 (35 coletas, Total Período 1.120.394 L conferido).
  - 15/10: 64.939 L (coletas 15/10 10:34 T-2 e 18:05 T-3).
  - 16/10: 35.029 L, ainda parcial.
- 15/10:
  - 1.652 vacas em lactação; 62 no lote 10 (5 entradas, 0 saídas).
  - 44,7 kg/vaca (ECM 46,2).
  - DairyPlan 70.126 kg contra 64.939 L vendidos, diferença de +8,0%.
  - Vazias com IA há > 35 dias caíram de 81 para 50: 31 delas foram inseminadas em 15/10 e viraram Bred.
- Análises do tanque, segunda mensagem (recebida em 16/10, "Pool Leite": "Análise de Parâmetros de Qualidade"):
  - Tanques: 12/10 T-2 e T-3; 13/10 T-1 e T-4. Formam um grupo que vale a partir de 12/10; 132.982 L.
  - O formato traz lactose (nova linha e coluna) e chama a CPP de CBT. A ureia vem com "%", mas foi tratada na
    mesma escala das mensagens anteriores (mg/dL).
  - Média ponderada pelo volume: gordura 3,65%, proteína 3,39%, lactose 4,70%, ST 12,72%, CCS 251, CBT 15,
    ureia 12,7.
  - Cada item é ponderado só pelos tanques que têm valor; no grupo de 04/10 a lactose fica vazia.
  - ECM: 14/10 = 45,9 e 15/10 = 47,4 kg (gordura mais alta que no grupo de 04/10).
- Zootécnico "_3" ("ajuste de dados"): mesmo dia do "_2" (DtNasc + IdadeDias = 16/10, a data de exportação;
  os dados são de 15/10). Substituiu `Zootecnico_2026-10-15.xlsx`.
  - Diferenças em relação ao "_2": coluna nova DtÚltParto, 12 bezerros novos (nascidos de 14 a 16/10) e partos
    lançados (8 vacas com DEL reiniciado; novilhas que pariram passaram a adultas).
  - Regra observada: a data de exportação do DairyPlan é o dia seguinte ao do relatório. Por isso aparecem
    IA e parto com data D+1 no relatório do dia D.
  - "Vacas que começaram a lactação" agora é contada pela DtÚltParto: adultas com parto depois da data do
    relatório anterior e até a data do relatório. Relatórios sem a coluna continuam com a comparação por brinco.
  - 15/10: 3 partos; 1.666 vacas em lactação; 105 paridas há ≤ 21 dias.
  - Os 4 partos datados de 16/10 entram no relatório de 16/10.

## Atualização 17/10/2026 – relatório direto do BoviSync
- Com a rede liberada para bovisync.farm, `scripts/baixa_bovisync.py` baixa o relatório "Zootécnico Jorge
  atualizado" (https://bovisync.farm/report/CTBOCW) e grava `dados/zootecnico/Zootecnico_AAAA-MM-DD.xlsx` no
  mesmo formato do Excel.
  - Login por BOV_USER e BOV_PASS, variáveis de ambiente nunca gravadas em arquivo.
  - A grade do site depende de um aviso por SSE que não chega pelo proxy. O script consulta
    `/api/report/data/item` até as colunas ficarem READY e busca cada coluna em `/api/report/data/fetch`,
    de dentro da página.
  - Status vêm em inglês: Preg → Prenha, Fresh → Fresca, Open → Vazia; os demais são iguais.
  - Data do relatório = DtNasc + IdadeDias − 1. Baixado em 17/10, portanto relatório de 16/10 (3.974 animais).
- Leite vendido: `le_leite_vendido.py` agora refaz os totais com todos os PDFs guardados e ignora coletas com
  data igual ou posterior à emissão do PDF (dia incompleto). 16/10 tinha só 35.029 L e saiu até chegar o
  próximo PDF.
- 16/10:
  - 4 partos; lote 10 com 7 entradas e 15 saídas (54 vacas).
  - Produção média 44,2 kg (ECM 46,8). DairyPlan 69.517 kg.
  - Vazias com IA há > 35 dias: 78. São +33 vacas inseminadas em 10/09 que completaram 36 dias.
- Leite vendido: a cooperativa não lança coletas no fim de semana. O PDF de coletas chega na segunda-feira;
  até lá as linhas "Leite vendido" e "Diferença DairyPlan × vendido" ficam em branco a partir de 16/10.

## Atualização 19/10/2026
- Zootécnico "Zoot_cnico_Jorge_atualizado_18-10.xlsx": registrado como 18/10, conforme o nome e o usuário.
  Atenção: DtNasc + IdadeDias = 18/10. Pela regra dos arquivos anteriores (exportação = dia seguinte) seria 17/10;
  provavelmente foi exportado no próprio dia 18. 17/10 ficou sem relatório.
- Coletas: PDF emitido em 19/10 às 09:56 (40 coletas, Total Período 1.290.251 L).
  - Dias completos: 16/10 = 68.815 L, 17/10 = 72.071 L, 18/10 = 64.000 L.
- 18/10:
  - Diferença DairyPlan 69.898 kg × vendido 64.000 L = +9,2%. Em 16/10 foi +1,0%.
  - Lote 10 com 48 vacas (0 entradas, 6 saídas). 1 parto entre 17 e 18/10.
  - Produção 44,0 kg (ECM 46,6). Vazias com IA há > 35 dias: 83.
- Rotina diária (trig_016TMVvrfCBFKNtTAUKUc2Jd): em 18/10 parou sem BOV_USER e BOV_PASS no ambiente; falta
  cadastrar os secrets. `baixa_bovisync.py` agora não sobrescreve um dia que já existe (opção `--substituir`).
- Correção (usuário, 19/10): o arquivo "atualizado_18-10" tem dados de 17/10. A regra vale sempre: data do
  relatório = DtNasc + IdadeDias − 1, ou seja, o dia anterior à exportação.
  - Ficou `Zootecnico_2026-10-17.xlsx`.
  - O "atualizado_5", recebido em 19/10 com referência 19, virou `Zootecnico_2026-10-18.xlsx`.
- 17/10: DairyPlan 69.898 kg × vendido 72.071 L = −3,0%; lote 10 com 48 vacas.
- 18/10:
  - DairyPlan 69.890 kg × vendido 64.000 L = +9,2%.
  - 1.674 vacas em lactação; lote 10 com 47 (0 entradas, 1 saída); 0 partos.
  - 43,8 kg/vaca (ECM 46,4). Vacas com < 20 kg: 70 (eram 56).
  - Gestantes: 997 (+19). DNB: 63 (+4). Vazias com IA há > 35 dias: 94.
- "atualizado_6" (19/10, "dados com os partos corretos"): é o relatório de 18/10 com os partos atrasados
  lançados (5 vacas paridas em 17/10, 1 em 18/10, 1 em 19/10) e 6 bezerros novos. O leite é igual.
  Substituiu `Zootecnico_2026-10-18.xlsx`.
- Regra nova de partos: contados pela DtÚltParto do relatório mais recente, no dia do parto (depois do relatório
  anterior e até o dia). Assim, lançamentos atrasados corrigem os dias anteriores.
  - Partos: 15/10 = 3, 16/10 = 4, 17/10 = 6 (antes 1), 18/10 = 1.
  - 18/10: 1.675 vacas em lactação, 188 secas, 991 gestantes.

## Atualização 20/10/2026
- Zootécnico "atualizado_7" (referência 20/10, portanto relatório de 19/10).
  - Lotes novos 20 e 30, com vacas vindas dos lotes 2 e 3. Pedido do usuário: o lote 20 conta como lote 2 e o
    30 como lote 3 (`LOTE_EQUIV` em `monitor_diario.py`, aplicado na carga).
  - Lote 2 = 2 + 20: 55,2 kg (DP 9,8), 212 vacas. Lote 3 = 3 + 30: 54,0 kg (DP 11,5), 220 vacas.
- Coletas: PDF emitido em 20/10 às 10:10 (42 coletas). 19/10 = 69.462 L; DairyPlan 69.506 kg, diferença +0,1%.
- 19/10:
  - 8 adultas saíram do relatório (6 DNB, mais 5814 do lote 1 e 3445 do lote 6, as duas Bred). 1.664 em lactação.
  - Lote 10 com 42 vacas (9 entradas, 14 saídas). 1 parto.
  - 43,6 kg/vaca (ECM 46,2). Vazias com IA há > 35 dias: 97.

## Atualização 21/10/2026 – nome ARCAFLA e novo visual
- O usuário pediu "ARCAFLA" em vez de "ARKAFLA" nas saídas. Arquivos renomeados para
  `monitoramento/Monitoramento_Diario_ARCAFLA*.xlsx/pdf`; a rotina também foi atualizada. O repositório e os
  nomes antigos das notas continuam como estão.
- Novo visual ("melhore a gestão visual e deixe mais didático"):
  - Planilha:
    - Blocos: Rebanho e movimentação · Produção por vaca · Leite produzido e entregue · Qualidade do leite do
      tanque · Reprodução; jovens = Recria.
    - Coluna "Melhor" (↑ bom quando sobe, ↓ bom quando desce, 0 bom perto de zero).
    - Variação verde quando melhora e vermelha quando piora (formatação condicional pela coluna Melhor).
  - PDF:
    - Painel com 6 cartões: valor, seta de melhora/piora, média e minigráfico. São vacas em lactação,
      produção 24 h + ECM, DairyPlan × vendido, % gestantes, lote 10 e vazias com IA há > 35 dias.
    - Tabela com coluna lateral de blocos, seta colorida na variação e legenda "Como ler".
- Dados:
  - Zootécnico "atualizado_8" = 20/10 (referência 21/10).
  - Coletas: PDF emitido em 21/10 às 14:31. Regra nova: a última data de coleta de cada PDF também fica de fora
    (20/10 tinha uma coleta só, 28.826 L, e daria diferença falsa de +139%).
- Análises do tanque (print de 21/10, imagem não chegou ao ambiente; valores transcritos):
  - 17/10 T-3 e T-2; 18/10 T-4 e T-1. Ureia do T-1 = 9,7, informada pelo usuário.
  - Grupo válido a partir de 17/10: gordura 3,37%, proteína 3,38%, CCS 243, CBT 19, ureia 12,4.
- 20/10:
  - 1.646 vacas em lactação (−18); lote 10 com 32 (0 entradas, 10 saídas); 2 partos.
  - 43,5 kg/vaca (ECM 44,4). Lote 6 caiu para 21,9 kg; vacas com < 20 kg: 77.
  - Gestantes: 54,6%. Vazias com IA há > 35 dias: 97.
- Envio por WhatsApp (pedido do usuário: mandar o relatório do WhatsApp dele para o Cleverson):
  `scripts/envia_whatsapp.py` usa o Z-API, com o WhatsApp do usuário conectado por QR Code.
  - Envia um resumo em texto (`/send-text`) e o PDF (`/send-document/pdf`, em base64).
  - Variáveis de ambiente: ZAPI_INSTANCE, ZAPI_TOKEN, ZAPI_CLIENT_TOKEN (opcional) e WPP_DESTINO.
  - Precisa liberar api.z-api.io na rede. A rotina roda o envio (passo 10) só quando as variáveis existem.
  - Os endpoints seguem o padrão do Z-API, mas não foram conferidos na documentação, porque o site estava
    bloqueado. Confirmar no primeiro teste.
- PDF redesenhado (21/10, pedido do usuário: letra maior, mais visual, menos informação, nova aparência, cor
  principal cinza-escuro #2E3338). Agora tem 2 páginas, A4 paisagem:
  - Página 1: cabeçalho escuro; 6 cartões; quadros de produção por vaca + ECM nos dias exibidos, produção por lote
    (barras com ± DP), leite DairyPlan × vendido, vacas com leite < 20 kg (pedido do usuário; 20 kg ≈ 19,4 L),
    % gestantes e atrasos reprodutivos (vazias com IA > 35 d e DEL > 150 não gestantes); quadro
    "Atenção hoje" com os 6 indicadores que mais pioraram. Não há gráfico do lote 10 (o usuário pediu para tirar).
  - Página 2: tabela completa com letra ~7,5 pt e legenda.
  - Cores dos dados: azul #2A78D6, laranja #EB6834, verde-água #1BAF7A, validadas pelo validate_palette.js; todos
    os gráficos têm rótulos com valores. A planilha também usa o cinza-escuro.
- Cores de identidade dos lotes (definidas pela fazenda em 21/10): lote 1 amarelo #EDA100, lote 2 azul #2A78D6,
  lote 3 vermelho #E34948, lote 4 verde #008300, lote 5 roxo #6250D6, lote 6 laranja #EB6834. Validadas com o
  validate_palette.js: aviso de daltonismo entre verde e vermelho (ΔE 7,2) e amarelo com contraste baixo, por isso
  o nome do lote vai sempre escrito junto.
  - PDF: barras do gráfico "Produção por lote" e marca colorida nas linhas de lote da tabela.
  - Planilha: borda grossa colorida à esquerda das linhas "Produção média do lote N".
- Visual moderno no PDF (21/10, pedido do usuário):
  - Cantos arredondados em cabeçalho, cartões, quadros de gráfico, "Atenção hoje" e tabela.
  - Fundo da página #F3F4F5 com cartões brancos separados.
  - Linhas suaves com interpolação monotônica (Fritsch–Carlson), que não ultrapassa os valores reais.
    A Catmull-Rom foi descartada porque criava vales falsos.
  - Área clara sob a série principal (produção e % gestantes); ponto destacado só no último dia.
  - Grade tracejada; barras com cantos arredondados.

### 21/10/2026 – logo no PDF
- Logo da fazenda (enviada pelo usuário) recortada sem a margem branca e salva em `dados/logo_arcafla.png` (900×535).
- Aparece só no cabeçalho da página 1, numa faixa branca à esquerda (altura 46 pt). Se o arquivo não existir, o PDF sai sem logo.

### 21/10/2026 – cartões e título do PDF
- Os 6 cartões da página 1 foram redesenhados: faixa lateral na cor do juízo (verde melhorou, vermelho piorou, cinza
  neutro), valor grande (encolhe se não couber), selo arredondado com a variação "vs ontem", "média 10 dias",
  linha extra com o número em negrito e a sparkline embaixo. Altura 82 pt; gráficos de cima reduzidos para 158 pt.
- Título do cabeçalho: "Monitoramento diário" (sem "ARCAFLA"; a logo identifica a fazenda). Página 2:
  "Monitoramento diário · Tabela completa dos indicadores".

## PADRÃO DO PDF (aprovado pelo usuário em 21/10/2026; atualizado no mesmo dia)
Este é o modelo oficial do PDF diário. Não mudar o layout sem pedido do usuário. Versão de referência: commit
`a2c809e` (branch claude/tender-clarke-13z0dx).
- A4 paisagem, 2 páginas. Cor principal cinza-escuro (#2E3338), fundo da página #F3F4F5, cantos arredondados.
- Página 1:
  - Cabeçalho com a logo (`dados/logo_arcafla.png`) e o título "Monitoramento diário".
  - 6 cartões: faixa do juízo, valor grande, selo "vs ontem", média 10 dias, linha extra e sparkline.
    - Os 6 seguem a mesma grade: título, valor, média e linha extra nas mesmas alturas.
    - Título e valor têm um só tamanho para os 6: o maior que cabe no cartão mais apertado.
    - O selo tem largura fixa, encostado à direita; "vs ontem" fica centrado embaixo dele, na linha da média.
    - A sparkline termina alinhada à borda direita do selo.
  - Gráficos: produção por vaca (azul = produção, verde = ECM, com valores) e produção por lote (cores dos lotes, ± DP).
  - Gráficos: DairyPlan × comercializado (azul/verde, mil kg/L, com a linha "dif." %), vacas < 20 kg, % gestantes e atrasos
    reprodutivos.
  - Quadro "⚠ Atenção hoje".
- Página 2: tabela completa ocupando a página toda; linhas dos lotes no tom claro da cor do lote; último dia em azul.
- Cores dos lotes: L1 amarelo, L2 azul, L3 vermelho, L4 verde, L5 roxo, L6 laranja.
- Subtítulos dos gráficos sem "bom quando sobe/cai".
- Leite comercializado em kg (litros × 1,032; parâmetro P_DENSIDADE). Termo "leite comercializado" (nunca "vendido"). Na página 2, a linha "Leite comercializado no dia" fica em destaque:
  marca verde, fundo verde-claro e números em negrito.
- A variação é arredondada às casas exibidas, então "= 0" fica sem cor.

### 21/10/2026 – revisão de erros
- Recálculo sem erros (362 mil fórmulas). Os indicadores de 20/10 foram refeitos à parte com pandas a partir do
  arquivo bruto e bateram todos: lactação, tanque, lote 10, produção e DP por lote, < 20 kg, gestantes, DNB,
  DEL > 150, DEL > 70 sem IA e jovens.
- Corrigido: a variação agora é arredondada às casas exibidas (ROUND na fórmula). Antes, uma variação que aparecia
  como "= 0" (ex.: lote 5 −0,04 kg; % leitura −0,05 p.p.) ainda era pintada de verde ou vermelho e podia entrar no
  "Atenção hoje".
- Vazias com IA > 35 d em 15/10 = 50 (81 → 50 → 78) está certo pelo arquivo bruto. É um lote de IATF cruzando os
  35 dias.
- Cadastro (DairyPlan/BoviSync): 4 vacas "Bred" sem DATA da IA (brincos 5557, 3291, 5541 e 5791) ficam fora de
  "Inseminadas com IA > 35 d". A 5791 tem a 1ª IA com 16 DEL: conferir.
- A diferença DairyPlan × vendido compara kg com L sem conversão (decisão anterior). Com densidade de 1,032, os kg
  viram ~3% menos litros.

### 21/10/2026 – "leite comercializado"
- Onde aparecia "vendido" agora aparece "comercializado": planilha, PDF (cartão, gráfico, legenda, tabela) e resumo
  do WhatsApp. Os nomes de arquivos (`dados/leite_vendido.json`, `scripts/le_leite_vendido.py`) não mudaram.
- Na página 2, a linha "Leite comercializado no dia" ficou em destaque: marca verde à esquerda (o mesmo verde do
  gráfico), fundo verde-claro na linha toda e números em negrito. Na legenda, "verde = leite comercializado (L)".

### 21/10/2026 – alinhamento dos cartões
- Antes, o título "DairyPlan × comercializado" passava da borda, o selo e o "vs ontem" mudavam de lugar em cada
  cartão, e valor e título tinham tamanhos diferentes. Agora tudo segue uma grade fixa (ver PADRÃO DO PDF).

### 21/10/2026 – teste da rotina e datas nos gráficos estreitos
- Conferido para a rotina das 11h:
  - BOV_USER e BOV_PASS cadastradas; o login funcionou na execução de 21/10.
  - Bibliotecas, fontes, LibreOffice e pdftoppm estão instalados, e a logo está versionada.
  - Uma cópia nova do branch gerou a planilha sem erros e o PDF com 2 páginas.
- A simulação com 8 dias mostrou datas encavaladas nos gráficos estreitos e a linha "dif." apertada. Correções:
  - eixo_x calcula o passo pela largura do rótulo (a última data sempre aparece).
  - Na faixa "dif.", se os textos não cabem lado a lado, eles alternam em duas linhas.
  - Testado com 8 dias: 2 páginas. O teste com 10 dias não foi feito (interrompido pelo usuário).

### 22/10/2026 – coletas (PDF emitido em 22/10 às 10:16)
- Completa 20/10: 62.438 L (duas coletas, às 19:54 e às 20:03). DairyPlan 68.881 kg, diferença +10,3%.
- Atenção: a coleta de 19/10 às 23:19 (34.821 L) é praticamente leite de 20/10. Pela regra combinada (soma por
  data de coleta), ela conta em 19/10. Por isso a diferença diária oscila (+9,2% em 18/10, +10,3% em 20/10).
  Pela média dos dias, a diferença fica em torno de +3%.
- 21/10 (35.380 + 36.584 L até agora) fica para o próximo PDF.

### 22/10/2026 – relatório de 21/10
- Rotina das 10h49: baixou, gerou e enviou ao celular, mas o push falhou (403, o repositório não está nas fontes
  da rotina). O 21/10 foi baixado de novo nesta sessão e salvo aqui.
- 21/10:
  - Lactação: 1.650 (+4); lote 10: 41 (+16 entradas / −7 saídas).
  - Produção: 43,8 kg (ECM 44,7). Vacas < 20 kg: 57 (−20). Partos: 7. DNB: 65 (+6).
  - DairyPlan: 69.121 kg; comercializado de 21/10 ainda pendente.
- "Vazias com IA > 35 d" caiu de 97 para 38: 55 vacas foram reinseminadas (IATF) com data de IA de 22/10 (o
  BoviSync baixado às 11h já inclui o lançamento da manhã). Outras 4 foram para DNB.

### 22/10/2026 – correção da rotina (push 403)
- Causa: a rotina abria uma sessão nova por dia, sem o repositório autorizado. O push dava 403, e o add_repo com
  push esperava a usuária aprovar no app.
- Correção: nova Routine `trig_01Ebntwen6FKHeU9uyxqdMZi`, às 10h48, rodando dentro da conversa principal (que tem
  permissão de gravação). A antiga, `trig_016TMVvrfCBFKNtTAUKUc2Jd`, foi desativada, não apagada.

### 22/10/2026 – comercializado em kg
- A usuária decidiu: o leite comercializado é convertido para kg (litros × 1,032, parâmetro P_DENSIDADE na aba
  Parâmetros). A diferença DairyPlan × comercializado passa a ser kg × kg.
- Efeito: a diferença média caiu de +3,1% para −0,1%. Por dia, 20/10 foi de +10,3% para +6,9% e 19/10 de +0,1%
  para −3,0%.

### 23/10/2026 – rotina automática (relatório de 22/10)
- Primeira execução da rotina dentro da conversa principal: baixou, gerou, enviou e salvou.
- 22/10:
  - Lactação: 1.651 (+1); lote 10: 44 (+4 entradas / −1 saída).
  - Produção: 44,8 kg (+1,0); ECM 45,8. Vacas < 20 kg: 50 (−7).
  - DairyPlan: 70.379 kg. Vazias com IA > 35 d: 31 (−7). DNB: 65.
- Partos em 22/10 = 0. O arquivo bruto não tem nenhum parto (DtÚltParto) nem nascimento com data de 22/10; deve ser
  lançamento ainda não feito. Como os partos são contados pelo relatório mais recente, o dia se corrige sozinho
  quando forem lançados.
- Leite comercializado de 21 e 22/10: pendente (falta o PDF da cooperativa).

### 23/10/2026 – coletas (PDF emitido em 23/10 às 11:45) e BoviSync baixado de novo
- Leite comercializado de 21/10: 71.964 L = 74.267 kg. DairyPlan 69.121 kg, diferença −6,9%. 22/10 fica para o
  próximo PDF.
- A pedido da usuária, o BoviSync foi baixado de novo à tarde (`--substituir`, relatório de 22/10) para pegar os
  partos lançados depois.
  - Partos de 22/10: 0 → 4. Partos de 21/10: 7 → 8.
  - Nascidas até 7 dias: 21. Lactação: 1.655. Lote 10: 39 (4 entradas, 6 saídas). Produção: 44,8 kg; ECM 45,8.
  - DairyPlan: 70.513 kg.

### 23/10/2026 – atualização da tarde
- A usuária aprovou uma segunda execução diária por volta das 16h: Routine `trig_01NS4miGnNSiY4d6HbGKRdUq`, às
  15h53, na conversa principal.
- Ela baixa o BoviSync de novo com `--substituir`, para pegar partos lançados depois das 11h, gera tudo de novo e só
  envia e salva se algum número mudou.
- Teste de gravação da rotina (sessão nova com add_repo push): OK.

### 24/10/2026 – rotina automática (relatório de 23/10)
- Primeira vez com os 10 dias completos (14/10 a 23/10). Planilha sem erros; PDF com 2 páginas.
- 23/10:
  - Lactação: 1.660 (+5); lote 10: 44 (+5 entradas, 0 saídas).
  - Produção: 44,6 kg (−0,2); ECM 45,6. Vacas < 20 kg: 44 (−8). Partos: 2.
  - DairyPlan: 70.955 kg.
- Vazias com IA > 35 d: 31 → 60 (+29). Todas as 29 que entraram estão como Vazia, com a última IA há exatamente
  36 dias. É um lote de IATF de 17/09 cruzando os 35 dias, não erro.
- Leite comercializado de 22 e 23/10: pendente (falta o PDF da cooperativa).
- Atualização da tarde (24/10, 15h53), relatório de 23/10:
  - Lote 10: 44 → 48 (entradas 5 → 9). No tanque: 1.616 → 1.612.
  - Vacas < 20 kg: 44 → 43. DairyPlan: 70.955 → 70.949 kg. Leite descartado: 564 → 570 kg.
  - Inseminadas > 35 d: 25 → 24. Partos sem mudança (2).

### 25/10/2026 – rotina automática (relatório de 24/10, sábado)
- Janela agora de 15/10 a 24/10 (10 dias; o 14/10 saiu). Planilha sem erros; PDF com 2 páginas.
- 24/10:
  - Lactação: 1.660 (=); lote 10: 48 (0 entradas / 0 saídas).
  - Produção: 44,7 kg; ECM 45,6. Vacas < 20 kg: 42. Partos: 3. DNB: 63 (−2).
  - DairyPlan: 70.604 kg.
- **Achado – a atualização da tarde desloca eventos de um dia para o anterior:**
  - O BoviSync é uma foto do momento do download. O download das 15h53 do dia D (gravado como relatório de D−1) já
    traz os lançamentos da manhã e da tarde de D.
  - Exemplo: as 3 vacas paridas em 24/10 (DtÚltParto 24/10; brincos 6223, 5195, 5277) já estavam Frescas, nos lotes
    1, 3 e 10, no "relatório de 23/10" baixado às 15h53 de 24/10. As 4 entradas a mais no lote 10 desse download
    eram, provavelmente, movimentos de 24/10. Por isso 24/10 aparece com 0 entradas e 0 saídas e com a lactação igual.
  - Os partos não são afetados, porque já são contados pela DtÚltParto do relatório mais recente: o atraso de
    lançamento se corrige sozinho no dia seguinte, mesmo sem a atualização da tarde.
  - Recomendação feita à usuária: desligar a atualização da tarde ou limitá-la. Aguardando a decisão.

### 26/10/2026 – coletas (PDF emitido em 26/10 às 10:21)
- Completa de 22 a 24/10:
  - 22/10: 68.408 L = 70.597 kg; DairyPlan 70.513, diferença −0,1%.
  - 23/10: 70.089 L = 72.332 kg; DairyPlan 70.949, diferença −1,9%.
  - 24/10: 71.876 L = 74.176 kg; DairyPlan 70.604, diferença −4,8%.
- Média dos 10 dias: −0,8%.
- 25/10 fica para o próximo PDF.

### 26/10/2026 – rotina automática (relatório de 25/10, domingo)
- **Produção de 25/10 incompleta no BoviSync/DairyPlan:**
  - Leite 24 h médio de 20,6 kg (normal ~45); total DairyPlan de 32.674 kg (normal ~70.000).
  - Em todas as vacas, o leite do dia veio com mediana de 42% do Leite7 (no dia 24/10 era 103%). Faltam ordenhas de
    25/10 na importação, não é queda real.
  - Baixado de novo às 10h56: igual. Enviado à usuária com aviso.
  - A Leite7 também caiu (43,8 → 40,4) porque inclui esse dia parcial.
  - Corrigir com novo download quando as ordenhas entrarem.
- Demais números de 25/10 (corretos):
  - Lactação: 1.672 (+12). No tanque: 1.626. Lote 10: 46 (0 entradas, 2 saídas). Secas: 196 (−9).
  - Partos: 10. Nascidas até 7 dias: 28. DNB: 67 (+4). Vazias com IA > 35 d: 68 (+8). Gestantes: 982 (54,5%).
- Leite comercializado de 25/10: pendente (próximo PDF).

### 27/10/2026 – correção das pesagens de 25/10, relatório de 26/10 e coletas
- **Correção pedida pela usuária:**
  - "desconsiderar as pesagens de ontem, pq houve erro de leitura; usar as de hoje para ontem".
  - A coluna Leite de `Zootecnico_2026-10-25.xlsx` foi trocada, vaca por vaca (pelo brinco), pela Leite de
    `Zootecnico_2026-10-26.xlsx`. O original ficou em
    `dados/zootecnico_original/Zootecnico_2026-10-25_pesagem_com_erro.xlsx`, e o registro em
    `dados/correcoes_leite.json`.
  - Efeito em 25/10: produção 20,4 → 45,7 kg; DairyPlan 32.674 → 73.529 kg.
  - **Não rodar `baixa_bovisync.py --substituir` para 25/10**, senão o erro volta.
- **Relatório de 26/10** (baixado às 9h21, antes da rotina; a rotina das 10h48 vai encontrar o arquivo e parar):
  - Lactação: 1.666 (−6). No tanque: 1.603 (−23).
  - Lote 10: 63 (+32 entradas, −15 saídas). As 32 entradas vieram de todos os lotes (10 do lote 5), com DEL de 7
    a 409, a maioria prenhes; parece um tratamento em lote. Leite descartado: 1.533 kg (2,1%).
  - Produção: 45,7 kg; ECM 46,7. Vacas < 20 kg: 44. Partos: 2. Saída de adultas: 6.
  - DairyPlan: 72.719 kg.
- **Coletas (PDF emitido em 27/10 às 9:20):** 25/10 = 70.175 L = 72.421 kg × DairyPlan 73.529 kg (corrigido),
  diferença +1,5%. 26/10 fica para o próximo PDF.

### 28/10/2026 – rotina automática (relatório de 27/10)
- Pesagens normais (Leite/Leite7 com mediana de 1,10). Planilha sem erros; PDF com 2 páginas.
- 27/10:
  - Lactação: 1.644 (−22); secas: 218 (+22). Secagem de 22 vacas prenhes para o lote 7, já vista na comparação
    da tarde de 27/10.
  - Lote 10: 64 (+1 entrada / 0 saídas); leite descartado 1.503 kg (2,1%).
  - Produção: 44,7 kg (−1,0); ECM 45,6. Vacas < 20 kg: 47. DairyPlan: 70.217 kg.
  - Partos: 0, ainda sem lançamento com data de 27/10. Corrige sozinho no próximo relatório se for lançado depois.
- Leite comercializado de 26 e 27/10: pendente (próximo PDF).
- Coletas (PDF emitido em 28/10 às 11:02): 26/10 = 70.702 L = 72.964 kg × DairyPlan 72.719 kg, diferença −0,3%.
  Média dos 10 dias: −0,3%. 27/10 fica para o próximo PDF.
- Partos de 27/10, a pedido da usuária ("rodar novamente já com os partos lançados"):
  - O BoviSync foi baixado às 11h36 de 28/10 numa cópia separada. No relatório oficial de 27/10 foram levados **só**
    DtÚltParto e LACT dos animais com parto até 27/10: brincos 5945 (novilha, LACT 0 → 1), 3693 e 4723.
  - Lotes e demais colunas ficaram iguais, para não trazer os movimentos de 28/10 para 27/10.
  - Partos de 27/10: 0 → 3. Adultas: 1.862 → 1.863. Jovens: 1.912 → 1.911.
  - O original ficou em `dados/zootecnico_original/Zootecnico_2026-10-27_antes_partos.xlsx` e o registro em
    `dados/correcoes_leite.json`.
  - Já há 4 partos lançados com data de 28/10 (novilhas 6063, 6185, 6209, 6234); entram no relatório de 28/10.

### 29/10/2026 – rotina automática (relatório de 28/10)
- Pesagens normais (mediana Leite/Leite7 de 1,10). Planilha sem erros; PDF com 2 páginas.
- 28/10:
  - Lactação: 1.648 (+3). Lote 10: 66 (12 entradas / 10 saídas); leite descartado 1.684 kg (2,3%).
  - Produção: 44,6 kg; ECM 45,6. Vacas < 20 kg: 48. DairyPlan: 70.000 kg.
  - Partos: 4 (novilhas 6063, 6185, 6209, 6234).
  - Vazias com IA > 35 d: 66 (−6). DEL > 70 sem IA: 7 (−3).
- Novilhas gestantes: 527 → 547 (+20). 24 novilhas passaram de Bred para gestantes, com DDP de 27 a 33 dias, o que
  indica diagnóstico de gestação em 28/10.
- Leite comercializado de 27 e 28/10: pendente (próximo PDF).
- Coletas (PDF emitido em 29/10 às 15:13): 27/10 = 66.117 L = 68.233 kg × DairyPlan 70.217 kg, diferença +2,9%.
  Média dos 10 dias: −0,6%. 28/10 fica para o próximo PDF.

### 30/10/2026 – rotina automática (relatório de 29/10)
- Pesagens normais (mediana Leite/Leite7 de 1,10). Planilha sem erros; PDF com 2 páginas.
- 29/10:
  - Lactação: 1.652 (+4). Lote 10: 65 (0 entradas / 1 saída); leite descartado 1.679 kg (2,3%).
  - Produção: 44,7 kg; ECM 45,7. Vacas < 20 kg: 46. DairyPlan: 70.317 kg. Partos: 2.
- Os partos de 28/10 foram de 4 para 6 sozinhos (os 2 lançados à tarde), sem precisar trocar o relatório. Isso
  confirma que a contagem pela DtÚltParto do relatório mais recente corrige os atrasos.
- Leite comercializado de 28/10: 70.987 kg (−1,4%). 29/10 pendente.

### 31/10/2026 – rotina automática (relatório de 30/10)
- Pesagens normais (mediana Leite/Leite7 de 1,09). Planilha sem erros; PDF com 2 páginas.
- 30/10:
  - Lactação: 1.657 (+5). No tanque: 1.607 (+20).
  - Lote 10: 50 (9 entradas / 24 saídas). As 24 saídas voltaram todas para o lote 6, provavelmente o fim do
    tratamento em lote de 26/10. Leite descartado: 1.373 kg (1,9%).
  - Produção: 44,9 kg; ECM 45,9. Vacas < 20 kg: 56 (+10). DairyPlan: 70.380 kg. Partos: 2.
- Vazias com IA > 35 d: 67 → 93 (+26).
  - 25 são vazias com a última IA há exatamente 36 dias (lote de IATF de 24/09 cruzando os 35 dias).
  - 1 passou de Prenha para Vazia com IA há 71 dias: possível perda gestacional, vale conferir.
- Leite comercializado de 29 e 30/10: pendente.

### 01/11/2026 – rotina automática (relatório de 31/10, sábado)
- Planilha sem erros; PDF com 2 páginas. Mediana Leite/Leite7 de 1,11 no geral.
- **Lote 1 provavelmente com erro de registro de leite:**
  - As mesmas 221 vacas foram de 45,1 para 56,5 kg em um dia.
  - Leite/Leite7 mediana de 1,43 (nos outros lotes, 1,08–1,12). Razão 31/10 ÷ 30/10 por vaca: mediana 1,32.
  - Deve ser uma ordenha a mais ou duplicada no lote 1. Isso puxa a produção geral (46,1 kg) e o DairyPlan
    (73.310 kg, +2.931).
  - Enviado com aviso; dados não alterados. Esperando a usuária dizer se corrige, como foi feito em 25/10.
- **Saída de 19 adultas:**
  - 10 do lote 1, 3 do 6, 3 do 7, 2 do 10, 1 do 14.
  - Status: 4 Frescas, 5 DNB, 3 Bred, 3 secas, 2 prenhes, 2 vazias.
  - DNB caiu de 65 para 58. Adultas: 1.851.
- **Outros números de 31/10:**
  - Lactação: 1.642 (−15). Lote 10: 44 (3 entradas / 9 saídas). Partos: 2. Vacas < 20 kg: 49.
- Leite comercializado de 29 a 31/10: pendente.

### 02/11/2026 – mudança de indicadores (pedido da usuária)
- Removida a linha "DEL médio (lotes 1 a 6)". Fica só "DEL médio da lactação".
- Nova linha no bloco Recria: **"% de fêmeas nas nascidas (últimos 7 dias)"**.
  - Cálculo: fêmeas com idade ≤ 7 dias ÷ todos os nascidos com idade ≤ 7 dias, machos incluídos (LACT 0). Melhor ↑.
  - É o único indicador em que os machos entram (no denominador).
  - Valores: de 72% (22/10) a 85% (28/10); 31/10 = 69,2% (18 fêmeas e 8 machos).
- **Correção da usuária, no mesmo dia:** a conta é **fêmeas nascidas ÷ partos**. Os machos não entram, porque nem
  todos são cadastrados.
  - Linha renomeada para "% de fêmeas nascidas ÷ partos (últimos 7 dias)".
  - Denominador: vacas e novilhas com DtÚltParto nos últimos 7 dias, no relatório do próprio dia.
  - Valores: de 65,6% (22/10) a 78,1% (26/10); 31/10 = 66,7% (18 fêmeas em 27 partos).

### 02/11/2026 – data do implante de embrião (DtIMPL)
- Pedido da usuária: incluir a data do implante de embrião e usá-la como data da última inseminação nas vacas que a
  tiverem.
- A usuária criou no BoviSync uma versão do relatório com a coluna (item `IMPLDate`, cabeçalho DtIMPL):
  `https://bovisync.farm/report/insights/?report_uuid=6ca8ee06680b46ad90a1f3873a1cafa5`. O download passa a usar
  esse relatório; o antigo era `report/CTBOCW`.
  - Nesse relatório o item interno ApiId nunca fica pronto; o script agora o ignora.
- Planilha: "Dias desde IA" = data − MAX(DATA da IA, DtIMPL), ou seja, vale a mais recente. Isso altera Inseminadas
  e Vazias com IA > 35 dias (vacas e novilhas). Os relatórios antigos não têm DtIMPL.
- Teste com o relatório de 01/11:
  - 346 animais com DtIMPL (308 adultas e 38 novilhas).
  - Em 91 o implante é mais recente que a IA; 32 não têm IA.

### 02/11/2026 – relatório de 01/11 (domingo)
- A rotina das 10h48 não disparou (a conversa estava ocupada com o ajuste da DtIMPL); rodado à mão às 11h02.
  Primeiro relatório baixado do BoviSync novo, com DtIMPL. Planilha sem erros; PDF com 2 páginas.
- **Leite dos lotes 1 a 4 com provável erro de registro:**
  - Leite/Leite7 com mediana de 1,32 a 1,36 (lotes 5 e 6: 1,07–1,09).
  - Produção 55,2 kg (normal ~45); DairyPlan 87.636 kg.
  - Mesmo padrão do lote 1 em 31/10, agora em 4 lotes. Provável ordenha duplicada ou erro de importação no DairyPlan.
  - Enviado com aviso; dados não alterados. Aguardando a usuária decidir a correção (31/10 e 01/11).
- **Diagnóstico de gestação em 01/11:**
  - 48 vacas passaram de Bred para Prenha (DDP mediano de 32).
  - As 24 inseminadas com IA > 35 d foram todas examinadas: 12 prenhes e 12 vazias. Inseminadas com IA > 35 d: 24 → 0.
  - Gestantes: 968 → 1.002 (55,8%).
- Vazias com IA > 35 d: 106 (+11), já contando a DtIMPL.
- Lactação: 1.652. Lote 10: 44. Partos: 7. DNB: 60. Novilhas > 15 meses não gestantes: 80.
- Usuária, 02/11: **"corrigir"** o leite de 31/10 (lote 1) e 01/11 (lotes 1 a 4) com as pesagens do primeiro dia
  normal seguinte.
  - Ainda não há esse dia; o relatório de 02/11 sai em 03/11.
  - A pendência ficou em `dados/correcoes_pendentes.json`, e a rotina diária confere e aplica.
- Usuária, 02/11: **"ajuste pelo último dia com pesagem normal"**. Aplicado na hora, e a pendência foi apagada:
  - 31/10, lote 1: Leite de 30/10. Média 56,5 → 45,1 kg.
  - 01/11, lote 1: Leite de 30/10. Média 55,3 → 45,0 kg.
  - 01/11, lotes 2 a 4: Leite de 31/10, normal nesses lotes. Média 66,3 → 51,8 kg.
  - Vacas sem pesagem no dia de origem (15–20 no lote 1, quase todas recém-paridas) ficaram sem pesagem.
  - Originais em `dados/zootecnico_original/*_pesagem_com_erro.xlsx`; registro em `dados/correcoes_leite.json`.
  - Resultado: produção 31/10 = 44,6 kg (DairyPlan 70.574); 01/11 = 46,2 kg (DairyPlan 72.660).
  - **Não rodar `--substituir` em 31/10 nem em 01/11.**

### 03/11/2026 – rotina automática (relatório de 02/11)
- Pesagens normais em todos os lotes (Leite/Leite7: lotes 1–4 de 0,99 a 1,03; lote 5 1,14; lote 6 1,04). Sem
  correções pendentes. Planilha sem erros; PDF com 2 páginas.
- 02/11:
  - Lactação: 1.653; no tanque: 1.620 (+12). Lote 10: 33 (0 entradas, 11 saídas); descarte de 615 kg (0,8%).
  - Produção: 45,3 kg; ECM 46,3. Vacas < 20 kg: 44. DairyPlan: 72.267 kg.
  - Partos: 0, ainda sem lançamento com data de 02/11; corrige sozinho no próximo relatório.
  - Gestantes: 1.002 (55,8%). Vazias com IA > 35 d: 106.
- Coletas de outubro (PDF do mês, emitido em 03/11): 29/10 = 68.652 L = 70.849 kg × DairyPlan 70.317 kg, −0,8%.
- Coletas de novembro (PDF emitido em 03/11 às 13:37; período por recepção de 01/11 a 03/11).
  - **Correção no `le_leite_vendido.py`:** antes, cada PDF novo substituía os dias do anterior, e o dia dividido
    entre dois PDFs na virada do mês ficava errado ou sumia (30/10).
  - Agora as coletas de todos os PDFs são juntadas pelo boleto, e só vale o corte do PDF mais recente.
  - Conferido: todos os dias antigos ficaram iguais.
  - Novos dias:
    - 30/10: 62.185 L = 64.175 kg × DairyPlan 70.380, diferença +9,7% (só 2 coletas, às 13:12 e 17:48;
      efeito do horário).
    - 31/10: 72.311 L = 74.625 kg × 70.574 (corrigido), −5,4%.
    - 01/11: 70.874 L = 73.142 kg × 72.660 (corrigido), −0,7%.
  - Média de 10 dias: +0,1%. 02/11 fica para o próximo PDF.

### 04/11/2026 – rotina automática (relatório de 03/11)
- **Lotes renumerados pela fazenda em 03/11:**
  - Lote 7 (antes das secas) agora tem 127 vacas em lactação, todas com leite: 47 Frescas, 40 Prenhes,
    25 Bred, 14 Vazias.
  - Lote 15 (antes dos machos) agora tem 105 secas e 10 machos.
  - 147 vacas saíram dos lotes de lactação: 126 foram para o 7 e 21 para o 15.
  - Pela regra atual (lactação = lotes 1–6 e 10; 20 e 30 contam como 2 e 3), a lactação cai de 1.653 para 1.504,
    as secas sobem para 350 e as paridas até 21 dias caem de 89 para 46.
  - **Aguardando a usuária confirmar os lotes de lactação** (incluir o 7?).
- **Pesagens de 03/11 baixas nos lotes 1–4:** Leite/Leite7 de 0,68 a 0,73 (lotes 5–6 normais), provável ordenha
  faltando. DairyPlan: 45.794 kg. Aguardando confirmação para corrigir pelo último dia normal (02/11).
- Enviado com aviso. Partos: 1. Gestantes: 1.000. Vazias com IA > 35 d: 113.
- Coletas (PDF emitido em 04/11 às 18:32): 02/11 = 71.398 L = 73.683 kg × DairyPlan 72.267 kg, diferença −1,9%.
- **Decisões da usuária em 04/11:**
  - **Lote 7 virou lote de lactação** a partir de 03/11; antes era o das secas. **Lote 15 virou o lote das secas.**
  - "Usar pesagens do dia 2": as medidas falharam por erro de comunicação.
- **Planilha:**
  - Lactação = lotes 1–6 e 10, e o lote 7 com Data ≥ 03/11/2026 (fórmula com DATE(2026,11,3)).
  - Tanque = lactação menos o lote 10 (lotes 1 a 7).
  - Nova linha "Produção média do lote 7 (DP)", cor rosa #D6409F.
  - Linhas renomeadas: "Vacas em lactação (lotes 1 a 7 e 10)" e "Em lactação no tanque (lotes 1 a 7)".
  - O lote 15 entra sozinho como seca (adulta fora da lactação).
- **PDF:** gráfico por lote com 7 barras; página 2 com a linha do lote 7. Continua com 2 páginas.
- **Pesagens de 03/11, lotes 1–4 e 7:** trocadas, pelo brinco, pelas de 02/11. Média 33,4 → 50,5 kg; 21 vacas sem
  par. Os lotes 5–6 ficaram como estavam (normais). Original em
  `dados/zootecnico_original/Zootecnico_2026-11-03_pesagem_com_erro.xlsx`.
  - **Não rodar `--substituir` em 03/11.**
- **03/11 corrigido:**
  - Lactação: 1.631 (22 secadas para o lote 15). No tanque: 1.597. Secas: 223.
  - Produção: 43,9 kg; ECM 44,9. Lote 7: 54,0 kg. DairyPlan: 68.206 kg.
  - Lote 5 caiu para 34,6 kg e lote 6 para 24,4 kg por mudança de composição: as maiores produtoras do 5 foram para
    o 7, e o 6 recebeu 29 vacas. Vacas < 20 kg: 68, a maioria no lote 6 (45).

### 05/11/2026 – rotina automática (relatório de 04/11)
- Pesagens normais em todos os lotes, de 1 a 7 (Leite/Leite7 de 0,99 a 1,08). Sem correções pendentes. Planilha
  sem erros; PDF com 2 páginas.
- 04/11:
  - Lactação: 1.631; no tanque: 1.581.
  - Lote 10: 50 (+16 entradas); descarte de 948 kg (1,4%).
  - Produção: 42,7 kg; ECM 43,6. Lote 7: 46,0 kg.
  - Vacas < 20 kg: 59. DairyPlan: 66.868 kg. Partos: 1.
- Lote 7 caiu de 54,0 para 46,0 kg: em 03/11 o valor era o leite de 02/11, quando essas vacas ainda estavam nos
  lotes de origem (correção). 46 kg é a primeira medida real do lote 7.
- Novilhas gestantes: +9 (544), diagnóstico de prenhez. Novilhas > 15 meses não gestantes: 72 (−10).
- Coletas (PDF emitido em 05/11 às 18:39): 03/11 = 70.589 L = 72.848 kg × DairyPlan 68.206 kg (corrigido com as
  pesagens de 02/11), diferença −6,4%. Média de 10 dias: −0,5%. 04/11 fica para o próximo PDF.

### 05/11/2026 – acompanhamento das quartas e quintas (dias de cio)
- Pedido da usuária: guardar, **fora do relatório**, a variação de produção e a média de todas as quartas e
  quintas-feiras, dias em que as vacas manifestam cio.
- `scripts/quartas_quintas.py` gera `monitoramento/analises/Quartas_Quintas_ARCAFLA.xlsx`.
  - Abas: Quartas e quintas, Resumo por dia da semana, Todos os dias.
  - Produção média (kg/vaca, tanque, Leite > 0) e total do tanque, por dia.
  - Variação vs dia anterior e vs média dos 7 dias anteriores.
  - Usa os relatórios já corrigidos; o lote 7 entra no tanque desde 03/11.
- A rotina diária roda o script e salva o arquivo, sem enviar.
- Primeiro resultado (14/10 a 04/11, 7 quartas e quintas):
  - Quartas: 43,9 kg; quintas: 45,0 kg; demais dias: 45,0 kg. Quarta é o dia de menor média.
  - 04/11 (quarta): −1,15 kg vs terça e −2,15 kg vs média dos 7 dias.

### 06/11/2026 – rotina automática (relatório de 05/11, quinta)
- Pesagens normais em todos os lotes (Leite/Leite7 de 1,00 a 1,08). Planilha sem erros; PDF com 2 páginas.
- 05/11:
  - Lactação: 1.631 (=). Lote 10: 50 (sem entradas nem saídas). Nenhuma movimentação de lote no dia.
  - Produção: 43,0 kg; ECM 44,0. Lote 7: 49,9 kg. Vacas < 20 kg: 69. DairyPlan: 67.776 kg.
  - Partos: 0, ainda sem lançamento; corrige sozinho.
- Vazias com IA > 35 d: 114 → 41, por causa das 73 IAs e implantes de 05/11 (vistos na véspera às 18h51).
  DEL > 70 sem IA: 22 → 11.
- Quintas: 05/11 = 43,6 kg/vaca, +0,56 kg vs quarta e −3,0% vs média dos 7 dias anteriores. Arquivo das
  quartas e quintas atualizado.
- 06/11 às 12h22, a pedido da usuária ("atualizar dados, pegar dados atualizados do BoviSync"):
  - **Coletas (PDF emitido em 06/11 às 12:21):** 04/11 = 64.343 L = 66.402 kg × DairyPlan 66.868 kg, diferença
    +0,7%. Média de 10 dias: −0,4%.
  - **BoviSync baixado de novo:** 4 partos em 05/11 (brincos 6015, 6109, 6167 — novilhas — e 4190) levados ao
    relatório de 05/11, só DtÚltParto e LACT. Partos de 05/11: 0 → 4. Adultas: 1.858.
  - Original em `dados/zootecnico_original/Zootecnico_2026-11-05_antes_partos.xlsx`.
  - Também havia 15 mudanças de lote (9 saídas do lote 10 para os lotes 2, 3 e 6; 5 recém-paridas do lote 14 para
    o 1) e 2 partos de 06/11. Não foram levadas para 05/11 (não dá para saber se foram de 05 ou 06/11); entram no
    relatório de 06/11.

### 07/11/2026 – rotina automática (relatório de 06/11, sexta)
- Pesagens normais em todos os lotes (Leite/Leite7 de 0,98 a 1,09). Planilha sem erros; PDF com 2 páginas.
- 06/11:
  - Lactação: 1.640 (+9). Lote 10: 56 (15 entradas, 9 saídas); descarte de 1.007 kg (1,5%).
  - Produção: 42,6 kg; ECM 43,6. Lote 7: 48,0 kg. Vacas < 20 kg: 77. DairyPlan: 67.005 kg.
  - Partos: 4. Nascidas até 7 dias: 17.
- Vazias com IA > 35 d: 41 → 60 (+19). As 20 que entraram estão como Vazia, com a última IA há exatamente 36 dias:
  lote de IATF de 01/10 cruzando os 35 dias.
- Gestantes: 992 (−9); 3 prenhes pariram.

### 08/11/2026 – rotina automática (relatório de 07/11, sábado)
- Pesagens normais (Leite/Leite7 de 0,95 a 1,09). Planilha sem erros; PDF com 2 páginas.
- 07/11:
  - Lactação: 1.640 (=). Lote 10: 52 (0 entradas, 4 saídas); descarte de 1.025 kg (1,5%).
  - Produção: 42,7 kg; ECM 43,6. Lote 7: 49,7 kg. Lotes 5 e 6 caíram 1,4 e 1,6 kg.
  - Vacas < 20 kg: 90 (+13). DairyPlan: 66.798 kg. Partos: 3.
  - Gestantes: 992. Vazias com IA > 35 d: 60. Novilhas > 15 meses não gestantes: 79 (+6).
- Leite comercializado de 05/11 em diante: pendente.

### 09/11/2026 – rotina automática (relatório de 08/11, domingo)
- Pesagens normais (Leite/Leite7 de 0,90 a 1,07; o lote 6 no limite de baixo, 0,90). Planilha sem erros; PDF
  com 2 páginas.
- 08/11:
  - Lactação: 1.650 (+10). Lote 10: 55 (5 entradas / 2 saídas).
  - Produção: 41,8 kg (−0,9); ECM 42,7. DairyPlan: 65.528 kg. Partos: 3.
- **Diagnóstico de gestação:** 35 vacas de Bred para prenhes (DDP de 28 a 34). Gestantes: 1.017 (56,4%).
  DEL > 150 não gestantes: 234 (−9).
- **Vacas < 20 kg subindo:** 77 → 90 → 103 em três dias.
  - Concentradas no lote 6: 55 → 66 → 80.
  - DEL mediano ~300: vacas de final de lactação, perto da secagem; o lote 6 caiu de 24,0 para 20,7 kg.
- Leite comercializado de 05/11 em diante: pendente.
- 09/11 às 14h22, a pedido ("atualizar dados" e "atualizar dados do BoviSync também"):
  - **Coletas (PDF emitido em 09/11 às 13:08):** completou de 05 a 07/11.
    - 05/11: 69.268 L = 71.485 kg × DairyPlan 67.776 kg, −5,2%.
    - 06/11: 70.870 L = 73.138 kg × 67.005 kg, −8,4%.
    - 07/11: 38.427 L = 39.657 kg × 66.798 kg, +68,4%. **Só 1 coleta nesse dia** (16:47); as coletas
      vizinhas foram em 06/11 às 23:02 e em 08/11 às 05:03. É efeito do horário, não falta de leite.
    - A média de 10 dias passou a +5,7% por causa desse dia.
  - **BoviSync de 14h22:** nenhum parto novo até 08/11. 7 saídas do rebanho, 9 vacas do lote 10 para o 6 e mudanças
    de status (2 prenhes → vazias, 3 para DNB) — provavelmente de 09/11, entram no relatório de amanhã. Nada alterado
    em 08/11.
- 09/11, **análises do tanque** (PDF mensal Castrolanda "Resultado Análise Leite" de 10/2026, emitido em 09/11; guardado
  em `dados/analise_tanque/Castrolanda_Resultado_Analise_2026-10.pdf`):
  - O PDF dá a **data da análise** (~2 dias depois da coleta). Cada resultado foi ligado à coleta do mesmo tanque
    (data do "DE NOVO", que é a data de coleta).
  - As análises já transcritas dos prints (04–05/10, 12–13/10, 17–18/10) **conferem 100%**.
  - Faltava a lactose de 04–05/10: incluída.
  - **Grupo novo:** coletas de 24 e 25/10, tanques 2, 3 e 4. O tanque 1 dessa semana só tinha ácidos graxos.
    Média ponderada: gordura 3,57; proteína 3,36; lactose 4,73; ST 12,64; CCS 263; CPP 11,7; ureia 11,8. Vale de
    24/10 em diante e altera o ECM desses dias.
  - Pedidos da usuária: **ácidos graxos não precisam** (não guardados). A linha passou a se chamar "Data da análise
    do tanque (última coleta)" e mostra **só a última data de coleta do grupo** (ex.: 25/10). A validade continua a
    partir da primeira data.

## 10/11/2026 – rotina diária (relatório de 09/11)
- Pesagens normais (Leite/Leite7 por lote 1–7: 1,09 · 1,07 · 1,08 · 1,08 · 1,02 · 0,97 · 1,10); sem correções.
- Lactação 1653 (+3); tanque 1606; produção 43,6 kg (+1,8); ECM 45,6; DairyPlan 67.802 kg.
- 8 partos em 09/11 (3 em 08/11); lote 14 → 1 (5) e 14 → 7 (4).
- 7 saídas de adultas: 4 DNB (lotes 6 e 10), 1 seca (lote 14), 2 do lote 10 (fresca DEL 40 e vazia DEL 131).
- Lote 10: 4 entradas, 12 saídas (9 voltaram ao lote 6, 2 saíram do rebanho, 1 DNB saiu) → 47 animais.
- Vacas < 20 kg: 85 (−18). Comercializado de 08/11 = 72.501 kg (−9,6% vs DairyPlan; 07/11 teve só uma coleta).

## 11/11/2026 – coletas (PDF de 11/11 10h17)
- 09/11: 2 coletas (05h02 tanque 2 e 16h23 tanque 3) = 73.711 L = 76.070 kg; DairyPlan 67.802 kg → −10,9%.
  A coleta das 05h02 leva leite do dia 08; somando 07 a 09/11 a diferença se equilibra (07/11 teve só 1 coleta).

## 11/11/2026 – rotina diária (relatório de 10/11)
- Pesagens normais (1,04 · 1,02 · 1,02 · 1,03 · 1,06 · 1,08 · 1,05); sem correções.
- Lactação 1629 (−24): 22 secagens para o lote 15 (lotes 2–6 e 1 do lote 10); 27 vacas do 15 → 14 (pré-parto).
- Reorganização grande de lotes (1→4, 4→5/7, 5→6/7, 6→4/5, 7→5); produção 43,7 kg (+0,1), ECM 45,7.
- 3 partos; 2 saídas de adultas (Bred, lotes 6 e 10); lote 10: 0 entradas, 2 saídas → 45.
- Vazias com IA > 35 d: 73 (+5) — 6 vazias inseminadas em 05/10 completaram 36 dias.
- Vacas < 20 kg: 58 (−27). Comercializado de 09/11 = 76.070 kg (DairyPlan −10,9%).

## 11/11/2026 – DairyPlan × comercializado pela média do período
- Pedido: "no quadro leite comercializado x leite DairyPlan usar a média do período".
- A média agora é (Σ DairyPlan − Σ comercializado) ÷ Σ comercializado nos dias com coleta (antes: média simples
  das diferenças diárias, que o 07/11 com uma coleta só puxava para +2,9%). Período 01–09/11: −0,6%.
- O cartão do PDF mostra essa média como valor principal (sem "vs ontem"), com o período e a média diária em kg.
  O gráfico continua com a linha "dif." de cada dia e o "dif. méd." no subtítulo, agora com a mesma média.
- Gráfico "Leite DairyPlan × comercializado" também passou para a média acumulada (escolha da usuária entre
  acumulada, móvel de 3 dias e linha da média): pontos e linha "dif." acumulados desde o 1º dia; 10/11: −0,6%.

## 12/11/2026 – coletas (PDF de 12/11 09h35)
- 10/11: 35.422 L (05h49) + 34.816 L (21h39) + 7 L (20h00, boleto 101126484, tanque 1 – provável amostra/resíduo)
  = 70.245 L = 72.493 kg; DairyPlan 67.813 kg → −6,5% no dia. Média do período (01–10/11): −1,3%.

## 12/11/2026 – análises do tanque de novembro (PDF Castrolanda emitido 12/11 10h44)
- O PDF chegou junto com as coletas, mas é "Resultado Análise Leite" (LEI0940). Tirado de leite_vendido/ e salvo em
  dados/analise_tanque/Castrolanda_Resultado_Analise_2026-11_emitido_2026-11-12.pdf (ácidos graxos ignorados).
- Grupo novo: coletas de 05/11 (tanques 1 e 4) e 06/11 (tanques 2 e 3). Médias: gordura 3,45 · proteína 3,34 ·
  lactose 4,74 · ST 12,46 · CCS 219 · CPP 6,75 · ureia 13,45. ECM de 10/11: 44,96 (antes 45,7 com a análise de 25/10).

## 12/11/2026 – rotina diária (relatório de 11/11, quarta)
- Pesagens normais (1,03 · 1,02 · 1,01 · 1,04 · 1,09 · 1,14 · 1,02); sem correções.
- Lactação 1630 (+1); tanque 1586; produção 43,8 kg (+0,1); ECM 45,0 (análise de 06/11); DairyPlan 68.931 kg.
- 6 partos; 9 saídas de adultas (4 frescas DEL 13–58 dos lotes 7 e 10, 2 secas, 1 DNB, 1 prenha, 1 inseminada).
- Lote 10: 14 entradas (lotes 2–7 e 20), 15 saídas (7 → lote 6, 2 → 7, 1 → 4, 1 → 15, 4 saíram do rebanho) → 44.
- Gestantes 1000 (−11): 6 partos, 3 prenhas → vazias, 1 saída; novilhas gestantes 540 (+10).
- Quarta-feira: 44,05 kg/vaca no tanque, +0,04 vs terça e +0,8 kg (+1,9%) vs média dos 7 dias anteriores.
- Vacas < 20 kg: 63 (+5).
- Pedido 12/11: resumo das análises do tanque (gordura, proteína, CPP, ureia, CCS) em tabela, com a média embaixo, em
  PDF → scripts/resumo_analises_pdf.py → monitoramento/analises/Resumo_Analises_Tanque_AAAA-MM-DD.pdf
  (arredondamento meio para cima, como no Excel). Rodar de novo quando chegar análise nova, se a usuária pedir.

## 13/11/2026 – rotina diária (relatório de 12/11, quinta) – rotina disparou às 12h08 (atrasada)
- Pesagens normais (1,04 · 1,04 · 1,05 · 1,04 · 1,11 · 1,13 · 1,05); sem correções.
- Lactação 1635 (+5); tanque 1599 (+13); produção 45,0 kg (+0,9); ECM 46,0; DairyPlan 70.472 kg.
- 4 partos; nenhuma saída de adultas. Lote 10: 1 entrada, 9 saídas (6 → lote 6, 1 → 1, 2, 3) → 36.
- Vazias com IA > 35 d: 46 (−26) — 50 vacas vazias inseminadas (Vazia → Bred) em 12/11.
- Quinta-feira: 45,0 kg/vaca no tanque, +0,96 vs quarta e +1,6 kg (+3,7%) vs média dos 7 dias anteriores.
- Vacas < 20 kg: 59 (−4). Sem coletas novas (último comercializado: 10/11).

## 14/11/2026 – rotina diária (relatório de 13/11, sexta)
- Pesagens normais (1,03 · 1,02 · 1,01 · 1,00 · 1,05 · 1,10 · 1,05); sem correções.
- Lactação 1635 (=); produção 43,6 kg (−1,1; queda em quase todos os lotes); ECM 44,8; DairyPlan 68.611 kg.
- 2 partos; nenhuma saída; nenhuma mudança de lote e lote 10 sem entradas/saídas (36) — dia sem movimentação lançada.
- Vazias com IA > 35 d: 71 (+25) — 25 vazias inseminadas em 08/10 completaram 36 dias; 2 inseminadas (Bred) de
  08/10 também passaram de 35 dias sem diagnóstico.
- Vacas < 20 kg: 50 (−9). Sem coletas novas (último comercializado: 10/11).

## 15/11/2026 – rotina diária (relatório de 14/11, sábado)
- Pesagens normais (1,05 · 1,01 · 1,02 · 1,01 · 1,03 · 1,08 · 1,05); sem correções.
- Lactação 1635 (=); produção 43,5 kg (−0,1); ECM 44,8; DairyPlan 68.599 kg.
- 0 partos, 0 saídas, nenhuma mudança de lote, lote 10 parado em 36 — segundo dia seguido sem movimentação
  lançada no BoviSync (13 e 14/11). Partos lançados depois entram sozinhos pela DtÚltParto no relatório seguinte.
- Vazias com IA > 35 d: 71 (=); 2 inseminadas de 08/10 seguem sem diagnóstico. Vacas < 20 kg: 51 (+1).
- Sem coletas novas (último comercializado: 10/11).

## 16/11/2026 – rotina diária (relatório de 15/11, domingo)
- Pesagens dentro do normal, mas mais baixas (1,01 · 0,98 · 0,98 · 0,98 · 0,94 · 0,99 · 1,00); sem correções.
- Produção 41,9 kg (−1,6), queda em todos os lotes (lote 5 −3,0; lote 7 −3,4); ECM 43,1; DairyPlan 65.341 kg (−3.258).
- Lactação 1640 (+5): 7 vacas foram do lote 14 (pré-parto) para o 7 e já têm pesagem (0,5 a 19,8 kg), mas seguem
  "Dry" com a DtÚltParto antiga → partos de 14–15/11 ainda não lançados (0 partos nos dois dias). Entram sozinhos
  quando lançados. Elas também puxam para baixo a média do lote 7 e somam nas vacas < 20 kg (68, +17).
- Lote 10: 18 entradas (lotes 1–7, 20, 30; DEL 4 a 347), 1 saída → 53; descarte 1.064 kg.
- Diagnósticos de prenhez: 34 Bred → Prenha, 53 Bred → Vazia, 2 → DNB. Gestantes 1026 (+29); vazias IA > 35 d 78 (+7).
- 2 saídas de adultas (lote 30 inseminada, lote 5 prenha). Sem coletas novas (último comercializado: 10/11).

## 17/11/2026 – rotina diária (relatório de 16/11, segunda)
- Pesagens normais (1,04 · 1,03 · 1,02 · 1,03 · 1,01 · 1,00 · 1,02); sem correções.
- Produção recuperou: 43,6 kg (+1,7), alta em todos os lotes; ECM 44,9; DairyPlan 68.391 kg (+3.050).
- Partos lançados com atraso entraram sozinhos: 14/11 = 4 e 15/11 = 6 (antes 0); 16/11 = 1. Lactação 1641 (+1).
- Lote 10: 11 entradas, 11 saídas (8 → lote 6) → 53. 1 saída de adulta (lote 10, prenha).
- % fêmeas nascidas ÷ partos (7 d): 62% (−11 p.p.) — os bezerros dos partos de 14–15/11 provavelmente ainda não
  foram cadastrados (nascidas há ≤ 7 d: 18).
- Vacas < 20 kg: 63 (−5); vazias IA > 35 d: 79 (+1). Sem coletas novas (último comercializado: 10/11).

## 17/11/2026 – coletas (PDF de 17/11 11h05)
- Comercializado 11 a 15/11 (kg): 74.001 · 72.413 · 70.748 · 68.824 · 66.607; DairyPlan −6,9% · −2,7% · −3,0% ·
  −0,3% · −1,9%. Média do período (07–15/11, soma): −0,6%.
- Todo dia aparece uma coleta pequena no tanque 1 (7 a 49 L, boletos tipo DDMM260484) – provável amostra/sobra.
- Queda do comercializado de 13 a 15/11 acompanha a queda do DairyPlan (domingo 15/11).

## 18/11/2026 – coletas (PDF 18/11 10h49) + rotina diária (relatório de 17/11, terça), rodada junto às 10h49
- Coletas: 16/11 = 67.010 L = 69.154 kg (2 coletas); DairyPlan −1,1%.
- Pesagens normais (1,04 · 1,00 · 1,00 · 1,03 · 0,94 · 0,93 · 1,03); sem correções.
- Lactação 1626 (−15): 15 secagens para o lote 15 (lotes 2–6, 10, 30). Reorganização: 1→4 (11), 5→6 (9), 6→5 (12), 7→5 (10).
- Produção 42,9 kg (−0,7); lotes 5 e 6 −2,3 e −2,0; ECM 44,2; DairyPlan 66.532 kg. Vacas < 20 kg: 78 (+15).
- Partos: 16/11 corrigido sozinho para 5 (4 lançados à tarde); 17/11 = 0 por enquanto (4 vacas foram do 14 para o 7).
- 4 saídas de adultas, todas do lote 10 (uma fresca DEL 6). Lote 10: 0 entradas, 5 saídas → 48.
- Vazias IA > 35 d: 82 (+3); % fêmeas ÷ partos 7 d: 58% (bezerros de 14–17/11 ainda sem cadastro?).
- Pedido 18/11 ("comercializado do dia 17 não entrou"): o PDF de 18/11 10h49 já tinha 17/11 completo (05h55
  tanque 2 35.617 L + 18h01 tanque 3 33.107 L = 68.724 L = 70.923 kg; DairyPlan −6,2%), mas a regra cortava sempre a
  última data de coleta. Regra nova em le_leite_vendido.py: a última data entra quando já tem 2 coletas > 1.000 L.
- Com 07/11 fora da janela de 10 dias (08–17/11), a média do período ficou em −5,0%: 08/11 (−9,6%) ainda carrega o
  leite que a coleta única de 07/11 não levou.

## 19/11/2026 – rotina diária (relatório de 18/11, quarta)
- PESAGENS SUSPEITAS nos lotes 5 e 6: Leite/Leite7 = 0,85 e 0,83 (demais: 1,05 · 0,98 · 0,99 · 1,03 · 1,03).
  As mesmas vacas caíram de 35,5 → 30,9 kg (lote 5) e 22,2 → 18,8 kg (lote 6); 210 de 330 e 138 de 205 vacas com
  razão < 0,9. Perguntado à usuária se corrige com 17/11 (último dia normal). Relatório enviado sem correção.
- Produção 40,7 kg (−2,2); ECM 41,9; DairyPlan 63.935 kg (−2.597); vacas < 20 kg 139 (+61) – efeito das pesagens.
- Quarta-feira: 41,1 kg/vaca no tanque, −2,1 vs terça e −2,7 vs média 7 dias (afetado pelas pesagens dos lotes 5/6).
- Lactação 1634 (+8); 5 partos em 18/11 e 17/11 corrigido para 3. 56 inseminações (Vazia → Bred), vazias IA > 35 d
  51 (−31); 4 novas DNB (59). Lote 10: 7 entradas, 5 saídas → 50. Nenhuma saída de adultas.

## 20/11/2026 – rotina diária (relatório de 19/11, quinta) – ALERTA de queda nos lotes 4, 5 e 6
- Leite/Leite7: 1,04 · 0,99 · 0,98 · 0,96 · 0,80 · 0,79 · 1,03. Mediana das mesmas vacas (16 → 17 → 18 → 19/11):
  lote 4 47,4 · 47,0 · 46,9 · 43,0; lote 5 38,2 · 35,5 · 30,9 · 26,8; lote 6 24,4 · 22,6 · 19,2 · 17,2.
  Queda progressiva (não é um dia isolado). DairyPlan 70.472 (12/11) → 60.592 kg (19/11).
- Indício de medidor: DairyPlan × comercializado estava −0,3% a −1,9% em 14–16/11 e foi a −6,2% em 17/11.
  Precisa das coletas de 18–19/11 para confirmar. Pedido à usuária: conferir medidores/ordenha dos lotes 4–6 e
  mandar o PDF das coletas. Sem correção aplicada (pendente também a decisão sobre 18/11).
- Produção 38,8 kg (−1,9); ECM 40,0; vacas < 20 kg 199 (+60). Quinta: 39,0 kg/vaca, −4,3 vs média de 7 dias.
- 0 partos, 0 saídas, nenhuma mudança de lote, lote 10 parado (50) – movimentação de 19/11 ainda não lançada.
  11 inseminações; vazias IA > 35 d 42 (−9).

## 21/11/2026 – rotina diária (relatório de 20/11, sexta)
- Leite/Leite7: 1,01 · 1,01 · 0,98 · 0,95 · 0,84 · 0,87 · 1,01. Mesmas vacas (16→20/11): lote 4 47,4→42,2;
  lote 5 38,2→27,2; lote 6 24,2→17,4 — pararam de cair em 20/11 (estáveis vs 19/11). Ainda sem coletas de 18–20/11.
- Produção 38,5 kg (−0,4); ECM 39,6; DairyPlan 60.224 kg. Vacas < 20 kg 183 (−16).
- 3 partos (19/11 ficou com 1); 2 saídas (fresca do lote 10, inseminada do lote 2); lote 10: 18 entradas, 12 saídas → 56.
- 25 vacas do 15 → 14 (pré-parto). Vazias IA > 35 d 64 (+22; lote de IATF cruzando os 35 dias).
- Sem correção aplicada; aguardando a usuária (18/11 e a queda dos lotes 4–6).

## 21/11/2026 – coletas (PDF 21/11 16h11) + causa da queda dos lotes 4–6
- Comercializado (kg): 17/11 70.923 · 18/11 66.198 · 19/11 62.566 · 20/11 59.472. DairyPlan −6,2% · −3,4% · −3,2% · +1,3%.
- A queda é REAL (o laticínio recebeu menos leite, acompanhando o DairyPlan) — não é falha de medidor.
  A usuária informou: "queda da produção foi devido ao calor". Pesagens de 18–20/11 NÃO serão corrigidas
  (pendência de 18/11 encerrada).

## 22/11/2026 – rotina diária (relatório de 21/11, sábado)
- Pesagens normais (1,05 · 1,01 · 1,01 · 0,98 · 0,99 · 1,02 · 1,03); sem correções.
- Recuperação após o calor: produção 40,5 kg (+2,0), alta em todos os lotes (lote 5 +4,2); ECM 41,6;
  DairyPlan 63.240 kg (+3.015). Vacas < 20 kg 130 (−53).
- Lactação 1637 (=); 2 partos; 0 saídas; lote 10: 4 entradas, 0 saídas → 60. 3 novas DNB (63).
- Novilhas inseminadas com IA > 35 d: 1 (nova). Vazias IA > 35 d 62 (−2).

## 23/11/2026 – rotina diária (relatório de 22/11, domingo)
- Pesagens normais (1,05 · 1,04 · 1,02 · 0,99 · 1,10 · 1,06 · 1,04); sem correções.
- Produção 41,7 kg (+1,2) – segue recuperando do calor (lote 5 +2,9; lote 6 +1,7); ECM 42,9; DairyPlan 65.229 kg.
- Lactação 1645 (+8); 0 partos lançados em 22/11, mas 8 vacas foram do 14 para o 7 → partos devem entrar depois.
- Lote 10: 2 entradas, 14 saídas (11 → lote 6) → 48. Vacas < 20 kg 111 (−19).
- Diagnósticos: 43 Bred → Prenha, 57 Bred → Vazia. Gestantes 1041 (+42, 58,2%); DEL > 150 não gestantes 223 (−18);
  vazias IA > 35 d 69 (+7). Novilhas inseminadas com IA > 35 d sem diagnóstico: 5 (+4).

## 23/11/2026 – coletas (PDF 23/11 11h47) + partos atualizados do BoviSync
- Comercializado: 21/11 61.151 L = 63.108 kg (DP +0,2%); 22/11 62.622 L = 64.626 kg (DP +0,9%). Recuperação após o calor.
- Pedido "rodar relatório do BoviSync tbm novamente": baixado numa cópia às 11h50; levados ao relatório de 22/11
  só DtÚltParto e LACT de 8 partos (21/11: 3626, 3742, 4176, 5223, 5395; 22/11: 5127, 5298, 6276 – novilha → LACT 1).
  Partos: 21/11 2 → 7; 22/11 0 → 3. Original em dados/zootecnico_original/Zootecnico_2026-11-22_antes_partos.xlsx.
  Atenção: a DtÚltParto no arquivo é texto "AAAA-MM-DD" (gravar como texto, não como data do Excel).
- Não trazido (lançamentos de 23/11): 4 partos de 23/11, 14 mudanças de lote, 13 animais a menos / 6 a mais.
- % fêmeas ÷ partos 7 d caiu para 46%: bezerros desses partos ainda não cadastrados.
- Análises do tanque (PDF Castrolanda emitido 23/11 12h00): novos grupos de 13/11 e 17/11 (4 tanques cada; sem
  ácidos graxos). Médias 13/11: gord 3,48 · prot 3,38 · CPP 17,0 · ureia 14,3 · CCS 236; 17/11: 3,52 · 3,36 · 13,8 ·
  14,4 · 247. Tanque 3 de 17/11 com CCS 296 (o maior). ECM recalculado nos dias de 13/11 em diante.
  Resumo em PDF refeito: monitoramento/analises/Resumo_Analises_Tanque_2026-11-17.pdf.

## 24/11/2026 – rotina diária (relatório de 23/11, segunda)
- Pesagens normais (1,02 · 1,01 · 1,01 · 0,99 · 1,11 · 1,07 · 1,01); sem correções.
- Lactação 1613 (−33): 27 secagens para o lote 15 (11 do lote 5, 11 do 6) e 13 saídas de adultas
  (7 do lote 6, sendo 4 DNB; 2 frescas DEL 6 e 8 dos lotes 7 e 10; 1 seca; 3 inseminadas dos lotes 2, 10 e 30). DNB 57 (−4).
- Lotes 20 → 2 (95) e 30 → 3 (97): os lotes 20/30 foram unidos aos 2/3 (sem efeito nos números; já contavam como 2/3).
- Produção 41,1 kg (−0,6); ECM 42,7; DairyPlan 63.757 kg. 6 partos (22/11 ficou com 3). Vacas < 20 kg 91 (−20).
- Lote 10: 14 entradas, 2 saídas → 60. Novilhas inseminadas com IA > 35 d sem diagnóstico: 9 (+4).

## 24/11/2026 – coletas (PDF 24/11 15h34)
- 23/11: 62.937 L (10h17 tanque 1 + 18h44 tanque 4) = 64.951 kg; DairyPlan −1,8%. Média do período (14–23/11): −1,6%.

## 25/11/2026 – rotina diária (relatório de 24/11, terça)
- Leite/Leite7: 1,06 · 1,07 · 1,05 · 1,03 · 1,17 · 1,26 · 1,08. Lote 6 acima de 1,2, mas é recuperação real
  (a média de 7 dias ainda tem os dias de calor); lote 6 26,0 kg, igual ao nível de antes do calor. Sem correções.
- Produção 43,1 kg (+2,0), alta em todos os lotes; ECM 44,8; DairyPlan 67.045 kg (+3.289). Vacas < 20 kg 53 (−38).
- Lactação 1614 (+1); 3 partos; 0 saídas; lote 10 sem entradas/saídas (60) e quase nenhuma mudança de lote.
- Novilhas inseminadas com IA > 35 d sem diagnóstico: 18 (+9). Vazias IA > 35 d: 76 (+4).

## 26/11/2026 – rotina diária (relatório de 25/11, quarta)
- Pesagens normais (1,02 · 1,00 · 1,01 · 1,02 · 1,09 · 1,13 · 1,02); sem correções.
- Produção 41,4 kg (−1,7; queda em todos os lotes depois da alta de 24/11); ECM 43,0; DairyPlan 64.128 kg.
- Quarta: 41,45 kg/vaca no tanque, −2,3 vs terça e +0,5 kg (+1,2%) vs média dos 7 dias anteriores.
- 24/11 corrigido sozinho para 6 partos; 25/11 = 3. Lactação 1620 (+6). Lote 10: 0 entradas, 13 saídas
  (11 → lote 5) → 47. Vacas < 20 kg 78 (+25).
- Diagnósticos: 39 Bred → Prenha, 32 → Vazia (inclui novilhas: gestantes 568, +36; Bred > 35 d: 18 → 0;
  novilhas vazias IA > 35 d 10, +5). 28 inseminações de vacas.

## 26/11/2026 – coletas (PDF 26/11 11h39)
- 24/11: 64.718 L = 66.789 kg (DP +0,4%); 25/11: 64.808 L = 66.882 kg (DP −4,1%). Média do período (16–25/11): −1,8%.
- 25/11: o comercializado ficou estável enquanto o DairyPlan caiu 2.918 kg – a queda de 25/11 nas pesagens pode
  ter sido em parte de leitura (razões normais, 1,00–1,13); acompanhar.

## 27/11/2026 – rotina diária (relatório de 26/11, quinta) – REORGANIZAÇÃO DOS LOTES
- ~830 mudanças de lote entre adultas (lotes 1–7): reagrupamento por produção/DEL. Médias por lote de 26/11 não são
  comparáveis com os dias anteriores (lote 2 62,3 kg DP 6,8 – alto; lote 7 43,8; lote 6 29,4). DEL mediano:
  1 = 60 · 2 = 123 · 3 = 174 · 4 = 240 · 5 = 222 · 6 = 296 · 7 = 69. Tamanhos: 185 · 187 · 190 · 339 · 341 · 184 · 130.
- Pesagens normais (1,03 · 1,03 · 1,04 · 1,06 · 1,08 · 1,10 · 1,07); sem correções.
- Produção 43,0 kg (+1,6); ECM 44,7; DairyPlan 65.681 kg. % leitura 96,9% (−1,5 p.p.).
- Quinta: 43,58 kg/vaca no tanque, +2,1 vs quarta e +2,6 kg (+6,2%) vs média 7 dias.
- 0 partos lançados em 26/11; 28 secagens (Prenha → Dry); lote 10: 16 entradas, 3 saídas → 60.
- 54 inseminações: vazias IA > 35 d 76 → 37. Vacas < 20 kg 49 (−29).

## 27/11/2026 – "atualizar todos os dados" (coletas PDF 27/11 16h32 + BoviSync 16h40)
- Coletas: 26/11 = 64.307 L = 66.365 kg (2 coletas); DairyPlan −1,0%. Média do período (17–26/11): −1,8%.
- BoviSync numa cópia; levados ao relatório de 26/11 só DtÚltParto e LACT de 6 partos (25/11: 4383, 6083, 6158 –
  duas novilhas → LACT 1; 26/11: 4263, 4373, 5313). Partos 25/11 3 → 6; 26/11 0 → 3.
  Original em dados/zootecnico_original/Zootecnico_2026-11-26_antes_partos.xlsx.
- Não trazido (lançamentos de 27/11): 2 partos de 27/11, 8 mudanças de lote, 4 animais novos.

## 28/11/2026 – rotina diária (relatório de 27/11, sexta)
- Pesagens normais (1,05 · 1,00 · 1,06 · 1,03 · 1,06 · 1,11 · 1,05); sem correções.
- Produção 42,9 kg (−0,2); ECM 44,5; DairyPlan 66.296 kg. Lactação 1624 (+8). 2 partos (26/11 ficou com 3).
- Lote 10 parado (0/0, 60). 47 novilhas do lote 16 → 13. Nenhuma saída.
- Vazias IA > 35 d: 37 → 76 (+39): 39 vacas vazias inseminadas em 22/10 completaram 36 dias.
  Novilhas vazias IA > 35 d 16 (+6). Vacas < 20 kg 62 (+13).
- Pedido 28/11: tabela de produção de 01/11 até hoje (vacas em ordenha e média/vaca/dia) →
  scripts/tabela_producao.py [início] [fim] → monitoramento/analises/Producao_Diaria_<início>_a_<fim>.pdf/.xlsx
  (também leite total DairyPlan e comercializado; média do período embaixo). 01–27/11: 1.634 vacas em ordenha,
  42,6 kg/vaca/dia, DairyPlan 66.656 kg/dia, comercializado 67.886 kg/dia.

## 29/11/2026 – rotina diária (relatório de 28/11, sábado)
- Pesagens normais (1,06 · 1,03 · 1,03 · 1,06 · 1,05 · 1,03 · 1,10); sem correções.
- Produção 43,3 kg (+0,4); ECM 45,0; DairyPlan 67.626 kg (+1.330). Lactação 1631 (+7); tanque 1582 (+18).
- 6 partos; 0 saídas. Lote 10: 5 entradas, 16 saídas (15 → lote 6) → 49. Descarte 901 kg.
- 3 vacas saíram de DNB (DNB → Bred): DNB 54 (−3). Vazias IA > 35 d 80 (+4). Vacas < 20 kg 55 (−7).
- % fêmeas ÷ partos 7 d: 42% – bezerros dos últimos partos ainda sem cadastro.

## 30/11/2026 – rotina diária (relatório de 29/11, domingo)
- Pesagens normais (1,06 · 1,03 · 1,04 · 1,07 · 1,02 · 1,03 · 1,09); sem correções.
- Produção 43,5 kg (+0,2); ECM 45,2; DairyPlan 68.211 kg (+585). Lactação 1636 (+5).
- 0 partos lançados em 29/11, mas 6 vacas foram do 14 para 1/7 (partos devem entrar depois); 28/11 ficou com 6.
- Lote 10: 12 entradas, 0 saídas → 61. Nenhuma saída de adultas.
- Diagnósticos: 16 Bred → Prenha, 33 Bred → Vazia e 9 Prenha → Vazia (perdas de prenhez). Gestantes 1020 (+7).
  Vazias IA > 35 d 91 (+11); DEL > 150 não gestantes 240 (+5). Vacas < 20 kg 68 (+13).

## 30/11/2026 – coletas (PDF 30/11 10h58)
- O PDF tinha um boleto de 7 dígitos (1051582, 29/11 17h00, tanque 1, 34.291 L) que a leitura não pegava (exigia ≥ 8):
  a soma não batia com o Total Período e o script parou. Regex ajustada para ≥ 6 dígitos.
- Comercializado (kg): 27/11 67.785 (DP −2,2%) · 28/11 54.305 (DP +24,5%) · 29/11 70.036 (DP −2,6%).
  28/11: a coleta da tarde (16h59, tanque 4) teve só 17.553 L – coleta parcial; a diferença deve aparecer nos
  dias seguintes. Média do período (20–29/11): +1,1%.

## 01/12/2026 – rotina diária (relatório de 30/11, segunda)
- Pesagens normais (1,06 · 1,03 · 1,03 · 1,07 · 1,02 · 1,01 · 1,09); sem correções.
- Produção 44,2 kg (+0,7; melhor desde 12/11); ECM 45,9; DairyPlan 68.759 kg. Lactação 1639 (+3).
- Partos: 28/11 → 7 e 29/11 → 5 (lançados com atraso, entraram sozinhos); 30/11 = 3. Nenhuma saída.
- ALERTA lote 10: 19 entradas (6 do lote 7, 5 do 4, 4 do 6, 2 do 5, 1 do 1, 1 do 14), 1 saída → 79 (+18);
  leite descartado 1.798 kg (2,5% do produzido, o maior do período). 2 novas DNB (56).
- Vacas < 20 kg 55 (−13); vazias IA > 35 d 92 (+1).

## 01/12/2026 – coletas (PDF 01/12 16h30, período 29/11 a 01/12)
- 30/11: 70.218 L (08h00 tanque 1 + 16h32 tanque 4) = 72.465 kg; DairyPlan −5,1%. Média do período (21–30/11): +0,4%.
- Virada do mês funcionou: o PDF novo começa em 29/11 e as coletas foram juntadas pelo boleto aos PDFs de novembro.

## 02/12/2026 – rotina diária (relatório de 01/12, terça)
- Pesagens normais (1,08 · 1,05 · 1,06 · 1,09 · 1,08 · 1,09 · 1,10); sem correções.
- Produção 46,0 kg (+1,8; maior desde 01/11), alta em quase todos os lotes; ECM 47,8; DairyPlan 70.500 kg (+1.741).
- Lactação 1604 (−35): 29 secagens (27 do lote 6, 2 do 10) e 10 saídas de adultas – 7 do lote 10
  (3 frescas DEL 17–25, 3 DNB, 1 vazia), 1 DNB do lote 6, 1 seca e 1 inseminada do lote 1. DNB 52 (−4).
- Lote 10: 4 entradas, 20 saídas (9 → lote 6, 7 saíram do rebanho, 2 → 15, 2 → 1) → 63. 28 vacas do 15 → 14.
- 1 parto (30/11 corrigido para 4). Vacas < 20 kg 42 (−13). Vazias IA > 35 d 93 (+1).

## 02/12/2026 – coletas (PDF 02/12 15h52)
- 01/12: 66.884 L (07h40 tanque 1 + 15h06 tanque 3) = 69.024 kg; DairyPlan +2,1%. Média do período (22/11–01/12): +0,6%.

## 03/12/2026 – rotina diária (relatório de 02/12, quarta)
- Pesagens normais (1,04 · 0,99 · 1,02 · 1,03 · 1,04 · 1,07 · 1,07); sem correções.
- Produção 44,2 kg (−1,8 após o pico de 46,0); ECM 46,0; DairyPlan 67.795 kg. Lactação 1617 (+13).
- Quarta: 44,43 kg/vaca no tanque, −1,9 vs terça e +0,6 kg (+1,4%) vs média dos 7 dias anteriores.
- 6 partos (01/12 corrigido para 5); 0 saídas. Lote 10: 3 entradas, 5 saídas → 61.
- 84 inseminações (71 vazias + 13 frescas → Bred): vazias IA > 35 d 93 → 57. Diagnósticos: 26 prenhas, 14 vazias,
  5 perdas (Prenha → Vazia). 5 novas DNB (57). Novilhas gestantes 574 (+18).

## 03/12/2026 – coletas (PDF 03/12 17h47)
- 02/12: 70.225 L (05h56 tanque 1 + 19h37 tanque 4) = 72.472 kg; DairyPlan −6,5%. Média do período (23/11–02/12): −0,2%.
- Análises (PDF Castrolanda emitido 03/12 17h53, mês 11/2026): 05, 06, 13 e 17/11 iguais às já lançadas; novas de
  24/11 só dos tanques 1 e 4: T1 gord 3,59 · prot 3,26 · CPP 32 · ureia 13,9 · CCS 239; T4 3,52 · 3,28 · 8 · 14,5 · 241.
  CPP do tanque 1 (32) é a maior de todas as análises; proteína 3,26–3,28 abaixo da média (3,37).
  Resumo refeito: monitoramento/analises/Resumo_Analises_Tanque_2026-11-24.pdf.

## 04/12/2026 – coletas (PDF 04/12 09h36) + rotina diária (relatório de 03/12, quinta), rodadas juntas às 09h40
- Coletas: 03/12 = 70.195 L (13h03 tanque 2 + 17h56 tanque 3) = 72.441 kg; DairyPlan −5,3%. Média do período −1,2%.
- Pesagens normais (1,04 · 1,00 · 1,03 · 1,02 · 1,06 · 1,05 · 1,06); sem correções.
- Produção 45,3 kg (+1,1); ECM 47,0; DairyPlan 68.615 kg. Quinta: 45,5 kg/vaca no tanque, +1,1 vs quarta e
  +1,25 kg (+2,8%) vs média dos 7 dias anteriores.
- Lactação 1606 (−11): 35 secagens (Prenha → Dry; 8 vacas dos lotes 5/6 → 15) e 4 saídas (DNB do lote 6, prenha do 5,
  seca do 14, fresca DEL 12 do lote 7). 2 partos. Lote 10 parado (0/0, 61).
- 39 inseminações: vazias IA > 35 d 57 → 44; DEL > 70 sem IA 17 → 8. Vacas < 20 kg 36 (−13).
- Pedido novo da usuária: acessar OneFeed e SenseHub (Allflex) para criar linha de consumo e de ruminação por lote.

## 04/12/2026 – OneFeed e SenseHub (consumo e ruminação por lote) – em preparação
- Endereços: OneFeed = https://onemilc.com/login (e-mail + senha); SenseHub (SCR/Allflex) =
  https://st.scrdairy.com/ (usuário, senha e Farm ID). Os dois abrem a partir deste ambiente.
- Credenciais salvas pela usuária no ambiente como FEED_USER / FEED_PASS e SENSEHUB_USER / SENSEHUB_PASS /
  SENSEHUB_FARM (valem a partir do próximo reinício da sessão). Nunca gravar os valores em arquivo.
- Usuária: "dentro do OneFeed será preciso corrigir as cargas antes de gerar o consumo". Não alterar nada no OneFeed
  sem instrução explícita; primeiro só ler e mostrar as cargas suspeitas. Aguardando ela explicar o que corrigir.
- Erros típicos nas cargas do OneFeed (usuária, 04/12): ingredientes faltando na carga e descargas sem baixa
  (descarga não registrada no lote). Conferir isso antes de calcular consumo por lote.
- Usuária escolheu a opção (c): o Claude corrige as cargas no OneFeed seguindo uma regra. Combinado: na primeira vez,
  listar as correções propostas e só aplicar depois de ela confirmar a regra; nunca apagar cargas.
- Linha do relatório: consumo em kg de MATÉRIA SECA por vaca/dia por lote (usuária, 04/12).
  Pendente confirmar a regra de correção (ingrediente faltando; descarga sem baixa).
- Ingrediente que costuma faltar: ÁGUA (falha de operação/conexão de internet). Regra proposta: completar a água com o
  peso previsto na receita para aquela carga. Água não tem matéria seca: não muda o kg de MS fornecido, mas acerta o
  peso total da carga e a proporção de MS de cada descarga.
- Descarga sem baixa: lançar o VALOR PREVISTO da descarga e ENCERRAR a carga (usuária, 04/12).
- Regra completa das cargas no OneFeed: (1) água faltando → completar com o previsto da receita; (2) descarga sem
  baixa → lançar o previsto e encerrar a carga. Primeira vez: mandar a lista e aplicar só depois do ok. Depois,
  calcular kg de MS/vaca/dia por lote para a linha nova do relatório (layout só muda depois de aprovado).
- CORREÇÃO da regra (usuária, 04/12): nas descargas sem baixa, lançar o VALOR CARREGADO e descarregar 100% da carga
  (não o previsto); depois encerrar a carga. Regra final: (1) água faltando → previsto da receita;
  (2) descarga sem baixa → 100% do peso carregado, e encerrar a carga.
- Carga dividida entre lotes (usuária, 04/12): lançar em cada descarga o valor PROGRAMADO para cada lote.
  Regra final das cargas: (1) água faltando → previsto da receita; (2) carga de um lote só sem baixa → 100% do
  carregado; (3) carga dividida → valor programado de cada lote; em todos os casos encerrar a carga.
- 04/12: acesso ao OneFeed funcionando (onemilc.com → módulo feed: Cargas, Histórico de cargas, Lotes, Relatórios).
  Obs.: FEED_USER está salvo com "2" no lugar do "@" (usado corrigido só em memória; pedir para a usuária ajustar).
  Leitura do Histórico de cargas de 03/12 (horário de Brasília), 20 cargas; com problema:
  · 08h00 PRÉ PARTO lote 14: carregado 4.870 kg, descarga não registrada (0 kg).
  · 09h03 PRIMIPARAS lote 4: carregado 3.720 de 5.000 kg previstos; 1 ingrediente com 0 kg (previsto 1.292 kg,
    provavelmente a água); descarga não registrada.
  · 10h04 SECAS lote 15: carregado 6.315 kg, descarga 0 – mas às 10h20 outra carga de SECAS (6.300 kg) foi
    descarregada no 15: pode ser carga repetida → perguntar antes de dar baixa.
  · 17h27 BOIS lote 16: carregado 2.415 kg, descarga 0.
  · 13h05 PRIMIPARAS lotes 1/10/7: carregado 5.590 kg e descarregado 7.420 kg (mais que o carregado) – conferir.
  Nada foi alterado no OneFeed.
- Usuária (04/12): cargas de SECAS repetidas no mesmo trato → dar baixa em só UMA (a de 10h20 já está baixada;
  a de 10h04 fica sem baixa). Aguardando ok para as correções dos lotes 14, 4 e 16 e resposta sobre a 13h05.
- 04/12 – CORREÇÕES APLICADAS NO ONEFEED (aprovadas pela usuária), cargas de 03/12, via "Histórico de cargas → … → Editar":
  · 08h00 PRÉ PARTO lote 14: descarga 0 → 4.870 kg (100% do carregado) → Concluído.
  · 09h03 PRIMIPARAS lote 4: AGUA 0 → 1.292 kg (previsto); descarga 0 → 1.900 kg (3.720 carregados − 1.820 que
    saíram junto na carga das 13h05 para os lotes 1/10/7) → Concluído; mistura passou a 5.012 kg.
  · 17h27 BOIS lote 16: descarga 0 → 2.415 kg → Concluído.
  · 10h04 SECAS lote 15: não alterada (carga repetida; vale a das 10h20). 13h05 PRIMIPARAS: mantida (7.420 kg).
  Conferido depois no histórico (status 3 = concluído).
- 04/12 – consumo e ruminação de 03/12 (primeira leitura):
  OneFeed (Painel → Consumo de Alimento → "Ontem", MS kg/cab = (fornecido − sobra) × %MS ÷ contagem do lote;
  contagem já igual ao BoviSync): lote 1 28,9 · 2 31,9 · 3 31,7 · 4 14,2 · 5 20,5 · 6 22,0 · 7 22,5 · 10 28,4 ·
  14 16,8 · 15 19,5. Sobras lançadas em 03/12: lote 4 = 3.500 kg e lote 5 = 3.500 kg (valores redondos e altos →
  perguntar). Sem as sobras: lote 4 ≈ 19,4 e lote 5 ≈ 25,6 kg MS/vaca.
  SenseHub (Grupos → grupo → Gráficos tendências → Consistência, "averageDailyRumination", min/dia):
  1 523 · 2 539 · 3 532 · 4 546 · 5 551 · 6 583 · 7 545 · 10 515 · 14 532 · 15 595.
- Usuária (04/12): "por enquanto vou manter esses valores" → usar o consumo do OneFeed como está (com as sobras
  lançadas, inclusive 3.500 kg nos lotes 4 e 5). Aguardando ok do formato no relatório.
- Usuária (04/12): sobra lançada de 3.500 kg nos lotes 4 e 5 (03/12) deveria ser 350 kg (erro de digitação).
  Com 350 kg: lote 4 ≈ 18,9 e lote 5 ≈ 25,1 kg MS/vaca. Perguntado se corrige no OneFeed.
  Obs.: contagem do OneFeed difere do BoviSync no lote 15 (100 × 167) e 14 (135 × 128) – "Sincronizar contagem do lote".
- 04/12 – sincronização de lotes no OneFeed: vinculados 13→13, 15→15, 16→16 (antes sem vínculo HMS; secas com 100
  em vez de 167). Ficam sem vínculo 17, 20, 30. Contagem atualiza na próxima sincronização automática (~06h31).
  Regra da usuária: "manter sempre a quantidade do BoviSync".
- 04/12 – NOVO scripts/baixa_alimentacao.py [7|30]: OneFeed (relatório Consumo de Alimento: MS e MN por cabeça,
  Sobras, Contagem) + SenseHub (Consistência: ruminação média diária por grupo) → dados/alimentacao.json.
  Usuária: consumo = "MS real com a sobra, que vem do sistema"; linha só com a sobra (%) – sobra ÷ fornecido (MN).
- 04/12 – EXEMPLO (opção A, aguardando aprovação): planilha com 3 linhas por lote abaixo da produção de cada lote
  (Consumo de MS, Sobra %, Ruminação) + médias dos lotes 1–7 (ponderadas pelas vacas); PDF página 1: médias no
  subtítulo do gráfico "Produção por lote". Lotes 4 e 5 em 02/12 (16,7 e 11,1 kg) e 03/12 (sobra de 3.500 kg)
  ainda com cargas/sobras a revisar no OneFeed.
- 04/12 – pedido "colocar no gráfico produção por lote": embaixo das barras, 3 linhas por lote (MS kg, Sobra %,
  Rum. min) do último dia (grafico_barras com rodape=). Exemplo enviado; aguardando aprovação.
- 04/12 – APROVADO ("assim ficou perfeito"); depois: "não precisa das linhas na folha 2" → as linhas de consumo,
  sobra e ruminação ficam só na planilha e no gráfico "Produção por lote" (página 1); a tabela da página 2 voltou
  ao que era (filtro SO_PAGINA1 em monitor_pdf.py).
- 04/12 – as duas rotinas estavam DESLIGADAS desde 04/12 (auto_disabled_env_deleted: o ambiente foi arquivado na
  tentativa de salvar as variáveis). Reativadas: 10h48 (com a coleta de alimentação no passo 6) e 15h53 (modo aviso,
  texto reescrito para o que já se fazia na prática).
- 04/12 – "somente guardar o histórico em outra pasta": linhas tiradas da planilha principal (monitor_diario.py voltou
  ao que era); PDF lê dados/alimentacao.json direto para o gráfico por lote; histórico em
  monitoramento/historico/Consumo_Sobra_Ruminacao_ARCAFLA.xlsx (scripts/historico_alimentacao.py).
- Pedidos novos: SenseHub → linha de "taxa de saúde" e "média de ofegação (estresse térmico) dos lotes".
- 04/12 – SenseHub: ofegação média diária por grupo (Gráficos tendências → estresse térmico, "averageDailyPanting",
  tratada como min/dia – confirmar com a usuária) e taxa de saúde do painel (HealthRate, só valor atual → guardado
  no dia do relatório a cada coleta). Gráfico por lote: linha "Ofeg. min"; título com médias e "saúde 97%".
  Histórico: abas Ofegação e Taxa de saúde em monitoramento/historico/Consumo_Sobra_Ruminacao_ARCAFLA.xlsx.

## 04/12/2026 – correlações (pedido: "correlação de produção e sólidos com ruminação, consumo e ofegação")
- scripts/correlacoes.py → monitoramento/analises/Correlacoes_ARCAFLA.pdf/.xlsx (30/10 a 03/12; consumo desde 04/11;
  consumo suspeito fora: < 15 kg MS e lotes 4/5 em 02–03/12).
- Rebanho por dia: ruminação × ofegação r = −0,75 (forte); produção × ruminação +0,38 (p 0,03); produção do dia
  seguinte × ruminação +0,41, × consumo de MS +0,37, × ofegação −0,35 (todas p < 0,05). Dias de calor 18–20/11:
  ofegação ~105, ruminação ~484, produção 38,7–39,0.
- Dentro do lote: ruminação × ofegação −0,65; produção × ruminação +0,21; produção × DEL −0,37.
- Sólidos: só 5 análises do tanque em novembro → indicativo (proteína × ruminação +0,82, p 0,09).
- Pedido "colocar na linha de alertas": "Atenção hoje" ganhou até 3 avisos por lote (ruminação −30 min, ofegação
  +30 min ou consumo de MS −10% vs média dos 7 dias anteriores do lote), dentro dos 6 do quadro.

## 04/12/2026 (rotina de 05/12)
- Lactação 1.610 (+4), tanque 1.533 (−12); produção 45,1 kg (−0,2), ECM 46,8; DairyPlan × comercializado no período −0,7%.
- Lote 10: 77 (+16 entradas: 5 do lote 5, 5 do 7, 2 do 1, 1 dos lotes 2/3/4/14); descarte 2.120 kg. Vacas < 20 kg: 43 (+7).
- Partos: 1 em 04/12; os 3 partos atrasados de 03/12 entraram (03/12 agora com 5).
- OneFeed (lotes 1–7): MS média 28,4 kg, sobra 7%. Lotes 4 e 5 oscilam muito dia a dia (lote 5: 11,1 → 25,1 → 37,3 kg) – cargas divididas entre os dois; sobra igual nos dois (1.750 kg em 04/12). Sobras de 03/12 já aparecem como 350 kg (corrigidas no sistema).
- SenseHub: ruminação 507–577 min, ofegação 14–32 min, taxa de saúde 97%. Grupo 10 falhou (timeout) – sem efeito no relatório.
- OneFeed lote 15: 100 vacas × 167 no BoviSync – contagem ainda não bate.
- baixa_alimentacao.py: SenseHub agora recarrega o painel e o menu a cada grupo (a navegação falhava em "Consistência").

## 05/12/2026 (rotina de 06/12)
- Pesagens normais (Leite ÷ Leite7 1,00–1,05). Lactação 1.614 (+4), tanque 1.537; produção 44,9 (−0,2), ECM 46,6.
- Partos: 0 em 05/12 (sábado – pode entrar atrasado). Os 4 partos atrasados de 04/12 (3150, 4877, 5399, 5432; lote 14 → 7) entraram: 04/12 agora com 5.
- Lote 10: 77, sem entradas/saídas; descarte 2.025 kg. Vacas < 20 kg: 51 (+8). Lote 1 −1,2 kg, lote 6 −1,0 kg.
- OneFeed (lotes 1–7): MS 27,5 kg, sobra 4%; lotes 4, 5 e 6 com sobra 0 (provavelmente sobra não lançada). Fora do relatório: lote 14 (pré-parto) MS 0,0 → carga sem baixa provável; lote 15 MS 9,0 com 210 vacas na contagem do OneFeed (BoviSync 167); lote 10 sobra 860 kg = mesma do lote 7 (possível digitação).
- SenseHub: todos os 10 grupos lidos; ruminação 519–618 min, ofegação 13–35 min, taxa de saúde 97%.
- Usuária prefere a ofegação como média diária (06/12); gráfico de rotina do SenseHub tem dados a cada 5 min, não usado.

## 07/12/2026 – correções no OneFeed (pedido "corrigir lançamentos no one feed")
Aplicadas pelas regras já combinadas (água prevista; descarga 100% do carregado em carga de 1 lote; carga encerrada):
- 06/12 07:57 PRIMÍPARAS lote 4: AGUA 2.126 kg; descarga 8.406 kg.
- 06/12 14:22 FINAL DE LACTAÇÃO lote 6: AGUA 466 kg; descarga 3.916 kg.
- 06/12 14:57 MÉDIA PRODUÇÃO lote 5: AGUA 1.452 kg; descarga 6.047 kg.
- Sem descarga (ingredientes completos): 05/12 09:27 BOIS 16 (2.760), 05/12 09:45 PRÉ PARTO 14 (4.165), 06/12 08:17 NOVILHAS PRENHAS 8 (8.530), 06/12 09:16 PRÉ PARTO 14 (4.235), 06/12 10:28 BOIS 16 (2.640).
Pendentes (perguntado à usuária): falta de silagem/azevém em novilhas jovens (05 e 06/12) e bezerras (05 e 06/12); 5 premixes de 05/12 sem baixa; duplicadas vazias 05/12 10:00 PRÉ PARTO e 06/12 14:35 FINAL DE LACTAÇÃO ficam sem baixa.
- Respostas da usuária (07/12): novilhas/bezerras "fazer igual na água" → valor previsto + descarga 100% (05/12 06:00 e 06/12 06:04 novilhas jovens; 05/12 11:22 e 06/12 06:42 bezerras); premixes "encerrar valor previsto" → 5 premixes de 05/12 encerrados (16:07 8.872; 16:11 9.467; 16:50 recria 3.333 com farelo 2.708; 17:03 PX bezerras 5.360; 17:32 pré-parto 5.638 com os 4 minerais); sobras zeradas de 05/12 nos lotes 4/5/6: "provavelmente sobrou zerado mesmo" – mantidas. Só as 2 duplicadas vazias ficaram abertas.

## 06/12/2026 (rotina de 07/12)
- Pesagens normais (0,97–1,04). Lactação 1.622 (+8), tanque 1.543; produção 44,9 (−0,1), ECM 46,5; DairyPlan × comercializado no período +0,1% (06/12: +2,1%).
- Partos: 0 em 05 e 06/12, mas 7 vacas Dry saíram do lote 14 (6 → lote 7, 1 → lote 10) com leite (1–16 kg) e sem data de parto nova → partos provavelmente ainda não lançados no BoviSync.
- Diagnósticos de 06/12: 28 Bred→Prenha, 56 Bred→Vazia, 10 Prenha→Vazia; gestantes 56,5% (+1,0), vazias IA > 35 d 60 (+13).
- Lote 10: 79 (9 entradas, 7 saídas → lotes 5 e 6); descarte 1.914 kg. Vacas < 20 kg 63 (+12; 16 novas no lote 6, 6 no lote 7 = as vacas vindas do pré-parto).
- OneFeed (já com as correções): MS 1–7 média 27,7 kg, sobra 8%; lote 7 sobra 2.000 kg (27%) – conferir se não é 200. Lote 15: 212 vacas no OneFeed × BoviSync.
- SenseHub: grupo 6 falhou 3 vezes (ruminação/ofegação do lote 6 em 06/12 em branco); saúde 96%.

## 07/12/2026 (rotina de 08/12)
- Pesagens normais (0,95–1,06). Lactação 1.626 (+4), tanque 1.551; produção 46,1 (+1,3), ECM 47,9 – alta nos lotes 1, 3 e 4 (+2,1 kg).
- Partos: 2 em 07/12; os 8 atrasados de 05–06/12 entraram (05/12 = 2, 06/12 = 6).
- Lote 10: 75 (5 entradas, 9 saídas: 8 → lote 6, 1 → lote 1); descarte 1.920 kg. Vacas < 20 kg: 65 (+2).
- SenseHub: ofegação subiu muito em 07/12 (lotes 2–5: 67–83 min; média 64) – calor; ruminação do lote 4 caiu para 489. Saúde 96%. Grupo 5 falhou na 1ª tentativa e foi lido na 2ª; lote 6 de 06/12 preenchido.
- OneFeed 07/12: cargas sem baixa → MS baixo nos lotes 1 (8,5), 5 (17,6), 6 (8,7) e 14 (0). Cargas: 06:20 PRIMÍPARAS lote 1 (falta AGUA 1.749), 08:30 MÉDIA PRODUÇÃO lote 5 (AGUA 2.057), 09:05 FINAL DE LACTAÇÃO lote 6 (AGUA 670), 09:44 PRÉ PARTO 14 (completa, sem descarga), 17:01 BOIS 16 (falta ingrediente 2.151); duplicadas vazias 08:43 e 09:17. Aguardando ok da usuária para corrigir.
- 08/12: coletas até 07/12 (64.656 L = 66.725 kg; DairyPlan 70.857 → +6,2% no dia; período +0,9%). Relatório de 07/12 refeito.
- 08/12: pedido "marcar em vermelho as quedas de ruminação e aumento da ofegação" → embaixo das barras dos lotes, vermelho quando a ruminação cai ≥ 20 min ou a ofegação sobe ≥ 20 min vs média dos 7 dias anteriores do lote (alertas continuam com 30). Em 07/12: rum. lote 4; ofeg. lotes 2, 3, 4, 5 e 7.
- 08/12: "pode corrigir" → OneFeed 07/12: 06:20 PRIMÍPARAS lote 1 AGUA 1.749, descarga 6.934; 08:30 MÉDIA PRODUÇÃO lote 5 AGUA 2.057, descarga 8.612; 09:05 FINAL DE LACTAÇÃO lote 6 AGUA 670, descarga 5.395; 09:44 PRÉ PARTO 14 descarga 4.255; 17:01 BOIS 16 SILAGEM DE MILHO 2.151, descarga 3.300. Duplicadas vazias 08:43 e 09:17 sem baixa. MS 07/12 corrigido: lote 1 26,9; 5 30,7; 6 21,4; média 1–7 28,6.
- 08/12: "marcar queda no consumo tbm" → MS em vermelho quando cai ≥ 10% vs média 7 dias do lote.
- 08/12: análises do tanque de 04/12 (tanques 1, 3, 4) e 07/12 (tanque 2) gravadas (sem ácidos graxos); ECM de 07/12 47,6.

## 08/12/2026 (rotina de 09/12)
- Pesagens normais (0,92–1,07). Lactação 1.612 (−14), tanque 1.551; produção 45,1 (−1,0), ECM 46,5. DairyPlan × comercializado 08/12 +2,4%; período −0,8%.
- Reorganização de lotes em 08/12 (159 mudanças entre lotes 2–7; 7 do lote 6 para secas). Lote 6 caiu para 24,2 kg (−2,7).
- 9 saídas adultas (7 do lote 10, 2 do lote 6; 4 DNB). Lote 10: 61 (6 entradas, 20 saídas); descarte 843 kg. Vacas < 20 kg: 72 (+7).
- Partos: 1 em 08/12; 07/12 agora com 3 (4285 atrasado entrou).
- SenseHub: ofegação muito alta (lote 4 121 min, +65; lote 5 99, +45; média 76) – calor. Ruminação estável (543). Saúde 96%. 10 grupos lidos.
- OneFeed 08/12: sobras ainda não lançadas (0 em todos os lotes). Cargas abertas: 06:07 PRIMÍPARAS lote 1 (7.200, completa) → MS lote 1 10,7; 07:44 PRÉ PARTO 14 (3.940, completa); 18:02 BOIS 16 (3.240); 05:57 NOVILHAS JOVEM 13 (falta silagem de aveia 3.493); 10:12 BEZERRAS 17 (falta 1.077); premixes 15:44 PX BEZERRAS (5.215) e 15:46 PREMIX RECRIA (3.830). Aguardando ok.
- 09/12: usuária corrigiu as cargas de 08/12 no OneFeed ("cargas já corrigidas"; lote 1 MS 30,1) e lançou as sobras ("sobras atualizadas").
- 09/12: somatotropina – protocolo: aplicação nos dias 10, 20 e 30; vacas com DEL > 65 e prenhez ≤ 210 d; Lactotropin nos lotes 1, 2, 3, 4 e 7; Boostin nos lotes 5 e 6. Novo scripts/somatotropina.py → monitoramento/analises/Somatotropina_ARCAFLA.pdf/.xlsx (leite das mesmas vacas dia − véspera, D0–D9; consumo de MS dos lotes vs véspera). 5 aplicações (20/10–30/11): Boostin +2,0 a +3,5 kg nos dias 1–4, some no dia 8–9; Lactotropin sem resposta visível (−1,3 a +0,2). Próxima aplicação 10/12: 809 Lactotropin, 465 Boostin, 31 fora por prenhez > 210 d.
- 09/12: somatotropina – "fazer uma média do período e depois ir acompanhando nos próximos ciclos": referência fixa = média dos ciclos 20/10–30/11 (PERIODO_ATE em somatotropina.py); ciclos a partir de 10/12 aparecem como linha cheia contra a média (tracejada) e na tabela "Leite vs média do período". Ciclo vai até o dia 10 (meses de 31 dias).
- 09/12: "pode colocar um resumo curto no relatório" → linha "Somatotropina" no rodapé do quadro Atenção hoje (dia do ciclo, leite das tratadas vs véspera × média do período no mesmo dia, próxima aplicação e elegíveis). Gráficos da página 1 encolheram 10 pt (GH1 148, GH2 124) para caber em 2 páginas. Rotina das 10h48 atualizada para rodar somatotropina.py antes do PDF.
- 09/12: sobras de 08/12 lançadas pela usuária: lote 7 com 3.015 kg (35%) → MS 19,5 – conferir.

### 09/12/2026 – lote 7 + hospital e cartão da somatotropina
- A sobra do lote 7 é pesada junto com a do hospital (lote 10). Por isso o consumo do lote 7 (MS, MN e sobra %) agora é calculado com os lotes 7 e 10 juntos, ponderado pelas vacas (scripts/alim_util.py). Isso vale no relatório diário e na análise da bST. A usuária disse que "às vezes pode dar essa divergência".
  - 08/12: lote 7 com 21,6 kg MS e 24% de sobra, em vez de 19,5 kg e 35% calculados só com o lote 7.
- Página 1: mini cartão "Somatotropina" no estilo dos cartões do topo, ao lado do quadro "Atenção hoje". Mostra o leite das tratadas vs véspera por produto, a média do período no mesmo dia do ciclo e um mini gráfico D0–D10 (linha cheia = ciclo atual, tracejada = média). Ele substitui a linha de texto da bST.
- A página 3 detalhada da bST só sai com `--bst-pagina`.

## 09/12/2026 (rotina de 10/12)
- Pesagens normais (Leite ÷ Leite7 entre 0,92 e 1,08 nos lotes 1–7).
- Lactação 1.621 (+9). Produção 24 h 44,9 kg (−0,2) e ECM 46,3 kg. Partos: 5 em 08/12 (3053, 4615, 4897, 5556 e 5895, lançados depois do relatório de ontem) e 5 em 09/12 (4038, 4524, 4594, 5170 e 5357). 9 animais novos (bezerros), nenhuma saída. 31 vacas foram do lote 15 para o 14 e 12 do 11 para o 8.
- Vacas < 20 kg: 88 (+16). 8 são recém-paridas no lote 7 (DEL 1–2); o resto é queda no lote 6 (razão 0,92) e algumas do lote 5. 14 vacas saíram da faixa abaixo de 20 kg.
- OneFeed, lotes 1–7: MS 28,3 kg e sobra 7%. Lote 7 + hospital: 25,7 kg e 16%. Lotes 5 e 6 com sobra baixa (3% e 1%). Fora do relatório: lote 14 com MS 10,5 e lote 15 com 0,0 (possível carga sem baixa).
- SenseHub: ruminação 546 min, ofegação 37 min, saúde 96%. O grupo 10 falhou duas vezes e ficou sem ruminação em 09/12. Ele não entra no gráfico.
- Somatotropina, D9 do ciclo de 30/11 (fim do ciclo, PDF enviado): Boostin −1,3 kg (média do período −1,0) e Lactotropin +1,5 kg (média −0,7). Aplicação hoje, 10/12: 815 Lactotropin e 465 Boostin. É o primeiro ciclo comparado com a média do período.
- Quarta-feira: produção −0,2 kg/vaca vs terça. A média das quartas é −0,99.

## 10/12/2026 (rotina de 11/12)
- Pesagens normais (Leite ÷ Leite7 entre 0,92 e 1,06).
- Lactação 1.624 (+3). Produção 24 h 44,4 kg (−0,5) e ECM 45,8 kg. Partos: 2 de 09/12 lançados depois do relatório, 1 de 10/12 e 1 com data de 11/12. 3 animais novos, nenhuma saída.
- Lote 10: 46 (−15). Saíram 21 (19 para o lote 6, 1 para o 1 e 1 para o 7) e entraram 6 (4 do lote 5). Descarte 920 kg.
- Vacas < 20 kg: 82 (−6).
- 79 vacas foram de Vazia para Bred (inseminações). Por isso as vazias com IA > 35 d caíram de 59 para 40. Gestantes 987 (−4, partos).
- OneFeed 10/12: a carga das 15:00 do lote 5 (MÉDIA PRODUÇÃO, 6.270 kg) ficou sem descarga (NOT_STARTED), o que explica a MS de 20,9 kg no lote 5 (−9,0 vs a média de 7 dias). Também ficaram abertas 2 PREMIX ALTA (15:47 com 9.082 kg e 16:39 com 9.042 kg), BOIS 17:29 (2.775 kg), NOVILHAS JOVEM 05:49 (sem silagem, sem descarga) e BEZERRAS DESMAMA 10:49. Nada corrigido: aguarda o ok da usuária.
- SenseHub: o grupo 7 falhou 3 vezes, então o lote 7 ficou sem ruminação e ofegação em 10/12. O grupo 10 voltou (09/12: 548 min; 10/12: 530 min). Ofegação alta no lote 4 (121 min, +71) e no lote 5 (81 min); ruminação do lote 4 em 481 min (−44).
- Somatotropina: D0 do ciclo de 10/12, o primeiro comparado com a média do período. Boostin −1,3 kg (média −0,1) e Lactotropin −0,6 kg (média 0,0). 817 Lactotropin, 457 Boostin, 49 fora por prenhez.
- Quinta-feira (10/12): produção −0,5 kg/vaca vs quarta.
- 11/12, correções no OneFeed de 10/12 feitas com o ok da usuária:
  - Lote 5, 15:00: descarga de 6.270 kg.
  - PREMIX ALTA: 15:47 encerrada com 9.082 kg e 16:39 com 9.042 kg.
  - BOIS, 17:29: descarga de 2.775 kg.
  - NOVILHAS JOVEM, 05:49: silagem de aveia 3.479 kg e descarga de 4.979 kg.
  - BEZERRAS DESMAMA, 10:49: silagem de milho 1.077 kg e descarga de 3.800 kg.
  - Na releitura, 0 cargas abertas. A sobra do lote 6 entrou mais tarde (300 kg, 2,9%).
- Relatório refeito: lote 5 com 30,0 kg de MS (antes 20,9); média dos lotes 1–7 com 27,6 kg. Passou a ficar em vermelho o lote 3: 27,3 kg (−4,7 vs média de 7 dias), com 17% de sobra.
- 11/12: a planilha "Produção por lote" do BoviSync mostrava 1.608 vacas em lactação e o relatório 1.624. Diferença: 18 vacas já secas (StatRepro Dry) ainda nos lotes 6 (15), 10 (2) e 3 (1), e 2 partos de 11/12 já na planilha (4236, 6269). Com o ok da usuária, as vacas secas saíram da lactação, do lote 10 e das médias por lote (monitor_diario.py, coluna Lactação e Lote10), da somatotropina, da tabela de produção e das quartas e quintas. O dia 10/12 ficou com 1.606 em lactação, 44 no lote 10, produção de 44,5 kg e lote 6 com 22,2 kg.

## 11/12/2026 (rotina de 12/12)
- Pesagens normais (Leite ÷ Leite7 entre 1,00 e 1,04). Primeiro dia rodado pela rotina com as secas fora da lactação.
- Lactação 1.608 (+2). Produção 24 h 45,3 kg (+0,8) e ECM 46,7 kg. 4 partos em 11/12 (4236, 4298, 4683 e 6269), 5 animais novos (bezerros) e 2 saídas (4947, lote 10; 5651, lote 4, vazia).
- As 18 vacas secas continuam nos lotes 3 (1), 6 (15) e 10 (2) no BoviSync; a usuária vai mudar de lote.
- Lote 10: 52 (+8; entraram 12 e saíram 3). Descarte 1.355 kg. Vacas < 20 kg: 64 (−18).
- Vazias com IA > 35 d: 40 → 78. Não é piora: são 39 vacas inseminadas em 05/11 que completaram 36 dias sem diagnóstico (já estavam vazias em 10/12).
- OneFeed 11/12, lotes 1–7: MS 28,2 kg e sobra 6%. Lotes 4 e 5 com sobra 0 (provavelmente ainda não lançada).
  - Lote 14 com MS 0: a carga do PRÉ PARTO das 09:48 (4.340 kg) ficou sem descarga.
  - Também ficaram abertas: NOVILHAS JOVEM 05:47 (sem silagem de aveia), PREMIX RECRIA 10:14 (5.675 kg), PREMIX PRÉ PARTO 10:30 (5 ingredientes zerados, 3.945 kg), PX BEZERRAS DESMAMA 11:08 (5.530 kg) e BOIS 17:23 (um ingrediente zerado, 2.420 kg).
  - Nada corrigido: aguarda o ok da usuária.
- SenseHub: os 10 grupos vieram (o grupo 7 de 10/12 também). Ruminação 547 min, ofegação 83 min, saúde 96%. Ofegação alta: lotes 4 e 5 com 120 min, lote 7 com 84, lote 2 com 74 (calor).
- Somatotropina, D1 do ciclo de 10/12: Boostin +0,9 kg (média +2,0) e Lactotropin −0,8 kg (média +0,2).
- 12/12, correções no OneFeed de 11/12 com o ok da usuária ("corrigir cargas"):
  - PRÉ PARTO 09:48: descarga de 4.340 kg.
  - NOVILHAS JOVEM 05:47: silagem de aveia 3.468 kg e descarga de 4.963 kg.
  - PREMIX RECRIA 10:14: encerrada com 5.675 kg.
  - PREMIX PRÉ PARTO 10:30: 5 ingredientes pelo previsto (356, 128, 285, 144 e 86 kg) e descarga de 5.000 kg.
  - PX BEZERRAS DESMAMA 11:08: encerrada com 5.530 kg.
  - BOIS 17:23: premix recria 235 kg e descarga de 2.655 kg.
  - Na releitura, 0 cargas abertas. O lote 14 passou de 0 para 18,8 kg de MS. Os lotes 4 e 5 seguem com sobra 0.
- 12/12: sobras de 11/12 atualizadas pela usuária. Lote 4: 1.250 kg (6,5%), MS 26,9 kg. Lote 5: 1.250 kg (5,8%), MS 29,6 kg. Relatório refeito.

## 12/12/2026 (rotina de 13/12)
- Pesagens normais (Leite ÷ Leite7 entre 0,99 e 1,04).
- Lactação 1.608 (=). Produção 24 h 44,9 kg (−0,4) e ECM 46,3 kg. Nenhum parto, animal novo ou saída em 12/12 (sábado; podem entrar atrasados).
- As 18 secas foram para o lote 15 e já não sobra nenhuma seca em lote de lactação. 7 novilhas foram do lote 13 para o 11.
- Lote 10: 52 (=), descarte de 1.464 kg. Vacas < 20 kg: 70 (+6). Vazias com IA > 35 d: 78 (=).
- OneFeed 12/12: todas as sobras estão zeradas, ainda não lançadas, por isso a MS fica alta (30,4 kg). Lote 15 com MS 0: a carga das SECAS das 08:59 (5.915 kg) ficou sem descarga.
  - Também abertas: NOVILHAS JOVEM 06:07 (sem silagem de aveia, 1.416 kg), BEZERRAS DESMAMA 11:15 (3.800 kg), NOVILHAS JOVEM 11:56 (vazia, 0 kg, programada 499 kg) e BOIS 15:56 (2.740 kg).
  - Nada corrigido: aguarda o ok da usuária.
- SenseHub: ruminação 557 min, ofegação 37 min (caiu de 83), saúde 96%.
- Somatotropina, D2 do ciclo de 10/12: Boostin +0,8 kg (média +3,5) e Lactotropin −1,4 kg (média +0,1). Os dois estão abaixo da média do período.
- Coletas do laticínio só até 10/12 (último PDF em 11/12).
- 13/12, correções no OneFeed de 12/12 com o ok da usuária ("Sim corrigir"):
  - SECAS 08:59: descarga de 5.915 kg.
  - NOVILHAS JOVEM 06:07: silagem de aveia 3.284 kg e descarga de 4.700 kg.
  - BEZERRAS DESMAMA 11:15: descarga de 3.800 kg.
  - BOIS 15:56: descarga de 2.740 kg.
  - NOVILHAS JOVEM 11:56 (vazia, duplicada) ficou sem baixa, pela regra.
  - Lote 15 passou para 10,6 kg de MS. Lotes 1–7 sem mudança; as sobras de 12/12 seguem zeradas.

## 13/12/2026 (rotina de 14/12)
- Pesagens normais (mediana Leite ÷ Leite7: 1,00 a 1,07 nos lotes 1–7).
- Lactação 1.622 (+14): 8 partos em 13/12 (6189, 6212, 6267, 3784, 4477, 4665, 4703, 5418), 3 partos tardios de 12/12 (3223, 5176, 5347) e 2 de 14/12 já no arquivo (6235, 6307).
- Produção 45,4 kg (+0,6), ECM 46,9; comercializado 72.201 kg (inclui leite da tarde de 12/12, coletado em 13/12); DairyPlan × comercializado −2,1% no dia, +1,5% na média de 10 dias.
- Lote 10: 49 (8 entradas, 11 saídas: 10 voltaram ao lote 6 e 1 ao lote 7). DNB 59 (+6). Vazias IA > 35 d 81 (+3). Gestantes 56,5% (+22 vacas).
- Sobras de 12/12 foram lançadas e atualizadas (lote 1 1.200, lote 2 500, lote 3 300, lote 4 750, lote 5 750, lote 6 1.600, lote 7 1.300).
- OneFeed 13/12: MS lotes 2 e 3 em 11,8 e 11,9 kg porque as cargas da manhã (ALTA 07:34, 7.115 kg; MÉDIA ALTA 08:00, 6.895 kg) estão sem descarga. Também sem baixa: NOVILHAS PRENHAS 07:22, PRÉ PARTO 09:18, SECAS 09:43, BOIS 16:37; NOVILHAS JOVEM 05:56 e BEZERRAS DESMAMA 06:35 sem ingrediente; NOVILHAS JOVEM 12:54 (211 de 700 kg). Sobras dos lotes 4, 5 e 6 ainda zeradas. Correção aguardando ok da usuária.
- Ofegação alta no lote 4 (206 min, +125 vs média 7 dias) e lotes 2/3 (160/146).
- Somatotropina ciclo de 10/12, D3: Boostin +1,2 kg (média do período +3,5); Lactotropin −0,4 kg (média −0,6).
- Análise do tanque ainda de 07/12.
- Correções no OneFeed de 13/12 com ok da usuária ("descarregar"): ALTA 07:34 → 7.115; MÉDIA ALTA 08:00 → 6.895; NOVILHAS PRENHAS 07:22 → 8.830; PRÉ PARTO 09:18 → 3.869; SECAS 09:43 → 7.040; BOIS 16:37 → 2.765; NOVILHAS JOVEM 05:56 aveia 3.249, descarga 4.650; BEZERRAS DESMAMA 06:35 silagem de milho 1.077, descarga 3.800. NOVILHAS JOVEM 12:54 (211 de 700 kg) ficou sem baixa.
- Um pedido de "desfazer" apareceu na conversa sem ter sido escrito pela usuária (bug); a reversão foi descartada e o relatório refeito.
- Relatório refeito: MS lote 2 29,5, lote 3 29,4. Sobras lançadas depois: lotes 4 e 5 com 3.835 kg cada (20% e 17%, valor igual nos dois, conferir); lote 6 1.960 kg no OneFeed (a usuária informou 1.980), MS 18,2.

## 14/12/2026 (rotina de 15/12)
- Container novo: foi preciso instalar playwright e matplotlib (pip). Ferramentas do scratchpad (leitura/edição de cargas do OneFeed) se perderam; sense_grupo.py recriado.
- Pesagens normais (mediana Leite ÷ Leite7 0,96 a 1,06).
- Lactação 1.626 (+4). 10 partos em 14/12 (6235, 6241, 6294, 6305, 6307, 4305, 4314, 4590, 5383, 6067); nenhum parto tardio até 13/12; 2 partos já em 15/12 (6278, 4593). 7 saídas de adultas (2988, 3526, 4302, 4768, 5240, 5246, 6132).
- Produção 43,7 kg (−1,7), ECM 45,1. Nas mesmas vacas, queda de 2,8 / 1,9 / 2,6 / 2,4 kg nos lotes 2, 3, 4, 5; lotes 1, 6 e 7 estáveis. Os lotes que caíram são os de ofegação alta desde 13/12 (lote 2 147, lote 3 151, lote 4 183, lote 5 149 min): queda por estresse térmico, não falha de pesagem.
- DairyPlan 68.267 × comercializado 72.279 kg (−5,6%): a coleta da tarde foi às 19:34 (em 13/12 às 17:03), então o tanque de 14/12 tem cerca de 2,5 h a mais de ordenha.
- Lote 10: 51 (10 entradas, 8 saídas, 3 delas saídas do rebanho). Vacas < 20 kg 66 (+4). DNB 57, vazias IA > 35 d 81, gestantes 56,1%.
- MS média 26,5 kg, sobra 12%; lotes 4 e 7 com 16% de sobra. Nenhum lote com MS muito baixo; não foram listadas cargas.
- SenseHub: grupo 10 falhou 2× (clique em "Consistência"); ruminação/ofegação do lote 10 em 14/12 ficou em branco. Saúde 96%.
- Somatotropina ciclo de 10/12, D4: Boostin −0,6 kg (média +3,1); Lactotropin −2,6 kg (média −0,5), provavelmente pelo calor.

## 15/12/2026 (rotina de 16/12)
- Pesagens normais (mediana Leite ÷ Leite7 1,01 a 1,07). SenseHub com os 10 grupos.
- Lactação 1.606 (−20): 20 vacas foram secas e passaram para o lote 15 (19 do lote 6, 1 do lote 2); grande reorganização de lotes (147 vacas em lactação trocaram de lote em 15/12). Secas 233 (+20).
- 2 partos em 15/12 (6278, 4593); 1 já em 16/12 (4941); nenhum tardio. Lote 10: 54 (3 entradas, 3784, 4298 e 5383, do lote 7; nenhuma saída).
- Produção 44,9 kg (+1,2), ECM 48,3: o ECM agora usa as análises do tanque de 11/12 (gordura 3,79%, ST 12,85%), a partir de 11/12.
- Comercializado de 15/12 pendente (dados/leite_vendido_pendente.json): a coleta da manhã não aconteceu porque o caminhão tombou; aguardando o volume que a indústria vai considerar.
- OneFeed 15/12: MS lote 2 18,6 e lote 4 17,4 por cargas sem baixa: ALTA PRODUÇÃO 07:42 (6.460 kg, sem descarga), PRIMIPARAS 08:23 lote 4 (descarga 60 de 8.090). Também sem baixa: NOVILHAS JOVEM 06:30 (4.598) e BOIS 16:51 (3.820). Sobras de 15/12 todas zeradas. Correção aguardando ok da usuária.
- Ferramentas do OneFeed recriadas no scratchpad (leitura de cargas pelo filtro "Ontem"/"Últimos 7 dias" do Histórico de Alimentação).
- Somatotropina ciclo de 10/12, D5: Boostin +0,3 kg (média +1,9); Lactotropin −1,2 kg (média −0,9).

## Perfil de ácidos graxos – aviso de mudança (pedido da usuária em 16/12/2026)
- Regra: "sempre que tiver mudança no perfil de ácidos graxos, avisar". Toda vez que chegar PDF de análise do tanque (salvar em dados/analise_tanque/), rodar /usr/bin/python3 scripts/acidos_graxos.py e avisar a usuária das datas novas marcadas como MUDANÇA.
- O script junta de novo, misto, pré-formado, saturados, insaturados, mono/poli, esteárico, oleico e palmítico de todos os PDFs em dados/acidos_graxos.json e compara cada data nova (média dos tanques) com os 30 dias anteriores: avisa variação ≥ 15% em de novo, misto, pré-formado, saturados ou insaturados, ou ≥ 3 p.p. na participação de de novo/misto/pré-formado. (Com 10% e 2 p.p. todas as datas davam aviso, só ruído entre tanques.)
- Histórico (out a 10/12): começo de novembro com queda de de novo (0,77 → 0,62–0,66) e alta de misto/pré-formado; em dezembro o pré-formado caiu (≈1,55 → 1,25–1,44) e o de novo voltou a subir (0,70–0,76 em 09–10/12), com mais participação de de novo + misto.
- 15/12 – correções no OneFeed com ok da usuária ("sim corrigir"): ALTA PRODUÇÃO 07:42 → descarga 6.460; PRIMIPARAS 08:23 (lote 4) → 8.090; NOVILHAS JOVEM 06:30 → 4.598; BOIS 16:51 → 3.820. Sem cargas abertas depois.
- Sobras lançadas pela usuária. Relatório refeito: MS lote 2 32,3, lote 4 27,3; média lotes 1–7 27,8 kg, sobra 7%. Sobra dos lotes 4 e 5 de novo igual (1.440 kg cada, como 3.835 em 13/12): pode ser pesada junto e dividida. Lote 6 com sobra zero.

## 16/12/2026 (rotina de 17/12) – quarta-feira
- Pesagens normais (0,98 a 1,06). Arquivo com 3.830 animais (−209): saíram 207 animais fora da lactação (192 machos, 13 estéreis, quase todos do lote 21) – provável venda; não afeta o relatório.
- Lactação 1.612 (+6). 4 partos em 16/12; os 3 partos tardios de 15/12 (3513, 4008, 5397) entraram (partos de 15/12 agora 5).
- Produção 44,3 kg (−0,6, quarta-feira), ECM 47,7. Comercializado 16/12: 65.476 L (67.571 kg); 15/12 segue pendente (caminhão tombou).
- Lote 10: 59 (7 entradas: 1075, 1202, 3223, 3666, 3803, 5536, 5569; 2 saídas). Leite descartado 1.277 kg (+595).
- Vazias IA > 35 d 83 → 67: 37 vacas vazias foram inseminadas (Vazia → Bred).
- MS lote 6 11,2 kg: FINAL DE LACTAÇÃO 14:35 sem descarga (3.378 kg) e com 1 ingrediente zerado (previsto 473). Outras cargas abertas: PREMIX ALTA 10:42 (ingrediente 0/1.373, sem descarga), PREMIX RECRIA 15:26 (7.385, sem descarga), PX BEZERRAS DESMAMA 15:52 (ingrediente 20/499, sem descarga), BOIS 16:50 (3.710, sem descarga). Sobras dos lotes 4, 5 e 6 zeradas. Correção aguardando ok da usuária.
- SenseHub: grupo 5 falhou 2×; ruminação/ofegação do lote 5 em branco. Saúde 96%.
- Somatotropina ciclo de 10/12, D6: Boostin −1,4 kg (média +2,6); Lactotropin −1,8 kg (média 0).
- 16/12 – correções no OneFeed com ok da usuária ("Corrigir as 5 cargas"): FINAL DE LACTAÇÃO 14:35 AGUA 473, descarga 3.851; PREMIX ALTA 10:42 núcleo 1.373, descarga 8.835; PREMIX RECRIA 15:26 → 7.385; PX BEZERRAS DESMAMA 15:52 mineral 499, descarga 5.584; BOIS 16:50 → 3.710. Sem cargas abertas depois. MS lote 6 11,2 → 20,2; média lotes 1–7 29,0 kg.
- SenseHub corrigido em scripts/baixa_alimentacao.py: o clique no grupo pegava o contador de alertas do topo ("5 ALERTS") quando o número de alertas era igual ao número do grupo (falhas dos grupos 5 e 10). Agora só clica no número da 1ª coluna da tabela de grupos. Grupos 5 e 10 recuperados (inclusive o lote 10 de 14/12).
- Sobras dos lotes 4, 5 e 6 de 16/12 ainda zeradas.
- 16/12 – sobras lançadas depois (17/12 à tarde): lotes 4 e 5 com 1.736 kg cada (de novo o mesmo valor nos dois), MS 27,0 e 31,5; lote 6 continua com sobra zero. Média lotes 1–7 27,8 kg, sobra 7%. Relatório refeito.

## 17/12/2026 (rotina de 18/12) – quinta-feira
- Pesagens normais (0,99 a 1,05). SenseHub com os 10 grupos (depois da correção do clique). Saúde 95%.
- Lactação 1.612 (=). Nenhum parto lançado em 17/12 nem 18/12 até agora (último DtÚltParto 16/12) – provável lançamento atrasado; conferir na rotina da tarde.
- Produção 44,6 kg (+0,3, quinta-feira), ECM 48,1. Comercializado de 17/12 ainda sem PDF; 15/12 segue pendente.
- Lote 10: 66 (+7: 2791, 3583, 3853, 4052, 4104, 4378, 5596; nenhuma saída). Vacas < 20 kg 72 (+8).
- Vazias IA > 35 d 67 → 47: 29 vacas vazias inseminadas.
- OneFeed 17/12: MS lote 5 42,3 kg porque MÉDIA PRODUÇÃO 14:51 tem descarga 12.905 para carga de 7.345 (digitação). Abertas: NOVILHAS JOVEM 06:11 (4.568), BEZERRAS DESMAMA 06:51 (ingrediente 0/1.134), NOVILHAS PRENHAS 09:32 (7.855), PREMIX ALTA 10:25 (ingrediente 0/3.433), NOVILHAS JOVEM 14:59 (206 de 685), BOIS 17:45 (ingrediente 0/351). Sobras dos lotes 4, 5 e 6 zeradas. Correção aguardando ok.
- Somatotropina ciclo de 10/12, D7: Boostin −1,2 kg (média +1,4); Lactotropin −1,1 kg (média −0,1).
- 17/12 – a pedido da usuária ("Levar os 7 partos"), levados para o Zootecnico oficial de 17/12 só DtÚltParto (texto AAAA-MM-DD) e LACT de 6090, 6322, 3594, 3952, 5285, 5433 (17/12) e 6299 (16/12). Partos 17/12: 6; 16/12: 5. Lote dessas vacas não foi mudado (seguem no 14 no arquivo oficial), então a lactação continua 1.612.
- Sobras de 17/12 lançadas: lotes 4 e 5 com 2.950 kg cada (de novo igual); MS lote 4 25,1, lote 5 38,0 (ainda alto por causa da descarga de 12.905 kg digitada na carga das 14:51 – correção das 6 cargas de 17/12 aguardando ok). Lote 6 sem sobra.
- Coletas (PDF de 18/12 16:07): 17/12 = 64.588 L (66.655 kg; DairyPlan +3,4%). 15/12 segue com só 31.553 L, pendente.
- Análise do tanque de 17/12 (tanques 1, 3, 4; PDF emitido 18/12): gordura 4,11/3,61/4,14; proteína 3,29/3,38/3,51; CCS 268/237/319; CPP 11/22/14; ureia 14,5/15,4/15,5. Média: CCS 275 (+47), CPP 16 (+8), ureia 15,1 (+2,2), gordura 3,95. ECM 49,0.
- Ácidos graxos 15–16/12: MUDANÇA em 16/12 (tanque 4): de novo 0,85 (+24% vs 0,69) e insaturados 1,37 (+19%). 15/12 sem mudança relevante na média (tanque 1 de novo 0,84, tanque 3 0,68). Misto alto (1,32–1,46).
- 17/12 – correções no OneFeed com ok da usuária ("Corrigir as 6 cargas"): MÉDIA PRODUÇÃO 14:51 descarga 12.905 → 7.345; NOVILHAS JOVEM 06:11 → 4.568; BEZERRAS DESMAMA 06:51 silagem de milho 1.134, descarga 4.000; NOVILHAS PRENHAS 09:32 → 7.855; PREMIX ALTA 10:25 caroço de algodão 3.433, descarga 9.225; BOIS 17:45 premix 351, descarga 4.016. NOVILHAS JOVEM 14:59 (206 de 685) sem baixa. MS lote 5 38,0 → 29,7; média lotes 1–7 27,3 kg, sobra 9%. Relatório refeito.

## 18/12/2026 (rotina de 19/12)
- Lactação 1.615 (+3); produção 43,8 kg (−0,9), ECM 48,1; DairyPlan +0,4%. Pesagens normais (Leite/Leite7 0,95–1,05).
- Sem partos de 18/12 no arquivo (conferir na checagem da tarde). Lote 10: 41 (−25; 13→6, 4→7, 4→1, 1→4, 3 saíram do arquivo). 64 novilhas 8→14 (pré-parto) e 9 do 8→15.
- Sobras de 18/12 ainda zeradas no OneFeed → MS média 30,8 kg inflada (lote 2 34,9; lote 5 33,9). Cargas abertas (só leitura): NOVILHAS JOVEM 06:04 (falta silagem 3.174), BEZERRAS DESMAMA 06:48 (falta 1.134), PRÉ PARTO 07:42, NOVILHAS PRENHAS 09:55, PREMIX BAIXA 10:49 (falta 198), PREMIX ALTA 10:54 (falta núcleo 1.373), BOIS 17:35. Aguardando ok.
- Ofegação alta nos lotes 4 (126 min) e 5 (111); < 20 kg 95 (+23); vazias IA > 35 d 59 (+12).
- Somatotropina ciclo 10/12, D8: Boostin −0,3 vs média (+1,2 vs base), Lactotropin −1,4 (−0,5). PDF do ciclo enviado. Próxima aplicação 20/12.

## 19/12/2026 (rotina de 20/12)
- Lactação 1.615 (=); produção 43,3 kg (−0,5), ECM 47,6; DairyPlan +0,7%. Pesagens normais (0,93–1,05).
- Arquivo quase parado: nenhum parto de 18 e 19/12, nenhuma entrada/saída, só 3 mudanças (13→11); lote 10, vazias e gestantes iguais a 18/12. Provável falta de lançamentos no BoviSync (sexta/sábado).
- MS lote 5 23,9 kg (−6,2 vs 7 d): carga MÉDIA PRODUÇÃO 14:59 (7.110) sem descarga (DROPPING). Outras abertas: NOVILHAS JOVEM 06:00 (falta silagem 3.174), NOVILHAS PRENHAS 06:51, SECAS 08:58, PRÉ PARTO 09:32. Sem correção (aguardando ok, junto com as 7 de 18/12).
- Sobras de 18/12 já lançadas (lotes 4 e 5 de novo iguais, 3.325). Média MS lotes 1–7 27,8 kg, sobra 3%; ofegação baixa (33 min), saúde 95%.
- Somatotropina ciclo 10/12, D9 (fim): Boostin −0,7 vs média do período, Lactotropin −1,5. Nova aplicação hoje, 20/12.
- 21/12 – correções no OneFeed com ok da usuária ("Corrigir as 12 cargas"; 11 salvas, conferidas sem carga aberta). 18/12: NOVILHAS JOVEM 06:04 silagem 3.174, desc. 4.542; BEZERRAS DESMAMA 06:48 1.134, desc. 4.000; PRÉ PARTO 07:42 → 4.240; NOVILHAS PRENHAS 09:55 → 7.755; PREMIX BAIXA 10:49 198, desc. 9.016; PREMIX ALTA 10:54 núcleo 1.373, desc. 8.980; BOIS 17:35 → 3.960. 19/12: NOVILHAS JOVEM 06:00 3.174, desc. 4.542; NOVILHAS PRENHAS 06:51 → 7.625; SECAS 08:58 → 6.750; PRÉ PARTO 09:32 → 5.465. MÉDIA PRODUÇÃO 14:59 já tinha sido descarregada (7.105) – sem mudança. Script de edição aceita FILTRO="Últimos 7 dias".
- 19/12 refeito com sobras lançadas: lote 4 MS 24,4 (sobra 3.200), lote 5 29,6 (3.200 – de novo iguais), lote 6 23,1. PDF de 19/12 refeito saiu com 3 páginas (quadro Atenção hoje com 6 itens e 2 quebrando linha) → mantido o PDF anterior; os números corrigidos entram no relatório de 20/12.
- Coletas emitidas 21/12 10:26: 18/12 63.010 L, 19/12 59.145 L (coleta das 16:18 só 24.854 L → DairyPlan +11,1%), 20/12 64.397 L. 15/12 continua pendente (manhã não aparece no PDF).

## 20/12/2026 (rotina de 21/12)
- Lactação 1.617 (+2); produção 43,8 kg (+0,5), ECM 48,2; DairyPlan +2,9%. Pesagens normais (0,97–1,05).
- Ainda nenhum parto de 18, 19 ou 20/12 no BoviSync, mas 8 animais saíram do pré-parto (14) para lotes 1 e 7: novilhas 5963 e 6315 (LACT 0, DDP 272–273) no lote 1 e vacas 3923, 4481, 5407, 5445 ainda "Dry" com leite no lote 7 → partos não lançados.
- Diagnósticos lançados: 28 Bred→Prenha, 45 Bred→Vazia → gestantes 56,9% (+1,4).
- Lote 10: 51 (+10; entradas 5 do 5, 2 do 6, 4 do 7; saída 1 para o 4).
- OneFeed 20/12 (domingo) com cargas divididas em duas partes: a 1ª (maior) sem descarga (NOT_STARTED) e a 2ª com os ingredientes restantes descarregada. MS do dia errada (lote 1 0, lote 4 3,9, lote 7 4,3, lotes 2/3/6 ~17). Sem cargas da manhã de lotes 3 e 5, pré-parto, secas e bois. Aguardando orientação/ok.
- Somatotropina: aplicação de 20/12 (D0) – 446 Boostin, 810 Lactotropin.
- 21/12 – correções de 20/12 no OneFeed com ok da usuária ("Corrigir cargas de 20/12"), 15 cargas salvas e conferidas (nenhuma aberta). Causa: no domingo a ÁGUA entrou numa 2ª carga separada; a 1ª parte (todo o resto) ficou sem descarga. 1ª parte descarregada 100%: lote 1 06:13 5.160; lote 2 07:21 5.620; lote 4 07:57 6.200, 14:10 4.040, 14:53 4.420; lote 6 08:49 4.485; lote 3 14:03 4.880. Divididas (proporcional ao programado, total = carregado): 06:50 hospital 931 / pós-parto 4.699; 13:33 primíparas 2.799 / hospital 525 / pós-parto 2.406. Lote 5 15:11 sem 2ª parte: ÁGUA 1.761 e descarga 6.516. Novilhas: BEZERRAS 05:58 silagem 1.219, desc. 4.299; NOVILHAS JOVEM 06:43 2.795/4.001 e 07:13 2.571/3.680; NOVILHAS PRENHAS 10:14 7.795. PREMIX ALTA 15:23 núcleo 1.373 + caroço 3.433, desc. 9.473.
- Depois: MS lotes 1–7 31,2 kg, sobra 9% (lote 1 25,4; 2 35,5; 3 33,5; 4 29,4; 5 33,3; 6 27,6; 7 33,2). Lotes 4 e 5 de novo com sobra igual (2.450). Ofegação lote 7 194 min e lote 1 99 min.
- 21/12 tarde – "Levar os 7 partos": no Zootecnico_2026-12-20 oficial só DtÚltParto (texto) e LACT: 4481 → 2026-12-18 LACT 2; 3923 → 2026-12-19 LACT 4; 5407 e 5445 → 2026-12-19 LACT 2; 5963 → 2026-12-19 LACT 1; 6315 e 6328 → 2026-12-20 LACT 1. Lote não alterado (6328 segue no 8). Lactação 1.617 → 1.619 (5963 e 6315 no lote 1; as 4 vacas do lote 7 continuam "Dry" no StatRepro e fora da lactação). Gestantes 57,0%. Partos de 21/12 já lançados: 3394, 4186, 4432, 5419.

## 21/12/2026 (rotina de 22/12)
- Lactação 1.622 (+3); produção 45,2 kg (+1,4), ECM 49,7; DairyPlan +2,9%. Pesagens normais (1,02–1,07).
- Partos no arquivo: 18/12 1, 19/12 4, 20/12 2, 21/12 5. 5 do pré-parto (14) para o 7. Vaca 4623 "Dry" com leite em lote de lactação.
- Lote 10: 34 (−17): saíram 14→6, 2→1, 1→7 e 5 do arquivo; entraram 3 do 6, 1 do 3, 1 do 7.
- Gestantes 56,4% (−0,6). Vacas < 20 kg 63 (−24).
- Ofegação alta: lote 4 189, lote 5 165, lote 7 141 min; rum. 511 min; saúde 95%.
- OneFeed 21/12 com sobras ainda não lançadas e cargas abertas (de novo água em carga separada): MÉDIA ALTA 08:19 (sem água 1.969, sem 2ª parte), PRIMIPARAS 08:32 (2ª parte 08:43), FINAL 09:07 (2ª parte 09:18), ALTA 13:18 (sem ingrediente 1.854, sem 2ª parte), NOVILHAS JOVEM 06:05 e 06:40 (sem silagem), BEZERRAS 07:30 (sem 1.219), PRÉ PARTO 10:02, NOVILHAS PRENHAS 10:23. Aguardando ok.
- Somatotropina ciclo 20/12, D1: Boostin +2,4, Lactotropin +1,1 vs base.
- 22/12 tarde – "Levar os 2 partos": Zootecnico_2026-12-21 oficial, 6298 e 6316 → 2026-12-21 LACT 1 (seguem no lote 8, lactação continua 1.622; gestantes 56,5%). Partos de 22/12 já lançados: 4523, 5426, 5674. 15 primíparas do lote 1 saíram do arquivo na baixa da tarde (provável venda) – entram no relatório de 22/12.
- 22/12 – "corrigir cargas" (21/12), 9 cargas salvas e conferidas (nenhuma aberta): MÉDIA ALTA 08:19 ÁGUA 1.969, desc. 7.574; ALTA 13:18 ÁGUA 1.854, desc. 7.254; PRIMIPARAS 08:32 → 6.175; FINAL 09:07 → 4.635; NOVILHAS JOVEM 06:05 silagem 2.786, desc. 3.988 e 06:40 3.004/4.300; BEZERRAS 07:30 1.219/4.299; PRÉ PARTO 10:02 → 5.730; NOVILHAS PRENHAS 10:23 → 7.520. Sobras de 21/12 ainda não lançadas (MS lotes 1–7 31,5 kg com sobra 0).
- Coletas emitidas 22/12 16:32: 21/12 só 1 coleta (15:52, 32.106 L, 7,9 °C); 22/12 07:58 36.660 L. 21/12 marcado como pendente em leite_vendido_pendente.json até confirmação.
- 23/12 – Coletas emitidas 23/12 10:20: apareceu a coleta da manhã de 21/12 (07:00, 30.963 L, recebida em 22/12). Usuária pediu "Usar 32.106 L em 21/12" (antes de ver o novo PDF); com a coleta da manhã, 21/12 = 63.069 L (30.963 + 32.106). 21/12 saiu da lista de pendentes. 22/12 = 69.670 L (36.660 + 33.010). 15/12 segue pendente.

## 22/12/2026 (rotina de 23/12)
- Lactação 1.585 (−37): 15 primíparas do lote 1 saíram do arquivo (provável venda), 25 secagens 6→15 (+2 do 4, 1 do 10) e reagrupamento grande dos lotes 2–7 (3→2 18, 7→3 18, 5→6 15, 4→6 11, 5→3 9...). 28 do 15→14 (pré-parto).
- Produção 45,0 kg (−0,2), ECM 49,4; DairyPlan +1,8% (comercializado 21/12 63.069 L com as 2 coletas, 22/12 69.670 L). Pesagens normais (0,98–1,08).
- Partos: 19/12 4, 20/12 2, 21/12 7, 22/12 3. Lote 10: 37 (+3). Gestantes 56,5%. < 20 kg 63.
- Ofegação alta: lote 4 176, lote 5 148, lote 6 92 min; saúde 95%.
- Sobras de 22/12 ainda zeradas no OneFeed (as de 21/12 entraram: lote 1 2.327, 2 1.345, 3 1.920, 4 e 5 2.300 iguais de novo, 6 1.195, 7 1.070) → MS de 22/12 média 30,0 kg sem sobra. Cargas abertas 22/12 (só leitura): PRÉ PARTO 09:36, NOVILHAS PRENHAS 09:57, PREMIX RECRIA 11:04 (falta 1.167), BOIS 17:09. Aguardando ok.
- Somatotropina ciclo 20/12, D2: Boostin +2,4, Lactotropin 0 vs base.
- 23/12 – "Corrigir cargas de 22/12": 4 cargas salvas e conferidas (nenhuma aberta): PREMIX RECRIA 11:04 mineral 1.167, desc. 6.907; PRÉ PARTO 09:36 → 5.230; NOVILHAS PRENHAS 09:57 → 7.440; BOIS 17:09 → 2.985. Não mexem no consumo dos lotes 1–7; sobras de 22/12 ainda zeradas.

## 23/12/2026 (rotina de 24/12)
- Lactação 1.585 (=); produção 42,5 kg (−2,5; quarta, −5,6%), ECM 46,6; DairyPlan +2,3%. Pesagens dentro da faixa (0,92–1,03; lote 4 0,92). Queda em todos os lotes (2 65,2→59,8; 3 54,6→51,2; 4 40,6→37,7) com ofegação alta (lote 4 191, lote 5 157, lote 2 106 min) e ruminação baixa (500 min) → provável calor + efeito quarta.
- Sem partos de 23/12 no arquivo (conferir à tarde). Lote 10: 42 (+5; entraram 5 do 5, 3 do 4, 2 do 2, 1 do 3, 1 do 14; saíram 5 p/ 6, 1 p/ 5). Leite descartado 252 kg. 17 novilhas 11→8.
- MS lote 2 14,5 kg: ALTA 13:12 (7.375) sem descarga (DROPPING). Sobras de 23/12 lançadas nos lotes 1, 2, 3, 6, 7 (4 e 5 zeradas); 22/12 continua sem sobras.
- Cargas abertas 23/12 (só leitura): ALTA 13:12, NOVILHAS JOVEM 05:54 (falta silagem 2.771) e 06:38, BEZERRAS 07:09 (falta 1.219), NOVILHAS PRENHAS 08:57, PRÉ PARTO 09:34, PX BEZERRAS 16:15 (faltam 491 e 921), PREMIX PRÉ PARTO 16:29 (faltam 1.398 e 3.994). Aguardando ok.
- Somatotropina ciclo 20/12, D3: Boostin +0,3, Lactotropin −3,3 vs base.

## 24/12/2026 (rotina de 25/12)
- Lactação 1.597 (+12; partos de 22–24/12 entraram sozinhos: 22/12 5, 23/12 6, 24/12 4); produção 43,0 kg (+0,5; quinta), ECM 47,2; DairyPlan +3,5%. Pesagens normais (0,92–1,05).
- Lote 10: 47 (+5). Vazias IA > 35 d 39 (−20, diagnósticos). Gestantes 55,9% (−0,6). < 20 kg 77.
- Estresse térmico: ofegação lote 4 209, lote 5 199, lote 7 149, lote 1 142 min; rum. 492; saúde 96%.
- MS lote 5 19,0: MÉDIA PRODUÇÃO 14:42 (4.020) sem ÁGUA (1.299) e sem descarga. Sobras de 24/12 não lançadas; 23/12 sem sobra nos lotes 4 e 5.
- Cargas abertas 24/12 (só leitura): MÉDIA PRODUÇÃO 14:42, NOVILHAS JOVEM 06:05 (falta 2.759) e 06:49 (falta 2.638), PRÉ PARTO 07:23, NOVILHAS PRENHAS 09:09, SECAS 09:51, PREMIX BAIXA 10:50 (falta 198), PREMIX ALTA 16:19, BOIS 16:57. Também seguem sem ok as 9 de 23/12.
- Somatotropina ciclo 20/12, D4: Boostin +0,5, Lactotropin −2,8 vs base.

## 25/12/2026 (rotina de 26/12) – Natal
- Lactação 1.597 (=); produção 41,8 kg (−1,2), ECM 45,9; DairyPlan +3,5% (comercializado só até 22/12). Pesagens normais (0,92–1,03). Arquivo quase sem lançamentos (Natal): sem partos de 25/12, sem entradas/saídas, 1 mudança.
- < 20 kg 94 (+17); vazias IA > 35 d 54 (+15, só passagem de dias). Ofegação ainda alta (lote 5 169, 4 157, 7 114, 3 111, 2 110), rum. 529, saúde 96%.
- Trato de 25/12 todo de madrugada/manhã (03:21–10:38). MS baixa lotes 4 18,3, 5 20,1, 6 13,2 por cargas sem descarga: MÉDIA PRODUÇÃO 08:31 (3.990, sem ÁGUA 970), PRIMIPARAS 09:04 (3.745, sem ÁGUA? 959), FINAL 06:54 (4.565; água na 2ª parte 07:08). Outras abertas: NOVILHAS JOVEM 03:21 (3.924) e 04:32 (1.001, pequena – sem baixa pela regra), BEZERRAS 03:54 (3.700), SECAS 09:42 (6.840). Sobras 24 e 25/12 não lançadas.
- Pendentes de ok: cargas de 23/12 (9), 24/12 (9) e 25/12.
- Somatotropina ciclo 20/12, D5: Boostin −0,9, Lactotropin −3,7 vs base.

## 26/12/2026 (rotina de 27/12)
- Lactação 1.602 (+5; partos atrasados de 24–25/12 entraram sozinhos); produção 42,1 kg (+0,3), ECM 46,2; DairyPlan +4,0% (comercializado até 22/12). Pesagens normais (0,94–1,03).
- Lote 10: 42 (−5): 7 entradas (lotes 4,5,6,7), 12 altas para o lote 6. Descarte 239 kg. < 20 kg 108 (+14). Vazias IA > 35 d 54 (=). Gestantes 55,6%.
- SenseHub: rum. 507 (lote 3 499), ofegação menor (média 119; lote 4 167, 5 137, 2 118); saúde 95%.
- MS lote 6 17,9: FINAL DE LACTAÇÃO 14:20 carregou 5.700 e só 3.270 descarregados (programa 3.255). Cargas abertas (só leitura): PREMIX ALTA 10:49 (7.692, parece duplicata da 10:52), PREMIX ALTA 10:52 e PREMIX BAIXA 11:30 descarregadas mas sem o ingrediente de 1.373/1.286, BOIS 17:11 (3.095, ingrediente 1 −50/295). Sobras 24–26/12 não lançadas.
- Pendentes de ok: cargas de 23, 24, 25 e 26/12.
- Somatotropina ciclo 20/12, D6: Boostin −1,6, Lactotropin −2,9 vs base.

## 27/12/2026 (rotina de 28/12)
- Lactação 1.605 (+3); produção 41,8 kg (−0,2), ECM 46,0; DairyPlan +4,1% (comercializado até 22/12). Pesagens normais (0,91–1,03). Sem partos de 27/12 no arquivo (domingo).
- Gestantes 57,0% (+1,5; diagnósticos), DNB 68 (+6), vazias IA > 35 d 63 (+9). Lote 10: 37 (−5; 5 altas para 5/6/7). < 20 kg 113. 1 animal do lote 15 foi para o lote 2.
- Sobras de 27/12 lançadas (lotes 4 e 5 de novo iguais: 2.050). MS lote 7 24,2 (sobra 19%) e lote 2 28,2 (sobra 16%). Ofegação bem menor (média 78), rum. 544, saúde 95%.
- Cargas abertas 27/12 (fora da lactação): BEZERRAS DESMAMA 07:20 (2.651, falta 1.049), SECAS 09:32 (1.370 carregado, falta 5.362; desc 1.670), PX BEZERRAS 15:24 (5.030), BOIS 15:56 (3.285).
- Pendentes de ok: cargas de 23 a 27/12.
- Somatotropina ciclo 20/12, D7: Boostin −1,3, Lactotropin −3,1 vs base. D9 = 29/12 → enviar PDF na rotina de 30/12.

### Correções de 28/12 (pedido da usuária: "corrigir todas as cargas" + "atualizar as sobras")
- Coletas_2026-12-28_1103: comercializado 23/12 60.164, 24/12 63.321, 25/12 61.755, 26/12 57.961, 27/12 63.807 L (todas com 2 coletas). DairyPlan × comercializado 10 dias: +1,5%.
- OneFeed, 31 cargas salvas e conferidas:
  - 23/12: NJ 05:54 silagem 2.771/desc 3.967; NJ 06:38 3.800; BEZ 07:09 1.219/4.299; NP 08:57 7.485; PRÉ 09:34 5.940; ALTA 13:12 7.375; PX BEZ 16:15 491+921/6.022; PREMIX PRÉ 16:29 3.994+1.398/6.947.
  - 24/12: NJ 06:05 2.759/3.949; NJ 06:49 2.638/3.776; PRÉ 07:23 5.610; NP 09:09 7.690; SECAS 09:51 6.605; PREMIX BAIXA 10:50 198/9.326; MÉDIA PROD 14:42 ÁGUA 1.299/5.319; PREMIX ALTA 16:19 9.132; BOIS 16:57 3.335.
  - 25/12: NJ 03:21 3.924; BEZ 03:54 3.700; FINAL 06:54 4.565 (água na 2ª parte 07:08); MÉDIA PROD 08:31 970/4.960; PRIM 09:04 959/4.704; SECAS 09:42 6.840.
  - 26/12: PREMIX ALTA 10:52 1.373/9.000; PREMIX BAIXA 11:30 1.286/9.079; FINAL 14:20 5.700; BOIS 17:11 3.095.
  - 27/12: BEZ 07:20 1.049/3.700; SECAS 09:32 silagem 5.362/6.732; PX BEZ 15:24 486/5.516; BOIS 15:56 3.285.
  - Sem baixa de propósito: PREMIX ALTA 26/12 10:49 (duplicata), NJ 25/12 04:32 (pequena), MÉDIA PROD 23/12 14:48 (já descarregada).
- MS depois: 23/12 lote 2 14,5→32,0; 24/12 lote 5 19,0→27,4; 25/12 lote 4 18,3→26,3, lote 5 20,1→28,5, lote 6 13,2→24,1; 26/12 lote 6 17,9→23,0.
- Sobras baixadas de novo: 22, 24, 25 e 26/12 seguem zeradas no OneFeed; 23 e 27/12 sem mudança.
- Usuária (28/12): vai lançar as sobras de 22, 24, 25 e 26/12 no OneFeed; depois baixar de novo e refazer o relatório.
- 28/12 (depois de conferir as datas): sobras de 21 a 27/12 todas lançadas. Valores novos em 21/12 (L1 1.300, L3 800, L4/L5 1.500, L6 300, L7 1.000) e 23/12 (L4 2.300, L5 2.500); 22/12 e 26/12 entraram; 24 e 25/12 mantidos. Relatório de 27/12 refeito (MS média 7 d ficou menor com as sobras).

## 28/12/2026 (rotina de 29/12)
- Lactação 1.570 (−35): 32 secagens 6→15 + 1 de 5 e 1 de 7; entraram partos de 27–28/12 e a 5978 (nova no cadastro, parto 16/12). Produção 43,1 kg (+1,2), ECM 47,3. Pesagens normais (0,97–1,04).
- Coletas_2026-12-29_1051: 28/12 61.670 L. DairyPlan × comercializado 10 dias +1,2%.
- Lote 10: 44 (+7; 11 entradas de 3/4/5/6/7, 3 secaram 10→15); descarte 237 kg. Gestantes 56,6% (−0,4). Vazias IA > 35 d 64. < 20 kg 87 (−26, saída das vacas secas do lote 6).
- MS lotes 1–7 29,8 (sobras de 28/12 ainda não lançadas); lote 10 43,1 (conta junto com o lote 7). Ofegação baixa (média 47), rum. 543, saúde 96%.
- Cargas abertas 28/12 (só leitura, fora da lactação): NP 07:13 7.760, SECAS 09:11 6.910, PRÉ 09:33 4.795, BEZ 11:45 2.651 (falta 1.049), PREMIX ALTA 15:35 9.112 e 16:42 9.307, PREMIX BAIXA 16:09 8.953 (falta 198), BOIS 17:13 3.285.
- Somatotropina ciclo 20/12, D8: Boostin −0,8, Lactotropin −2,4 vs base. D9 amanhã → enviar PDF na rotina de 30/12.
- 29/12, com ok da usuária: 8 cargas de 28/12 corrigidas e conferidas (NP 07:13 7.760; SECAS 09:11 6.910; PRÉ 09:33 4.795; BEZ 11:45 1.049/3.700; PREMIX ALTA 15:35 9.112 e 16:42 9.307; PREMIX BAIXA 16:09 198/9.151; BOIS 17:13 3.285). Nenhuma carga aberta em 28/12.
- 29/12: aplicação de somatotropina ANTECIPADA para 29/12 à tarde (em vez de 30/12). Lista gerada com BoviSync baixado de novo às ~12h (lotes alterados pela usuária pela manhã), DEL/prenhez +1 d: Lactotropin 800 (L1 86, L2 179, L3 179, L4 306, L7 50), Boostin 454 (L5 289, L6 165); fora por prenhez > 210 d: 23. Novo script: scripts/lista_somatotropina.py. somatotropina.py ainda considera os dias 10/20/30 (ciclo de 29/12 não entra sozinho).
- 29/12, "ciclo a partir de 29": somatotropina.py com APLIC_EXTRA = 29/12 e APLIC_PULADA = 30/12; cada ciclo vai até 10 dias sem passar da aplicação seguinte (ciclo de 20/12 termina no D9 = 29/12; ciclos antigos iguais). Próxima aplicação 29/12; a seguinte 10/01. PDF do ciclo de 20/12 sai na rotina de 30/12 (D9); do ciclo de 29/12, no D9 = 07/01 (rotina de 08/01).
- 29/12, pedido da usuária: consumo de ingredientes com variação diária (30 d), correlação com produção e vacas em lactação, índice de eficiência. Scripts novos: scripts/baixa_uso_ingredientes.py (OneFeed "Uso de Ingredientes" + painel de relatórios, só leitura, 1 dia por vez pelo calendário Personalizado) e scripts/ingredientes_eficiencia.py → monitoramento/analises/Ingredientes_Eficiencia_ARCAFLA.xlsx/.pdf; dados em dados/uso_ingredientes.json e dados/painel_onefeed.json.
  - Índice de eficiência = ECM ÷ MS (lotes 1–7, com sobras) em % da média; média 29/11–28/12: 1,74 kg ECM/kg MS; custo alimentar 0,96 por kg de leite (custo do cadastro OneFeed). 02/12 fora (consumo suspeito). Pior dia 20/12 (89; MS 31,2 após correções), melhores 01/12 (112), 13/12 (111).
  - Correlações (p < 0,05): leite total × vacas em lactação r 0,53; PREMIX-BAIXA 0,50 e silagem nova 0,56 com leite total (provável efeito de tendência – produção caiu no fim de dez.). MS/vaca sem relação com produção no período.
  - Variação: silagem de milho, fubá, premix-alta e premix alta estáveis (CV 5–6 %); farelo de soja, caroço, DDGS, canola, núcleos variam pelos dias de batida dos premixes.
- 29/12: índice de eficiência fica só como análise separada (não entra no relatório diário), a pedido da usuária.
- 29/12 à tarde: sobras de 28/12 lançadas (L1 1.475, L2 925, L3 530, L4/L5 1.550 iguais de novo, L6 750, L7 2.050); 28/12 refeito: MS lotes 1–7 27,2 kg, lote 7 24,3 kg (sobra 18 %). Análise de eficiência atualizada (média 1,75 kg ECM/kg MS).
- 29/12 à tarde: PDF Castrolanda emitido 29/12 (análise do tanque, não coletas – cópia errada em leite_vendido/ apagada). Novo grupo 23/12, tanques 1–4: gordura 4,41/3,47/3,34/3,89; proteína 3,28/3,38/3,33/3,36; CCS 259/206/187/301; CPP 11/16/8/10; ureia 13,5/12,3/11,6/13,4. Ácidos graxos novos (21/12 tq 1 e 3; 22/12 tq 4): sem mudança relevante. ECM 23–28/12 recalculado com o novo grupo (28/12: 47,3 → 46,2 kg).
- 30/12 (dados de 29/12): lactação 1.575 (+5), produção 43,3 kg, ECM 46,4; 6 partos (4 de 28/12 atrasados + 2 de 29/12); 172 mudanças de lote (reorganização de 29/12). Pesagens normais (Leite/Leite7 0,96–1,06). Lote 10: 37 (3 entradas, 10 saídas). Vacas < 20 kg 102 (+15). Calor: ofegação 141–183 min nos lotes 2, 3, 5; ruminação 473–488.
  - MS baixa: lote 1 9,3; lote 7 5,9; lote 6 18,1; lote 5 22,0; lote 4 23,6 – cargas abertas no OneFeed de 29/12 (só leitura): PRIMÍPARAS 07:12 (L1, 5 ingredientes faltando), PRIMÍPARAS 07:37 (L10/L7, sem descarga, 1 ingrediente), PRIMÍPARAS 07:58 (L10/L7, 5 ingredientes), NOVILHAS PRENHAS 07:58 sem descarga, PRÉ-PARTO 10:08 sem descarga, SECAS 09:34 falta 246, PREMIX ALTA 10:18 falta 1.373, PREMIX PRÉ-PARTO 11:04 (falta 1.797, sem descarga), BOIS 17:32 sem descarga. Aguardando ok para corrigir. Lotes 4/5/6 com cargas completas: sobras altas (20–23 %) e reorganização dos lotes.
  - bST ciclo 20/12 fechado (D9): Boostin −0,04 kg vs véspera (período +1,64), Lactotropin −2,13 (período −0,33). PDF da somatotropina enviado. Ciclo de 29/12 iniciado (D0), próxima 10/01.
  - Correção 29/12 (usuária: "Corrigir cargas de 29"): ao reler, as outras cargas já estavam fechadas no OneFeed; 07:37 PRIMÍPARAS (L10/L7) descarregada 100 % sem AGUA, porque a AGUA foi na carga das 07:58 (regra da AGUA separada). Corrigida só PRIMÍPARAS 07:12 (L1): PREMIX-ALTA 985, AZEVEM 518, FARELO 607, FUBÁ 1.141, SILAGEM DE MILHO 2.769 (valor previsto), descarga 8.115. Lote 1 9,3 → 29,5 kg MS; lote 7 5,9 → 24,5 (com o 10). Média 1–7 25,1 kg, sobra 17 %; L4 e L5 com sobra igual (4.200 kg cada).
  - Coletas emitidas 30/12: 29/12 = 62.108 L. DairyPlan × comercializado +1,5 %.
- 31/12 (dados de 30/12, quarta): lactação 1.584 (+9), produção 42,0 kg (−1,3 vs 29/12; quartas média −1,16), ECM 45,1. Pesagens normais (0,98–1,05). Partos: 2 de 29/12 atrasados + 6 de 30/12 (+4 de 31/12 já no arquivo). 29 secagens (Prenha→Dry); 45 inseminações (Vazia→Bred) → vazias IA > 35 d 66 → 54; gestantes 55,7 % (−0,7). Lote 10: 41 (9 entradas, 5 saídas). Vacas < 20 kg 86. Saúde 95 %; ofegação lote 2 136, lote 3 146 min.
  - MS: lote 4 16,0 kg – carga PRIMÍPARAS 13:43 (5.410 kg) sem descarga; lote 6 16,2 kg com cargas completas e sobra 27 %. Outras abertas (só leitura): PREMIX ALTA 15:08 sem descarga, PREMIX RECRIA 15:15 (falta 833, sem descarga), BOIS 17:35 sem descarga. Aguardando ok.
  - bST ciclo 29/12 D1: Boostin −0,7 (período +2,0), Lactotropin −1,8 (período +0,2).
- 01/01 (dados de 31/12, quinta): lactação 1.587 (+3), produção 41,6 kg (−0,4 vs 30/12), ECM 44,6. Pesagens normais (0,97–1,03). Arquivo do BoviSync quase sem lançamentos (véspera de ano-novo): 0 partos novos, 15 mudanças de lote, lote 10 41 sem entradas/saídas, gestantes 55,7 % e vazias IA > 35 d 54 iguais. Vacas < 20 kg 106 (+20). Saúde 95 %; ofegação caiu (80 min média; lote 4 119). DairyPlan × comercializado +0,4 %.
  - Sobras de 31/12 ainda não lançadas (0). MS baixa: lote 2 15,3 kg – ALTA PRODUÇÃO 13:03 (13.135 kg) sem descarga (status DROPPING); lote 5 19,8 – MÉDIA PRODUÇÃO 14:38 (4.090 kg, falta 1.284 de um ingrediente) sem descarga. Outras sem descarga: NOVILHAS JOVEM 05:59, BEZERRAS DESMAMA 06:45, SECAS 08:56, PRÉ-PARTO 09:46, NOVILHAS PRENHAS 10:33, BOIS 16:38. Cargas de 30/12 (4) também seguem sem ok. Nada corrigido.
  - bST ciclo 29/12 D2: Boostin −0,1 (período +3,5), Lactotropin −2,6 (período +0,1).
- 02/01 (dados de 01/01): lactação 1.586 (−1), produção 41,8 kg (+0,2), ECM 44,7. Pesagens normais (0,99–1,03). Partos: 5 de 01/01 (+3 de 02/01 no arquivo). 14 animais saíram, 6 novos. Lote 10: 50 (12 entradas, 2 saídas), leite descartado 280 kg. Vazias IA > 35 d 54 → 82 (+28) sem mudança de StatRepro – animais que passaram dos 35 dias da IA sem diagnóstico lançado (feriado). Gestantes 55,4 %. Vacas < 20 kg 104. Ofegação baixa (48 min média); ruminação lote 7 511 (−39), lote 3 507. Saúde 95 %.
  - MS 29,2 kg média 1–7 sem sobras (01/01 ainda sem sobra lançada; 31/12 também). Nenhum lote com MS baixa. Cargas abertas de 30 e 31/12 seguem sem ok.
  - bST ciclo 29/12 D3: Boostin −0,3 (período +3,5), Lactotropin −1,8 (período −0,6).
