# Notas de análise – Qualidade do Leite ARKAFLA (2026)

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
- Cópia local do painel em `painel/painel_qualidade_ARCAFLA.html`. O script de alteração é `scripts/patch_painel_mes.py`.

## Culturas microbiológicas 2026 (30/09/2026, painel versão 7)
**OnFarm** (`dados/cultura_onfarm/OnFarm_grafico_2026-09-11.pdf` → `dados/cultura_onfarm_2026.json`; arquivo movido em 26/10)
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
3. Publicar `painel/painel_qualidade_ARCAFLA.html` no mesmo link.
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

## Análises de tanque avulsas – out/2026 (16/10/2026, painel versão 11)
- Fonte: mensagens do Pool Leite (PC 484), registradas em `dados/tanque_avulsas.json`. Para incluir uma nova análise, basta acrescentar uma linha nesse arquivo.
- 12/10: tanque 2 com CCS 158 e CBT 15; tanque 3 com CCS 363 e CBT 16. 13/10: tanque 1 com CCS 220 e CBT 11; tanque 4 com CCS 283 e CBT 18.
- Média simples da CCS: 256 (sem volume, não ponderada). É uma prévia: o mapa de out/26 vai substituir esses valores.
- CCS ponderada de set/26 por tanque, para comparar: tanque 1 316, tanque 2 300, tanque 3 347, tanque 4 383.
- Painel: bloco "Análises avulsas recebidas" na aba Tanque. Traz CCS, CBT, gordura, proteína, lactose, sólidos e ureia, e compara com a CCS real do último mapa.

## Controle de 16/10/2026 (26/10/2026, painel versão 12)
- Arquivo: `dados/apcbrh/R22_2026-10-16.xlsx` (REB 70105, emitido em 26/10/2026). São 1.591 vacas; o nº de linhas bate com o "No ANIMAIS".
  - Σ(prod × CCS) ÷ Σ prod = 305,02, igual à "MÉDIA CCS TANQUE" da APCBRH (305,02).
  - Lotes 1–6 e 10. Nenhuma CCS 9.998. 26 partos em branco. Nenhum parto alterado.
  - 139 vacas entraram e 176 saíram em relação a 18/09.
- Resultados de 16/10 (comparados com 18/09, intervalo de 28 dias):
  - CCS estimada do tanque sem o lote 10: 290 (309). APCBRH com o lote 10: 305 (325).
  - Vacas com CCS ≥ 200: 26,0%, 414 vacas (29,5%, 481).
  - Faixas: 1.177 < 200 | 181 200–499 | 89 500–999 | 144 ≥ 1.000.
  - Base da classificação: 1.452 vacas.
    - Sadias: 63,5% (922).
    - Novas infecções: 9,0% (131). Taxa de NI: 12,4% (15,9%), ou 13,3% por 30 dias.
    - Crônicas: 17,2% (250). Permanência: 62,7% (68,8%).
    - Recuperadas: 10,3% (149).
  - Recorrência: 50,4% (66 das 131 NI), ainda alta.
  - CCS elevada em ≥ 3 controles seguidos: 172 vacas (190).
  - Período seco: cura de 67,7% e NI de 13,6%. Pós-parto elevada: 16 vacas.
  - Lote 5: 35% da CCS estimada do tanque, 48 NI e 84 crônicas. Lote 6: 48% das vacas elevadas.
  - As 20 maiores contribuições (1,3% do leite) respondem por 22% da CCS estimada. Sem elas, a estimativa iria de 290 para 229.
  - Hiperqueratose escore 4: 39% com CCS ≥ 200 (rebanho 26%) e NI de 17% (rebanho 12,4%). A diferença diminuiu; o escore é de 01/05.
- Registro de mastite só até 28/09: os 37 tratamentos do intervalo de 18/09 a 16/10 estão incompletos. O painel marca isso com "*" e um aviso no relatório do mês.
- A regra de "queda de produção" agora aceita falta no controle, na mesma lactação, como no painel. Os números de queda de 14/08 e 18/09 nas notas antigas (61 e 79) passaram a 63 e 82.

## Registro de mastite atualizado até 24/10/2026 (26/10/2026, painel versão 13)
- Arquivo: `dados/mastite_tratamentos_2026.xlsx` (aba "Planilha1", mesmo layout da aba 2026).
  - `scripts/le_registro_mastite.py` lê os tratamentos desse arquivo, se ele existir. Hiperqueratose, secagem e doenças continuam vindo do `dados/MASTITE_2026.xlsx`.
- Total: 844 tratamentos. Os 773 anteriores não mudaram em nenhum campo; há 71 novos, de 29/09 a 24/10.
  - Produtos dos novos: 33 sem produto ("Mastite clinica"), 13 Ubrolexin, 13 Mastjet e 12 Mastgen.
  - 2 tratamentos novos estão sem quarto.
  - A coluna O agora só tem "MORTA" (vaca 6000, 13/07); o grau de hiperqueratose saiu desta planilha.
