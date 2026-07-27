# Projeto: Site "Votação CLDF — PL 1882/2025 (Banco Master)" — Data Journalism Style

## Contexto

No dia 19/08/2025 a Câmara Legislativa do Distrito Federal (CLDF) aprovou, em regime de urgência e em dois turnos, o PL 1882/2025, que autorizava o Banco de Brasília (BRB) a adquirir participação no Banco Master. O negócio acabou não se concretizando porque o Banco Central vetou a operação em 03/09/2025. Mesmo assim, o episódio trouxe prejuízos ao DF, e é importante — sobretudo em ano eleitoral — que a população saiba como se deu a tramitação e como cada deputado e deputada votou.

Quero construir um site estático de visualização de dados, no estilo data journalism, hospedado no GitHub Pages a partir do meu repositório.

Fontes de dados para o site (arquivos que vou fornecer):
- `presenca_votacao_deputados.csv`
- `manifestacoes_PL_1882_2025.csv`
- Textos e narrativa: arquivo `CLDF - Votação Master.md` (fornecido em anexo)

**IMPORTANTE — sobre o Master.md:** os textos corridos desse arquivo (Introdução, A Tramitação do PL, Iniciativa, Deliberação, Votação) são o **conteúdo editorial final** do site — devem ser usados **literalmente, sem reescrever, resumir ou parafrasear**. O texto já está pronto e revisado. As anotações entre colchetes `[ ]` dentro do arquivo NÃO são texto do site — são instruções de construção (o que virar gráfico, o que virar destaque visual, o que precisa de foto, etc.), e é isso que este briefing traduz em instruções técnicas mais explícitas para o Code. Ou seja: este briefing complementa o Master.md (organiza estrutura, dados e estilo) — ele não substitui nem reformula o texto do Master.md.

---

## Estrutura dos dados

### presenca_votacao_deputados.csv
Uma linha por deputado(a), com as colunas:
- `Deputado` (string) — nome de exercício
- `Partido` (string) — sigla do partido
- `Presença 65ª Sessão Ordinária` (string) — "Presente" ou motivo de ausência (ex: "Ausente (licenciado, AMD nº 147/2025)")
- `Presença 18ª Sessão Extraordinária` (string) — mesmo padrão acima
- `Votação 1º Turno` (string) — "Sim" / "Não" / "—" (traço para quem não estava em exercício)
- `Votação 2º Turno` (string) — "Sim" / "Não" / "Não votou" (caso especial do deputado Thiago Manzoni, que esteve presente mas não consta na lista de votação do 2º turno) / "—"

**Casos especiais a tratar no site:**
- Dois deputados (Daniel Donizet e Joaquim Roriz Neto) estavam licenciados nas duas sessões e não participaram das votações — devem aparecer identificados como licenciados, não como "ausentes" comuns, e não devem contar nos totais de votos.
- Thiago Manzoni votou "Sim" no 1º turno e não votou no 2º turno — isso precisa de uma observação textual visível no card dele, não apenas o dado bruto.

### manifestacoes_PL_1882_2025.csv
Uma ou mais linhas por deputado(a) que se manifestou em plenário, com as colunas:
- `Deputado` (string)
- `Partido` (string)
- `Posicao` (string) — "Contra", "A favor (parecer de relatoria)" (só se aplica aos 3 relatores), etc.
- `Tema` (string) — categoria do argumento (ex: "Falta de documentos/transparência", "Risco financeiro do Banco Master", "Ilegalidades regimentais e orçamentárias", "Parecer CDESCTMAT/CEOF/CCJ", "Citação direta/conclusão")
- `Citacao` (string) — trecho de fala, às vezes longo
- `Sessao` (string) — identifica turno e ata de origem (ex: "1º turno (ata_65)", "2º turno (ata_18)")

**Observação importante para a narrativa:** as únicas manifestações favoráveis registradas nas atas vieram como pareceres técnicos dos três relatores de comissão (não houve discurso de mérito de nenhum deputado da base) — isso deve aparecer destacado no site, com a citação do deputado Max Maciel sobre o assunto.

---

## Texto introdutório do site

Usar como bloco de abertura o texto **literal** da seção "Introdução" do `CLDF - Votação Master.md` (os quatro parágrafos completos, incluindo a menção ao ano eleitoral) — não resumir nem reescrever.

No rodapé do site (footer), incluir fontes:
> Dados: Câmara Legislativa do Distrito Federal (atas das sessões, painel de votação e presença) · Elaboração: [seu nome/veículo]

---

## Menu de navegação

O site deve ter um menu de navegação fixo (sticky no topo ou lateral), com links para cada seção listada abaixo:
1. Introdução
2. A Tramitação
3. Dados da Votação
4. Como Votou Cada Deputado
5. (opcional) Manifestações em Plenário

O menu deve destacar visualmente (highlight) a seção atualmente visível ao rolar a página (scroll-spy), e permitir navegação suave (smooth scroll) entre seções. Em telas menores (mobile), deve colapsar em um menu hambúrguer.

---

## O que construir

### Seção 1 — Introdução
- Texto de abertura (acima).
- Destaque para: data da aprovação, resultado dos dois turnos, e o desfecho (veto do Banco Central em 03/09).

