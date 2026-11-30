# Cadastrar as escalas Dez/2026–Nov/2027 no Secullum Ponto Web

Instruções para a sessão do Claude que roda no computador da fazenda, com a extensão Claude no Chrome
e o Ponto Web já logado (https://pontoweb.secullum.com.br/#/escalas-mensais).

## Arquivos
- `escala_por_pessoa_dia.csv` (separador `;`): uma linha por pessoa ou equipe e por dia, de 01/12/2026 a 30/11/2027.
  A fonte é a aba "Lista" da planilha "Escalas Atividade Leite – Dez 2026 a Nov 2027".
- `mapa_horarios.csv`: cada combinação de setor e código usada na escala. Preencha a coluna
  `Numero_horario_Secullum` com o número do horário cadastrado em Cadastros → Horários.

## Antes de lançar (a resposta vem da gestão)
1. Preencher `mapa_horarios.csv`. Ficaram em "definir" os horários de Trab (Manejo, Trato, Oficina,
   Conforto e Dejetos), Bez e Nov. Se um horário não existir no Secullum, cadastre-o primeiro.
2. Ordenha: a planilha traz só "Equipe 1" a "Equipe 4". Listar as 6 pessoas de cada equipe
   (líderes: E1 Ronie e Cleusa · E2 Daiana e Joice · E3 Itacir e André · E4 Wesley e Patrick).
   Cada pessoa recebe a escala da sua equipe.
3. Folga tracejada (`Folga_tracejada = Sim`): a pessoa trabalha, mas o dia conta como folga no eSocial
   e é pago com 100% de hora extra. Definir como isso entra no Secullum.
4. "A contratar" (Aux. Dejetos 2): fica de fora até a contratação.

## Lançamento
- Em Escalas Mensais, para cada funcionário e cada mês, colocar em cada dia o número do horário
  (ou a folga) conforme o CSV.
- Começar por um funcionário e um mês. Conferir com a gestão antes de seguir para os demais.
- Não apagar nem sobrescrever escalas já lançadas sem confirmar com a gestão.