- Intervalo de 18/09 a 16/10: 86 tratamentos (antes eram 37, com o registro incompleto); 5,8 por 100 vacas a cada 30 dias.
  - 16 retratamentos.
  - 80% (67 de 84) em vacas que já estavam com CCS ≥ 200.
  - Mais casos nos lotes 5 (23), 2 (20), 3 (16) e 6 (11).
- Depois de 16/10 já há 22 tratamentos, que vão contar no próximo controle.
- Vacas com 3 ou mais tratamentos em 2026: 83.
- O aviso de "registro incompleto" saiu do painel, porque o registro agora cobre o controle de 16/10.

## Análise oficial do tanque – out/2026 (26/10/2026, painel versão 14)
- Arquivo: `dados/analise_oficial/analise_2026-10_emitido-2026-10-26.pdf`, o relatório "Resultado Análise Leite" do Sistema Controle de Leite, emitido em 26/10/2026.
  - Lido por `scripts/le_analise_oficial.py` → `dados/analise_oficial.json`. Cada linha é lida pela posição de suas colunas (tipo, data, tanque, resultado).
- Conteúdo: 204 linhas, ou seja, 17 análises × 4 tanques × 3 coletas.
  - Coletas: 04–05/10, 12–13/10 e 17–18/10. As análises de CCS, CPP etc. trazem a data da análise; os ácidos graxos trazem a data da coleta.
  - Pareamento: a k-ésima análise de cada tanque corresponde à k-ésima coleta. A 2ª coleta bate exatamente com as 4 mensagens de 12–13/10 (7 campos cada).
- CCS por tanque nas coletas 1 / 2 / 3: T1 253/220/268; T2 266/158/203; T3 224/363/219; T4 309/283/290.
  - Média simples de out/26: 255, contra 332 de set/26 (ponderada). Sem volume: é prévia até chegar o mapa de outubro.
- CPP entre 7 e 22.
- Controle de 16/10: estimativa sem lote 10 de 290 e APCBRH de 305. A CCS real ficou 35 abaixo da estimativa.
- Painel, aba Tanque:
  - outubro entra como coletas 1–3 (sem volume, marcado com "*");
  - as mensagens avulsas ficaram como "confirmadas";
  - nova tabela de ácidos graxos por tanque e coleta (o relatório não traz as unidades).
- Quando chegar o mapa de pagamento de outubro, ele passa a valer para o mês, com volume. As análises oficiais continuam na tabela de ácidos graxos.

## OnFarm por vaca (26/10/2026, painel versão 15)
- Arquivo: `dados/cultura_onfarm/onfarm_2026-10-19.xlsx` (exportação por vaca), lido por `scripts/le_onfarm_vacas.py`. Gera dois arquivos:
  - `dados/cultura_onfarm_vacas.json`: as 839 culturas;
  - `dados/cultura_onfarm_mensal.json`: o resumo mensal, que usa o gráfico até jan/26 e a planilha de fev/26 em diante.
- Período: 26/01 a 19/10/2026. São 752 culturas de mastite clínica e 87 de secagem.
  - Resultados: 419 positivos, 341 negativos, 70 contaminados (todos com 3 ou mais agentes) e 9 "fazer leitura".
  - Grau nos casos clínicos: 474 leves, 71 moderados e 229 graves.
  - A planilha não traz antibiograma nem tratamento (colunas vazias). Status "Em aberto" em todas as linhas.
- Validação: em resultados "Positivo", o nº de agentes por mês bate exatamente com o gráfico em PDF de fev a ago/26. Em ago/26 bate agente por agente, o que confirma a transcrição do PDF, inclusive a separação dos cinzas.
  - Jan/26: a planilha começa em 26/01 (19 contra 69 no gráfico). Set/26: o gráfico estava parcial (30 contra 55).
- Casos clínicos:
  - 40% negativos (300) e 9% contaminados (68).
  - Entre os positivos (378): Strep. agalactiae/dysgalactiae 42% (157; 43% graves), Staph não aureus 36%, Outros Gram-pos 21%, Prototheca/Levedura 9%, Gram-negativos 9%, Strep. uberis 7% (42% graves) e Staph. aureus 6%.
  - CCS ≥ 200 no controle anterior à cultura: Strep. ag/dysg 69%, Prototheca 84%, Staph. aureus 76% e negativas 66%.
- Cultura × registro de mastite: 220 de 844 tratamentos (26%) têm cultura OnFarm da mesma vaca até 3 dias do início. Em 73 deles (33%) a cultura foi negativa.
  - A cobertura de cultura caiu de 44–64% (fev–abr) para 8–22% (jun–out).
- Painel:
  - aba Cultura com a nova seção "OnFarm – por vaca": cartões, agentes por grau, CCS antes, cultura × tratamento e lista filtrável;
  - resumo mensal atualizado até out/26 (parcial);
  - Histórico da vaca com a lista de culturas OnFarm.