### Seção 2 — A Tramitação
- Usar o texto corrido das seções "A Tramitação do PL", "Iniciativa" e "Deliberação" do Master.md **na íntegra e literalmente** como corpo de texto da seção (não resumir). Os itens abaixo indicam apenas o que deve ganhar tratamento visual adicional (timeline, cards, destaque), não substituem o texto.
- Linha do tempo (timeline) dos eventos: 14/08 (envio pelo governador, regime de urgência) → 18/08 (despacho da Secretaria Legislativa) → 19/08 (votação em dois turnos) → 03/09 (veto do Banco Central).
- Card do autor: Governador Ibaneis Rocha (incluir foto — buscar em fonte oficial), com a citação sobre os "objetivos estratégicos do BRB".
- Explicar a emenda do PT que restringiu o escopo genérico do projeto original à compra do Banco Master.
- Cards dos três relatores (nome, partido, comissão, parecer): Rogério Morro da Cruz (PRD, CDESCTMAT), Eduardo Pedrosa (União, CEOF), Robério Negreiros (PSD, CCJ) — todos favoráveis, com a citação de cada parecer (vem do `manifestacoes_PL_1882_2025.csv`, Tema = nome da comissão).
- Citação de destaque do deputado Max Maciel (PSOL): que nenhum deputado da base defendeu o mérito do projeto em plenário.

### Seção 3 — Dados da Votação (agregados)
- Números em destaque, com cores: **azul para votos favoráveis, vermelho para votos contrários** (usar essa convenção de cor em todo o site, de forma consistente).
  - 1º turno: 15 favoráveis x 7 contrários
  - 2º turno: 14 favoráveis x 7 contrários
- Gráfico de votos por partido — absoluto e proporcional (barras empilhadas ou agrupadas), calculado a partir do `presenca_votacao_deputados.csv`.
- Nota visível sobre os dois deputados licenciados (não contam no total) e sobre o caso do Thiago Manzoni.

### Seção 4 — Como Votou Cada Deputado
- Um card por deputado(a), com:
  - Foto (buscar no site oficial da CLDF — legislatura 2023–2026 — e hospedar localmente ou referenciar por URL, a decidir com o Code)
  - Nome e partido
  - Moldura/anel colorido na foto de acordo com o voto (azul = favorável, vermelho = contrário, cinza/neutro = licenciado ou não votou)
- Agrupar os cards por partido.
- Badge especial para os três relatores, identificando o papel (ex: "Relator CDESCTMAT").
- Observação textual nos casos especiais (licenciados, Thiago Manzoni).
- Ao passar o mouse ou clicar no card, exibir um painel/modal de detalhe com:
  - Como votou em cada um dos dois turnos
  - Se houver manifestação em plenário (`manifestacoes_PL_1882_2025.csv`), mostrar a(s) citação(ões) daquele deputado, organizadas por tema, com indicação do turno/ata de origem.

### Seção 5 (opcional, pode ser parte da Seção 4) — Manifestações em Plenário
- Se preferir destacar isoladamente: lista filtrável por tema (Falta de documentos/transparência, Risco financeiro do Banco Master, Ilegalidades regimentais e orçamentárias, Pareceres favoráveis) com as citações e autores.

---

## Estilo visual

Referência: https://data-journalism-26.github.io/ — visual clean, moderno e simples, tom editorial/jornalístico (não "dashboard corporativo").

- Tema claro ou escuro (a definir/testar), mas priorizando limpeza visual e legibilidade acima de tudo.
- Paleta de cores centrada na convenção de voto: **azul para favorável, vermelho para contrário**, com uma cor neutra (cinza) para não-votos/licenças. Evitar poluir a paleta com muitas outras cores de destaque para não competir com essa codificação.
- Fotos dos deputados em formato circular, com anel colorido indicando o voto.
- Cards com borda de destaque em apenas um lado (efeito "post-it"), linhas divisórias finas, espaçamento generoso entre seções.
- Tipografia: título principal em fonte condensada/bold tipo pôster; texto de corpo em fonte legível; navegação em caixa alta com letter-spacing, se combinar com o tom editorial.

---

## Preferências técnicas

- Site estático (HTML/CSS/JS), sem necessidade de framework pesado, a menos que o Code recomende algo mais adequado para os gráficos e o filtro por tema/partido.
- Os dados devem ser carregados a partir dos arquivos `presenca_votacao_deputados.csv` e `manifestacoes_PL_1882_2025.csv` (vou fornecer os arquivos) — o Code pode convertê-los para JSON no processo de build, se for mais prático.
- Fotos dos deputados: extrair do site oficial da CLDF (https://www.cl.df.gov.br/deputados-2023-2026); combinar com o Code a melhor forma de obter e hospedar essas imagens (download local no repositório vs. hotlink).
- Configurar o projeto com git e orientar/executar o deploy no GitHub Pages a partir do meu repositório.
- Menu de navegação fixo com scroll-spy e smooth scroll, responsivo (colapsa em hambúrguer no mobile).

---

## Referências úteis (contexto, não para scraping direto de texto)
- Matéria sobre a aprovação: https://www.cl.df.gov.br/-/cldf-autoriza-brb-a-comprar-banco-master
- Proposição: https://www.cl.df.gov.br/web/guest/proposicao/-/documentos/PL_1882_2025
- Deputados da legislatura atual (fotos): https://www.cl.df.gov.br/deputados-2023-2026
- Blocos partidários e líderes: https://www.cl.df.gov.br/blocos-e-lideres