## PDF "Dinâmica da CCS no rebanho" (26/10/2026)
- Pedido explícito do usuário. Gerado por `scripts/gera_pdf_dinamica.js` a partir do painel montado, com as abas "Painel do mês" e "Evolução", controle de 16/10/2026.
- Saída: `relatorios/ARKAFLA_Dinamica_CCS_16-10-2026.pdf`, A4 retrato, 3 páginas.
- Para outro controle: `PW=$(npm root -g)/playwright node scripts/gera_pdf_dinamica.js painel/painel_qualidade_ARCAFLA.html relatorios/ARKAFLA_Dinamica_CCS_dd-mm-aaaa.pdf <nº do controle>`.

## Folha "Dinâmica da CCS no rebanho" no layout do modelo da fazenda (26/10/2026)
- O usuário trouxe o modelo impresso (APCBRH Relatório 2, controles de nov/25 a set/26, emitido em 24/09/2026) e pediu o mesmo layout com os dados atualizados.
- Gerada por `scripts/gera_pdf_dinamica_modelo.py` (HTML) e `scripts/html_para_pdf.js` (PDF). Saída: `relatorios/ARKAFLA_Dinamica_CCS_modelo_16-10-2026.pdf`, 1 página A4 paisagem.
- Layout do modelo: 4 cartões com o 1º controle para comparar, colunas 100% empilhadas por controle com n, tabela por controle e quadro de critérios.
- Cores e critérios do projeto, não do modelo:
  - cores: Sadia verde, Recuperada cinza, Nova infecção azul escuro, Crônica vermelho;
  - limite: < 200 = baixa, ≥ 200 = elevada;
  - comparação com o controle seguinte da mesma lactação; pós-parto e sem histórico ficam fora da base.
- Diferenças em relação ao modelo:
  - o modelo começa em nov/25; os nossos dados começam no controle de 02/02/26 (a 1ª classificação é 17/02);
  - em set/26, o modelo tem base de 1.456 vacas (S 61,6 / N 11,7 / C 18,1 / R 8,5); o nosso tem 1.438 (61,8 / 11,7 / 18,2 / 8,3). Diferença provável: o tratamento das recém-paridas e das faltas ao controle.

## Folha "Eficiência de secagem" no layout do modelo (26/10/2026)
- Modelo trazido pelo usuário: "Eficiência de secagem", com dados de nov/25 a jul/26 (secagem_2026 + APCBRH Relatório 2, emitido em 24/09).
- Gerada por `scripts/eficiencia_secagem.py` (cálculo → `saida/eficiencia_secagem.json`) e `scripts/gera_pdf_secagem_modelo.py` (folha). Saída: `relatorios/ARKAFLA_Eficiencia_Secagem_16-10-2026.pdf`, A4 paisagem.
- Regras, como no modelo:
  - CCS à secagem = média dos controles nos 60 dias antes da secagem;
  - pós-parto = 1º controle após o parto;
  - período seco de 20 a 120 dias;
  - limite do projeto: ≥ 200 = elevada.
- Novilhas = idade ao parto ≤ 30 meses. O campo IDADE do R22 é a idade ao parto em anos/meses e fica fixo dentro da lactação.
- Resultado: 423 secagens de fev a jul/26.

| Secagem | Vacas | Infectadas à secagem | Cura | Infectadas pós-parto | Novilhas |
|---|---|---|---|---|---|
| fev/26 | 79 | 41% | 75% | 23% | 17% |
| mar/26 | 99 | 39% | 64% | 10% | 20% |
| abr/26 | 95 | 27% | 73% | 20% | 23% |
| mai/26 | 76 | 36% | 81% | 24% | 17% |
| jun/26 | 58 | 38% | 68% | 31% | 21% |
| jul/26 (parcial) | 16 | 6% | 100% | 33% | 29% |

  - Médias, sem julho: infectadas à secagem 36% (146), cura 72% (105), infectadas pós-parto 22% (54), novilhas 20% (48 de 244).
  - Novilhas que pariram depois: ago 25%, set 23%, out 41% (n = 17).
- Limitações:
  - sem nov/25–jan/26, porque não há controle nos 60 dias antes dessas secagens;
  - a aba SECAGEM vai só até 15/07/26, então julho tem 16 vacas.
- Ficaram de fora 745 secagens antes de fev/26.

## Secagens atualizadas – exportação do rebanho (27/10/2026)
- Arquivo: `dados/secagem/secagens_2026-10-27.xlsx` (aba "secagens"). São 5.698 animais, um por linha, com Lote, Brinco, DEL, LACT, último tratamento de secagem, data da última secagem, status reprodutivo e data do último parto.
  - 1.724 animais têm data de secagem (de 09/06/2023 a 21/10/2026). Em 1.442 deles o parto é posterior à secagem; 282 ainda estão secos.
- `scripts/le_registro_mastite.py` junta a aba SECAGEM (histórico até 15/07) com a exportação, usando a chave (vaca, data da secagem). Total: 1.836 secagens.
  - Das 589 secagens de 2026 da aba antiga, 582 estão na exportação, todas com a mesma data de parto. As 7 que faltam são de vacas que tiveram outra secagem depois.
  - A exportação traz 506 secagens novas, a maioria de jul a out/26.
- Eficiência de secagem recalculada (553 vacas, de fev a set/26):

| Secagem | Vacas | Infectadas à secagem | Cura | Infectadas pós-parto |
|---|---|---|---|---|
| fev/26 | 80 | 40% | 75% | 23% |
| mar/26 | 100 | 39% | 64% | 10% |
| abr/26 | 99 | 27% | 74% | 19% |
| mai/26 | 79 | 37% | 83% | 24% |
| jun/26 | 68 | 46% | 65% | 30% |
| jul/26 | 74 | 34% | 68% | 20% |
| ago/26 | 50 | 42% | 71% | 14% |
| set/26 (parcial) | 3 | — | — | — |

  - Médias, sem setembro: infectadas à secagem 38% (204), cura 71% (145), infectadas pós-parto 20% (68), novilhas 21% (64 de 305).
- Fora da análise: 282 vacas ainda secas e 47 que já pariram mas ainda não tiveram controle pós-parto (vão entrar nos próximos controles).
- PDF regerado: `relatorios/ARKAFLA_Eficiencia_Secagem_16-10-2026.pdf` (1 página).

## Logo oficial (27/10/2026, painel versão 16)
- Arquivo do usuário: `assets/Logotipo_ARCAFLA.pdf`, vetorial, 1080×1080. Recortado sem a margem branca em `assets/logo_arcafla.svg` (vetorial, 38 KB) e em `assets/logo_arcafla.png` / `_small.png`.
- Onde entrou:
  - painel: cabeçalho e folha da aba Impressão (`scripts/patch_painel_logo.py`, último passo do `monta_painel.py`);
  - folhas no layout do modelo (dinâmica da CCS e eficiência de secagem);
  - PDF de dinâmica gerado do painel;
  - planilha: Leia-me e Impressão, no `gera_planilha.py`.
- O logo escreve **ARCAFLA** (com C); os arquivos e textos do projeto usam ARKAFLA. Perguntei ao usuário qual grafia usar nos textos.

## Nome oficial: ARCAFLA (27/10/2026)
- O usuário confirmou: "a partir de agora somos ARCAFLA" (com C, como no logo).
- Trocado ARKAFLA → ARCAFLA em todos os textos e nomes de saída:
  - painel: título, cabeçalho, relatório e impressão, via `painel/base_original.html`. Arquivo renomeado para `painel/painel_qualidade_ARCAFLA.html`.
  - folhas e PDFs: `relatorios/ARCAFLA_*`. Os PDFs com o nome antigo foram apagados e gerados de novo.
  - planilha: `ARCAFLA_Qualidade_do_Leite_2026.xlsx` no `gera_planilha.py`.
- Mantidos com o nome antigo, por serem caminhos internos: o repositório `arkafla` e esta nota (`claude/notas_analise_ARKAFLA.md`), que é o caminho que a skill espera.
  - A skill do projeto ainda escreve ARKAFLA e cita a planilha com esse nome. Sugerir ao usuário atualizar a skill.
- O relatório no Claude Docs ainda tem o título antigo. Oferecido atualizar.

## Mapa de pagamento de out/2026 (03/11/2026, painel versão 19)
- Arquivo: `dados/mapa_leite/mapa_2026-10.pdf` (mês 10/2026, emitido em 03/11/2026). Traz ago, set e out/26 e substitui esses meses do mapa de setembro.
- Out/26: 15 análises (o tanque 1 não tem o 4º período). Os períodos 1–3 batem exatamente com a análise oficial do laboratório.
  - CCS real ponderada pelo volume: 253 (set/26: 332); estimativa do controle de 16/10 sem o lote 10: 290.
  - CPP ponderada: 14,1. Produção do mês: 2.111.105 L.
- O pagamento ainda não acompanha a queda da CCS:
  - "Média Pagto" CCS 279,27 (POOL 226,98), contra 276,21 em set.
  - Prêmio de CCS 3,02% (R$ 0,0649/L, R$ 137.010,71), contra 3,09% em set.
  - A "Média Pagto" fica perto da média geométrica das análises dos últimos 3 meses (ago–out: 277,3), que ainda inclui setembro alto. O critério não está informado no mapa.
- Preço final: R$ 3,0173/L. Prêmio de CPP: 5,94%.
- Conflito de publicação: em 29/10 outra sessão publicou o painel com a 4ª coleta da análise oficial (24–25/10; relatório emitido em 29/10, cujo PDF não está aqui).
  - Os 4 registros foram trazidos para `dados/analise_oficial_extra.json`, que `le_analise_oficial.py` junta automaticamente. Os valores batem com o mapa de outubro (T2 232, T3 305, T4 251).
  - Publiquei por cima com as duas coisas juntas.

## Análise oficial do tanque – nov/2026, 1ª coleta (12/11/2026, painel versão 20)
- Arquivo: `dados/analise_oficial/analise_2026-11_emitido-2026-11-12.pdf` (mês 11/2026, emitido em 12/11/2026). São 68 linhas: 17 análises × 4 tanques, uma coleta (03–04/11).
- CCS por tanque: T1 226, T2 265, T3 212, T4 173. CPP entre 5 e 10.
  - Média simples: 219 (out/26 ponderada: 253). É prévia, sem volume; o mapa de nov/26 vai substituir.
- O tanque 4 caiu para 173: é o menor valor dele desde jul/26 (antes ficava entre 251 e 512).
- O painel mostra nov/26 marcado com "*" na aba Tanque.

## OnFarm atualizado até 16/11/2026 (17/11/2026, painel versão 21)
- Arquivo: `dados/cultura_onfarm/onfarm_2026-11-16.xlsx`. São 991 culturas de 17/01 a 16/11/2026.
  - As 839 da exportação anterior continuam iguais. Há 152 novas: 99 de nov, 28 de out e 25 de jan.
  - Esta exportação não tem mais a coluna "DIAGNOSTICO POR ANIMAL"; o leitor foi ajustado.
- Total: 848 culturas de mastite clínica e 143 na secagem.
  - As culturas na secagem começaram em set/26: 21 em set, 69 em out e 53 em nov.
  - Out–nov: 52 positivas e 48 negativas de 122. Agentes mais comuns nas positivas: Staph não aureus 31, Outros Gram-pos 17, Strep. ag/dysg 15, Strep. uberis 9.
- Mastite clínica:
  - out/26: 78 casos, 40 positivos (Strep. ag/dysg 24) e 32 negativos;
  - nov/26 (até 16/11): 46 casos, 17 positivos, 16 negativos e 7 aguardando leitura.
- **Qualidade do dado (grau):** até jun/26, 28–50% dos casos eram "Grave". Desde jul/26, quase todos estão como "Leve": em ago, 118 leves e 3 moderados; em set e nov, todos leves. Pode ser mudança no registro e não melhora real. Perguntar à fazenda.
- Resumo mensal: out/26 com 101 agentes isolados em resultados positivos; nov/26 parcial com 58.
- Ligação com o registro de mastite: 228 de 844 tratamentos (27%) têm cultura OnFarm até 3 dias do início. O registro de mastite vai só até 24/10.

## Registro de mastite atualizado até 12/11/2026 (17/11/2026, painel versão 22)
- Arquivo: `dados/MASTITE_2026.xlsx`, substituído pela versão nova da pasta completa. O histórico continua no git.
  - `dados/mastite_tratamentos_2026.xlsx` foi removido, porque a aba 2026 da pasta nova já traz todos os tratamentos.
- Aba 2026: 909 tratamentos. Os 844 anteriores não mudaram em nenhum campo. Há 65 novos, de 25/10 a 12/11: 29 em out e 36 em nov.
  - Produtos dos novos: Ubrolexin 29, sem produto 16, Mastjet 12, Mastgen 8. Todos têm quarto.
- As outras abas (hiperqueratose, SECAGEM, DOENÇAS GERAL) estão iguais: 1.836 secagens somando a exportação do rebanho, e 187 registros de doenças.
- Depois do controle de 16/10: 87 tratamentos até 12/11.
  - 19 retratamentos.
  - 56 de 82 (68%) em vacas que já tinham CCS ≥ 200.
  - Mais casos nos lotes 5 (22), 3 (19), 6 (13) e 2 (13).
  - Esses tratamentos entram no indicador do próximo controle.
- Vacas com 3 ou mais tratamentos em 2026: 96 (eram 83).

## Secagem com/sem Benzafort (planilha Benzafort_Arkafla.xlsx, recebida 01/12/2026)
- Arquivo: dados/secagem/Benzafort_Arkafla.xlsx (aba Planilha2; Planilha1 parece lista auxiliar desalinhada, não usada).
- Scripts: scripts/compara_secagem_benzafort.py → saida/secagem_benzafort.json; scripts/gera_pdf_benzafort_modelo.py → relatorios/ARCAFLA_Secagem_Benzafort_16-10-2026.pdf.
- 614 secagens (mai–dez/2025): 350 com Benzafort, 264 sem; bisnagas Ciprolac VS, Intrasec VS, Rilexine 500, Mamyzin-A; todas com Sellat.
- Seleção: infectadas à secagem 49% (com) × 6% (sem) → cura só descritível no grupo com Benzafort (64% no 1º controle, n=172; sem n=17).
- Sadias à secagem, nova infecção 1º controle: planilha 7% (com, n=178) × 22% (sem, n=247); APCBRH 28% (n=46) × 21% (n=90) → fontes discordam.
- Inconsistências: DATA PARTO com 15 datas (386 × 27/02/2026, 131 × 17/01/2026), bate com APCBRH em 7/202; 35 partos antes da secagem; 4472 duplicado; 67 vacas fora da base; CCS PARTO 1 = 1º controle APCBRH em 43/202, PARTO 2 = 2º em 98/193.
- Pendente: perguntar à fazenda a origem de CCS PARTO 1/2 e DATA PARTO; controles APCBRH de 2025 para conferir CCS SECAGEM.
- 01/12/2026: recebidos Relatórios 2.2 de 07/07/2025 a 15/01/2026 (REB 70105) → dados/apcbrh_2025/ (fora de dados/apcbrh para não alterar painel/classificação de 2026).
  - Script passou a ler 2025+2026 direto dos R22; critério igual à eficiência de secagem (média 60 d antes; período seco 20–120 d).
  - Conferência: CCS PARTO 1 = 1º ctrl APCBRH em 380/512 (bom em partos de 2025, ruim a partir de jan/26); PARTO 2 = 2º em 312/506; CCS SECAGEM = último ctrl em 95/414 (mesma faixa 337/414).
  - Resultado APCBRH (187 com / 170 sem): infectadas 39% × 15%; cura 1º ctrl 67% (73) × 62% (26); NI 1º ctrl 20% (114) × 19% (144); NI 2º 12% × 16%. Diferenças compatíveis com acaso (Fisher p ≥ 0,47).
  - Nas mesmas vacas, com CCS SECAGEM da planilha: NI 10% × 20% → vantagem aparente vem da classificação à secagem (20 "sadias" sem Benzafort com média ≥200; 30 "infectadas" com Benzafort com média <200).
- 01/12/2026: + R22 07/04, 06/05 e 06/06/2025 (falta mar/25). Agora 281 com / 227 sem Benzafort (de 614).
  - Infectadas 43% × 14%; cura 1º 71% (121) × 61% (31), p=0,38; NI 1º 16% (160) × 23% (196), p=0,14; NI 2º 11% × 17%, p=0,09.
  - OR de NI (Mantel-Haenszel) 0,65 bruto; 0,70 por bisnaga+lactação; 0,71 por bisnaga+mês → tendência, não confirmada.
  - Heterogêneo: Ciprolac NI 30% com × 9% sem; Intrasec 26% × 26%; Mamyzin 0% × 34%; Rilexine 2% × 28%. 1ª lactação 20% × 18%; 2ª+ 13,5% × 26%.
  - Mesmas vacas com CCS SECAGEM da planilha: NI 8% × 22% (22 "sadias" sem Benzafort com média ≥200; 35 "infectadas" com Benzafort com média <200).

## Controle 20/11/2026 (11º de 2026; recebido 01/12/2026)
- 1.567 vacas; CCS tanque APCBRH 345,5 (out 305); estimativa sem lote 10 = 331; real laticínio nov/26 = 219.
- ≥200: 34,0% (532; +7,9 p.p.); NI 17,4% (241; taxa 22,8%, 35 dias de intervalo); crônicas 17,2% (239); recuperadas 6,7%; cura no seco 64,7%; NI no seco 23,4%.
- Piora em todos os lotes; lotes novos 7 (144 vacas, 24% ≥200) e 15 (1 vaca). Top 10 = 10% da CCS do tanque (piora difusa).
- Painel republicado (versão 23). Registro de mastite só até 12/11.
- Mapa de fornecimento 11/2026 (emitido 01/12/2026) → dados/mapa_leite/mapa_2026-11.pdf. Produção 1.968.793 L (soma dos períodos confere exatamente).
  - CCS real nov/26 (média ponderada, 14 análises) 235 (out 253, set 332); "média pagto" CCS 269 (pool 230); CPP 9,7 (pool 9,1).
  - Prêmio CCS 3,26% (out 3,02%); gordura caiu 4,5→4,0%, proteína 4,3→4,1%; preço final R$ 2,9388/L (out 3,0173).
  - Estimativa do controle 20/11 (331) muito acima do real (235): diferença −96, a maior do ano.
- MASTITE_2026.xlsx atualizado (01/12/2026): 958 tratamentos até 30/11 (+49; nenhum removido). Nov: 84 registros, 64 vacas; 17 vacas com 2–3 registros no mês (troca de produto/retratamento: 3576, 4607, 2679 com 3).
  - Entre controles (17/10–20/11): 106 tratamentos (+19), 5,8/100 vacas/30 d.
  - Tratadas 01–20/11 (45 vacas) no controle 20/11: 15 crônicas, 13 NI, 8 fora do controle (lote 10?); lote 6 = 13.
  - Inconsistências: 3520 MASTJET início 13/10 com fim 16/11 (provável 13/11); 1746 fim 26/05 antes do início 23/06; produto "Mastite clinica" sem nome (19 em nov); grafias mastjet/MASTJET, mastgen/MASTGEN. Aba SECAGEM só até 21/10.
- Vacas secas em 01/12/2026 (exportação "Últimas secagens", 214 vacas) → dados/secagem/secagens_2026-12-01.xlsx. Leitor aceita DATA SECA em texto e guarda NotaSecagem (injetáveis: benzafort 47+11, tilofor 33, solucef 9, solucef+tilofor 6).
  - Histórico de secagens 1.836 → 1.942 (até 26/11). Out 87, nov 88 nesta lista; nenhuma vaca aparece em controle depois da secagem (consistente).
  - 16 vacas secas há mais de 120 dias (abr–jul/26: 3483, 4745, 3223, 3746, 3960, 4714, 2521, 3526, 4051, 5069, 2792, 3923, 4877, 3150, 3070, 218) → conferir situação.
  - Último controle antes da secagem ≥200: out 41/87, nov 38/88. 4224 (07/10) sem produto.
  - Eficiência de secagem refeita (último controle 20/11): média 37% infectadas, cura 71%, NI pós-parto 20%, novilhas 22% (nov/26 39%, n=28).
- Lotes informados pela fazenda (01/12/2026): lote 7 = pós-parto; lote 15 = vaca seca. Lote 10 continua sendo o único desviado.
  - Lote 7 em 20/11: 144 vacas, DEL 0–363 (mediana 67); 48 PB + 17 PE (pós-parto), 57 S, 10 C, 7 N, 4 R.
  - Lote 15: só a vaca 4308 (parto 24/09, DEL 57, 54,6 kg, CCS 16) → incoerente com "vaca seca"; mantida na estimativa (efeito 331,0 → 331,3 se excluída).
  - Sem o lote 7 a estimativa iria a 351 → lote 7 baixa a média; mantido no tanque até confirmação.
- Confirmado (01/12/2026): leite do lote 7 (pós-parto) vai para o tanque → lote 7 fica na estimativa do tanque e nos rankings.
- Confirmado (01/12/2026): vaca 4308 no lote 15 no controle de 20/11 foi erro de lote (não estava seca). Registro mantido como vaca em lactação (vai para o tanque); lote correto não informado.
- Lote da 4308 em 20/11 corrigido para 2 via dados/correcoes_lote.json (aplicado em le_relatorio; lote original guardado em lote_original). Lote 15 some do controle de 20/11.
- Quadro para equipes de ordenha (01/12/2026): scripts/gera_pdf_quadro_equipes.py → relatorios/ARCAFLA_Quadro_Equipes_20-11-2026.pdf. Cartões do rebanho, tabela por lote com semáforo (metas de referência a validar com o veterinário), evolução ≥200 e NI, rotina de ordenha.
  - Lote 7 sem nenhum tratamento clínico registrado entre 16/10 e 20/11 (conferir se casos do pós-parto são anotados). Hiperqueratose é de 01/05/2026 (desatualizada).
  - Falta: qual equipe/turno ordenha cada lote, para virar quadro por equipe.
- Folhas individuais para equipes (01/12/2026): scripts/gera_pdf_indicadores_equipes.py → relatorios/equipes/ (Ind1 CCS tanque 235 atenção; Ind2 CPP 14 na meta; Ind3 vacas ≥200 34,0% fora; Ind4 NI 22,8% fora; Ind5 mastite clínica nov 5,4/100 vacas/30 d fora).
  - Fazenda tem resultados mensais por equipe: % ordenhas bimodais e vacas/hora no carrossel → pedir arquivos para Ind6/Ind7 por equipe.
- Folhas para equipes revisadas a pedido (01/12/2026): agora 4 indicadores — Ind1 CCS tanque (explicação de CCS, só histórico mensal, sem tanques), Ind2 CPP (explicação, histórico + análises do mês), Ind3 novas infecções (meta < 10%), Ind4 mastite clínica (explicação, meta < 5%, atenção 5–7, agir > 7; ações da fazenda). "Vacas com CCS alta" excluída. Títulos maiores e em negrito.
- Protocolo da fazenda (informado 01/12/2026): mastite clínica → identificar o animal de laranja, coletar amostra do quarto e aplicar anti-inflamatório; grau 2 ou 3 → comunicar, tratamento com antibiótico acompanhado pela equipe da sanidade. Texto usado no Ind4.
- Protocolo de ordenha da fazenda (Ind1): pré-dipping → 3 jatos (identificar clínica e estimular) → pré-dipping → secagem eficiente → teteira (úbere com identificação azul = teto seco). Lote 10 = fitas vermelhas, em carência, nunca passa pelo carrossel.
- Folhas das equipes com jan–nov/26: novas infecções com controle 15/01 (vs 13/12/2025, de dados/apcbrh_2025); mastite clínica jan–nov (jan = 4,9; vacas do controle 15/01); CCS e CPP do tanque só jul–nov (jan–jun sem mapa → 's/ dado'; pedir mapas de mar/26 e jun/26).
- Mapas de fornecimento 02 a 06/2026 (emitidos 01/12/2026) → dados/mapa_leite/. Agora há CCS/CPP reais de dez/25 a nov/26 (179 análises).
  - CCS real (ponderada): dez/25 197, jan 254, fev 264, mar 238, abr 247, mai 267, jun 237, jul 250, ago 260, set 332, out 253, nov 235.
  - CPP: jan 14, fev 8, mar 10, abr 10, mai 61 (tanque 4, 4º período de mai: CCS 402 e CPP 554 — conferido no PDF), jun 26 (T2·4 77, T3·4 72), jul 42 (T2·1 338), ago 13, set 15, out 14, nov 14.
  - Volumes somados = produção do mês em mar, abr e nov; fev, mai, jun, set e out com períodos sem análise no mapa. Tanque 5 aparece só em dez/25 (1.372 L).
  - Corrigido gera_pdf_indicadores_equipes.py: média mensal usa todas as análises do mês (antes pegava só o mapa mais recente).
- Meta CPP alterada para < 10 mil UFC/mL (pedido 01/12/2026); faixas: atenção 10–20, agir > 20. Gráficos com meta 'abaixo de' (CPP, NI, mastite) pintam valor igual à meta como atenção.
- Ind3 (novas infecções): explicação ampliada e ações pelo protocolo da fazenda (6 passos + destaque lote 10/laranja). Quadro geral sincronizado: CPP < 10 (10–20, > 20), NI < 10, mastite clínica < 5 (5–7, > 7).
- Indicadores por equipe (INDICADORES_AGOSTO.xlsx, recebido 01/12/2026; abas jan–out/26) → dados/equipes/INDICADORES_ordenha_2026.xlsx; scripts/le_equipes_ordenha.py → dados/equipes_ordenha.json; scripts/gera_pdf_equipes_ordenha.py → Ind5 Bimodal e Ind6 Vacas/hora (out/26).
  - 3 equipes até nov/26; 4 a partir de dez/26 (script lê o número de equipes dos dados). Equipes revezam turnos. Volume de leite desconsiderado (pedido).
  - Correções: bimodal jan–jun em fração (×100); aba maio com ano 2025 em todas as datas e junho com 1 data 2025 (usado o mês da aba); set com datas em texto, 14 ordenhas sem % bimodal e 3 linhas vazias (dia 31); ago 31 noite e out 25 noite sem bimodal; cabeçalho vacas/hora de jan = "0".
  - Out/26: bimodal E1 6,8 · E2 5,2 · E3 6,9 (média 6,3%; meta sugerida < 10%, atenção 10–12); vacas/h E1 326 · E2 317 · E3 319 (meta a definir). Tendência no ano: bimodal ~10% (jan, fev, mai) → 6,3%; vacas/h 291 → 320.
- Meta bimodal da fazenda: < 8% (atenção 8–10, agir > 10). Out/26 todas as equipes na meta; acima de 8% em jan, fev, mai (todas), jul (E1, E3), ago (E3) e set (E3).
- Meta vacas/hora no carrossel: ≥ 300 (atenção 280–299, agir < 280). Jan–mai/26 todas as equipes abaixo de 300; desde jun/26 acima (exceto E3 em set = 299,5).
- Faixas Bom/Atenção/Agir retiradas do quadro de metas de todas as folhas (Ind1–Ind6) e do quadro geral (pedido 01/12/2026); cores continuam indicando a situação.
- Painel: nova aba fixa 'Indicadores ordenha' (2ª aba) com as folhas Ind1–Ind6 embutidas (iframe srcdoc, escala à largura, botão Imprimir). scripts/patch_painel_ordenha.py; monta_painel.py agora gera as folhas antes de aplicar os patches.
- Meta CCS do tanque passa a '< 200' (folha Ind1, quadro geral e aba do painel).
- Folhas Ind1–Ind6 com letra maior para o quadro de indicadores da fazenda (textos 16px, títulos 20–24px, gráficos 15–17px); meses só com o nome (ano no título); CCS com 'O que é CCS?' sob o gráfico.

## Controle 18/12/2026 (12º de 2026; recebido 29/12/2026)
- R22_70105_291226 → dados/apcbrh/R22_2026-12-18.xlsx. 1.422 vacas; "média CCS tanque" APCBRH 259,9 (nov 345,5).
- **Relatório sem a coluna LOTE** (ordenado por APELIDO): lote gravado como "0"; estimativa sem lote 10 = indisponível (painel mostra "–" e aviso); folhas por lote mostram aviso. Pedir lista de lotes de 18/12 ou reexportar.
- ≥200: 23,6% (336; −10,3 p.p.); NI 7,2% (94; taxa 10,6%, 28 d); crônicas 16,3% (212); recuperadas 15,3% (199); cura no seco 72,7%; NI no seco 19,0%.
- Saíram 264 vacas desde 20/11 (130 com DEL ≥ 250; 44,7% delas ≥200 em 20/11); entraram 119 (108 com DEL ≤ 35). Melhora também nas que ficaram: ≥200 de 31,8% → 23,6% (1.303 vacas).
- Eficiência de secagem: parto agora vem do Relatório 2.2 quando a exportação não traz (706 vacas avaliadas; set 71, out 60). Novilhas paridas em nov 41% (n=41), dez 30% (n=10).
- Mastite clínica: registro só até 30/11 (período 20/11–18/12 incompleto).
