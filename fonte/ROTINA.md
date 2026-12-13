# Rotina de atualização do catálogo DYUP

Pastas no computador da loja (C:\Users\User\Desktop\CLAUDE DYUP\Estoque-Catalogo DYUP):
- `ESTOQUE LINX\` planilha ExportacaoRegistroInventario*.xls (pega a de maior mtimeMs; olhar também a raiz)
- `REVISAO DE PRODUTOS.xlsx` planilha de revisão: coluna "Excluir?" tira o produto do site, "Trocar foto?" pede foto nova
- `FOTOS NOVAS\` fotos com o nome = referência do Linx (REF.jpg, REF_2.png ...)
- `fotos-padrao\` cópia das fotos já padronizadas

Controle do que já foi processado (em /mnt/project-files/catalogo/):
`ultimo-estoque.json` (planilha do Linx), `ultima-revisao.json` ({mtimeMs}), `ultimas-fotos.json` ([{nome, mtimeMs}]).

Passos (só segue se algo for novo; senão termina em silêncio):
1. `git pull -q origin main`. Traga com device_stage_files a planilha do Linx (a nova, ou a última processada se só mudou revisão/foto),
   a REVISAO DE PRODUTOS.xlsx e as fotos novas/alteradas.
2. `python3 revisao.py ler "<revisao.xlsx>"` grava excluir-revisao.txt.
3. `python3 parse.py "<linx.xls>" > raw.json`
4. Fotos: copie as novas para uma pasta vazia e rode `python3 fotos.py <pasta> /mnt/project-files/catalogo/fotos-padrao raw.json`. Tênis: refaça com foto_catalogo.py (ver padrão das fotos de tênis abaixo) por cima da saída do fotos.py.
   Saída: ok / sem_ref (nome não bate com referência: não publica e avisa) / falha. Confira as fotos geradas olhando a imagem.
   Grave a lista de refs publicadas (sem o _2) num json para o passo 6. Envie as fotos geradas para `fotos-padrao\` no computador.
5. `SITE=.. python3 build.py DD/MM/AAAA` (data do cabeçalho da planilha do Linx); `rm -f raw.json`. Compare o ITENS antes e depois.
6. `python3 revisao.py atualizar "<revisao.xlsx>" <saida.xlsx> ../index.html <refs_publicadas.json>` e grave a saída de volta em
   REVISAO DE PRODUTOS.xlsx com expectedMtimeMs da cópia lida (se rejeitar porque a pessoa mexeu ou está com o arquivo aberto, avise).
7. Commit (dyup-official) e push; copie os arquivos da fonte alterados para /mnt/project-files/catalogo/; atualize os três json de controle
   (o mtime da revisão é o do arquivo depois de gravado).
8. Responda em português, em poucas linhas: data do estoque, o que entrou/saiu/mudou, fotos publicadas, pendências.

Andamento na página do botão (https://claude.ai/artifact/1NE66C7ER1rxpLo77TgfyW), só em cliques do botão:
o documento `status/atual` do banco do artefato (ArtifactData, url do artefato) mostra o estado para o Leonardo.
- Ao começar: update `{estado:"processando", em:<agora ms>}` (com if_version lido no get).
- Ao terminar: `{estado:"pronto", em, texto:"<data do estoque e resumo em 1-2 linhas>"}`, ou `estado:"sem_novidade"`,
  ou `estado:"erro"` com o motivo (ex.: computador da loja não respondeu; planilha aberta).
- Se o computador estiver fora num clique: grave `erro` com "O computador da loja não respondeu. Tente de novo mais tarde."

Resumo na página do botão (só editores veem), em toda rotina que publicar (agendada ou botão):
`python3 resumo.py "<linx.xls>" ../index.html DD/MM/AAAA <ms do push> > <scratch>/resumo.json` e ArtifactData set em `resumo/atual`
(file_path, com if_version lido no get). Peças e valor vêm do "Total Geral" do Linx (loja inteira, preço de venda).

O painel precisa ficar privado (só o dono): público, o db_write recusa (public_audience). Hoje grava-se com mcp__claude-artifacts__db_get/db_write (slug 02f6af4d-e9a5-489b-a81c-ada65c3df71d, ifVersion).
Gravar no computador: device_commit_files com `stagedPath` (caminho em /mnt/project-files) e `fileUuid: ""`; só fileUuid dá 404.

Limpeza no clique do botão (pedido do Leonardo em 10/11/2026), depois de publicar:
- ESTOQUE LINX: manter só a planilha .xls mais recente (por mtime), a que acabou de ser processada; apagar todas as outras (pedido do Leonardo em 12/11/2026).
- FOTOS NOVAS: apagar as fotos já publicadas (as que estão em ultimas-fotos.json e cuja versão tratada está em fotos-padrao). Nunca LEIA-ME.txt.
- Só apaga se houver ferramenta de apagar no computador (device_bash); sem ela, deixa para o próximo clique.

Painel com o site (pedido do Leonardo em 23/11/2026): o artefato do botão (02f6af4d) mostra o painel em cima e uma cópia do site embaixo para ele comentar.
Depois de todo push que muda o site: `python3 painel/monta.py /home/claude/catalogo-dyup <scratch>/painel-catalogo.html DD/MM/AAAA` e
publish_files do arquivo como index.html no slug 02f6af4d (base_version do get_artifact). Comentários feitos no site viram pedidos de mudança no site real.

## Descrições de produto e página de produto (desde 23/11/2026)
- Só o NOME da tecnologia fica como a marca escreve (com ™/®: "FF BLAST™ MAX", "PureGEL®", "FLUIDRIDE®", "ZoomX"). O complemento é traduzido: foam = espuma, plate = placa, trampoline pod = formato de trampolim, outsole = solado, cushioning = amortecimento. Nos campos da ficha, só os nomes separados por " | " (ex.: solado "ASICSGRIP™ | AHAR® LO"). Tipo de cabedal como Engineered Mesh/Knit/Woven fica em inglês. Padrão do Leonardo, Novablast 6, 23/11/2026.
- Se o site da marca não tiver algum dado da ficha, pesquisar em lojas e reviews especializados (Running Warehouse, Fleet Feet, RunRepeat, REI) e anotar a fonte no campo obs. Só deixar "—" se nenhuma fonte confiável trouxer o dado. Pedido do Leonardo em 23/11/2026.
- Cada produto tem página própria no site (#p/marca-modelo-cor), com galeria, cores, tamanhos, descrição e ficha técnica.
- Descrições ficam no painel 02f6af4d, coleção `descricoes` (id = slug de marca + modelo; status pendente/aprovado; aprovado_em, publicado_em).
- Produto novo no site (modelo sem doc em `descricoes`): buscar dados SÓ no site oficial da marca, escrever no padrão (Descrição 2–3 frases, Indicado para, Ficha: Amortecimento, Pisada, Drop, Peso, Entressola, Cabedal, Solado; "—" quando a marca não informa), gravar como "pendente" com fontes, e avisar o Leonardo.
- Botão "Publicar aprovadas no site" (comentário do painel): copiar as aprovadas para `fonte/descricoes.json` (campos do site + aprovado_em), rodar o build, push, gravar publicado_em em cada doc (status continua "aprovado") e remontar o painel.
- Fotos extras: REF_2.jpg, REF_3.jpg... em fotos-padrao entram como galeria na página do produto.
- Ordem das fotos de tênis (regra do Leonardo, 24/11/2026), seja qual for o nome do arquivo na pasta: 1ª (capa, REF) bico para a DIREITA; 2ª (REF_2) bico para a ESQUERDA; 3ª (REF_3) solado; 4ª (REF_4) traseira, se tiver. Confira olhando cada foto e renomeie para essa ordem antes de publicar. Não espelhe a 2ª foto.

- Padrão das fotos de tênis (desde 23/11/2026, regra do Leonardo em fonte/regra-fotos-catalogo.md): rodar `python3 foto_catalogo.py <original> <saida.jpg>` em cada tênis (recorte rembg isnet-general-use, fundo branco DYUP #F8F7F2, só a sombra da foto original, tênis com 86% da largura, sola a 74% da altura, 1000 px). Instalar uma vez: `python3 -m pip install "rembg[cpu]"`. Bico para a direita: se vier para a esquerda, espelhar. Conferir borda da sola e calcanhar; se sobrar fundo antigo ou faltar pedaço, não corrigir à mão: avisar o Leonardo e deixar a foto de fora. Nunca recorte por cor/contorno próprio nem sombra nova. Roupas e acessórios (desde 28/11/2026, aprovado pelo Leonardo): mesmo padrão dos tênis com `python3 foto_roupa.py <original> <saida.jpg>` (recorte rembg, fundo #F8F7F2, sem sombra nenhuma, produto centralizado cabendo em 80% x 80%, 1000 px), por cima da saída do fotos.py. Conferir bordas; recorte ruim (ex.: foto com modelo em que some braço ou sobra perna) não entra: mantém a foto anterior e avisa. Em 28/11 ficaram com a foto antiga: FN3307-229 e FN3355-010. Pendentes em 23/11: HM6803-005 (fundo degradê) e HV8154-100 (mancha no calcanhar) seguem com a foto anterior.
- Selo "Novidade" (pedido do Leonardo, 24/11/2026): aparece no card de todo produto que entrou no site há menos de 30 dias (campo ent, de fonte/entrada.json) e some sozinho depois, sem precisar atualizar. As cargas iniciais (até 27/10/2026) não contam. Configuração em fonte/template.html: NOVO_DIAS e NOVO_DESDE.
- Ordem do site (24/11/2026): na ordenação padrão "Mais novos", os produtos sem foto vão para o fim, e o selo Novidade só vale para produto com foto. As novidades com foto vêm primeiro; depois segue a ordem de sempre (corrida primeiro, marca com entrada mais recente antes). Regra: novidades vêm primeiro.

## Banners do topo (desde 28/11/2026)
- Ficam em `fonte/banners.json` (ordem = ordem no site) + imagens em `fonte/banners/`. O build copia para `banners/` e resolve o link.
- Link: `ref:REF` (abre o produto; se a ref sair do site, o banner some sozinho), `categoria:Bermudas`, `marca:NEW BALANCE` ou `novidades`.
- Estilo aprovado: foto inteira, texto branco embaixo à esquerda (linha pequena em maiúsculas + título + botão branco "VER PRODUTO"). Gerar com `python3 fonte/banner_foto.py FOTO fonte/banners/NOME "MARCA · COR" "Modelo"` → NOME.jpg (1920×820) e NOME-celular.jpg (1080×1350). Foto em pé: as laterais do computador são completadas com o próprio fundo.
- Sempre mostrar prévia (computador e celular) e esperar aprovação antes de publicar. Depois de publicar, remontar o painel.
- **Pelo painel (desde 02/12/2026):** tela "Banners do topo do site" no painel 02f6af4d, coleção `banners` do db (campos: ordem, ativo, link "ref:/categoria:/marca:/novidades", linha, titulo, alt, img = arquivo publicado em fonte/banners/, foto = {id,url,nome} do upload pelo assets, pendente, excluir). O botão "Publicar banners" acorda o Claude ("Publicar banners: …") e grava status/banners {estado:"pedido"}. Ao publicar: status/banners = processando; para cada doc com foto nova, baixar com read_asset e gerar `BOTAO="VER PRODUTO|VER COLEÇÃO|VER MARCA|VER NOVIDADES" python3 fonte/banner_foto.py FOTO fonte/banners/banner-SLUG "LINHA" "TÍTULO"` (conferir o recorte; se ficar ruim, não publicar e avisar); docs com excluir → apagar o doc e as imagens; montar fonte/banners.json só com ativo≠false na ordem; build, conferir, push; atualizar cada doc (img, pendente:false, sem foto) e status/banners = pronto; remontar o painel.

## Produtos pelo painel (desde 02/12/2026)
- Tela "Produtos" no painel 02f6af4d. Coleção `produtos/{pid}` (marca, modelo, cor, refs, mk, grupo, destaque, novidade auto|sempre|nunca, ocultar, fotos?, pendente) e `descricoes/{mk}` (status aprovado, aprovado_em > publicado_em = falta publicar). Botão "Publicar produtos" acorda o Claude e grava status/produtos {estado:"pedido"}.
- Ao publicar (status/produtos = processando):
  - destaque/novidade → `fonte/produtos.json` {pid: {destaque, novidade}} (só o que difere do padrão).
  - ocultar → refs em `fonte/ocultar.txt` (uma por linha, `REF  # nome`); desmarcado → tirar as refs de lá.
  - fotos (lista na ordem nova): {o:n} = n-ésima foto atual do produto (it.fotos ou foto), {id,url} = upload novo (baixar com read_asset, recortar com foto_catalogo.py para tênis ou foto_roupa.py para roupa; recorte ruim → não publicar essa foto e avisar), fora:true = tirar. Regravar em fotos-padrao como REF.jpg, REF_2.jpg… na ordem final (guardar as antigas em fotos-padrao/_antigas/).
  - descrições aprovadas → `fonte/descricoes.json` (mesmo fluxo de "Publicar aprovadas"), gravar publicado_em.
  - build, conferir, push; nos docs: pendente:false, publicado_em; status/produtos = pronto; remontar o painel.

## Descontos pelo painel (desde 02/12/2026)
- Página "Descontos" do painel. Coleção `promocoes/{pid}` (pct, ate AAAA-MM-DD ou "", marca, modelo, cor, refs, preco_cheio, pendente, remover, publicado_em). Botão "Publicar descontos" acorda o Claude e grava status/descontos {estado:"pedido"}.
- Ao publicar: status/descontos = processando; montar `fonte/promocoes.json` {pid: {pct, ate, preco_final se houver}} (desde 08/12/2026 o painel aceita preço final em R$: `preco_final` manda no preço e o % do selo é calculado) com os docs sem remover (docs com remover → apagar o doc); build (o build grava "de", "pct", "ate" e o preço com desconto; o site volta ao preço cheio sozinho depois de "ate"), conferir, push; docs: pendente:false, publicado_em; status/descontos = pronto; remontar o painel.
- Preço com desconto exato em centavos (aprovado 02/12/2026).
- Parcelamento no site (02/12/2026): parcela mínima R$ 100, até 10x sem juros, sobre o preço final (com desconto). Abaixo de R$ 200 não mostra. Ajuste em PARC_MAX / parc() no template.html.

## Layout pelo painel (desde 02/12/2026)
- Página "Layout" do painel (com os Banners dentro). Doc `layout/atual` (avisos [{texto, link}], whatsapp, whatsapp_encordoamento, instagram, rodape, menu [{id, mostrar}], categorias [ordem], cat_produtos {grupo: pid}, pendente). Botão "Publicar layout" acorda o Claude e grava status/layout {estado:"pedido"}.
- Ao publicar: status/layout = processando; gravar `fonte/layout.json` com esses campos (sem pendente/editado_em); build (o build valida e usa o padrão para o que faltar), conferir no navegador (faixa, menu, blocos, links), push; doc: pendente:false, publicado_em; status/layout = pronto; remontar o painel.
- Desde 02/12/2026 o relatório do Linx vem com Cód.Barras, CST e NCM; parse.py acha as colunas pelo cabeçalho (aceita o formato antigo). Com `EAN_OUT=/mnt/project-files/catalogo/mercado-livre/eans.json` ele grava ref, tamanho, EAN e NCM (para o Mercado Livre; nunca no site).

## Mercado Livre (página do painel, botão "Gerar planilha")
O comentário "Gerar planilha do Mercado Livre…" chega quando a pessoa toca no botão. Passos:
1. `status/ml` → `{estado:"processando"}`.
2. Ler do db do painel a coleção `ml` (`{REF:{incluir, genero}}`) e o doc `mlconfig/atual` (`markup, tipo, reserva, retirada`) e gravar em escolhas.json: `{"config":{...},"itens":{REF:{incluir,genero}}}`.
3. Planilha modelo: a mais nova `Anunciar-*.xlsx` da pasta do PC `Estoque-Catalogo DYUP\Mercado Livre` (listar com recursive:true e fazer stage). O modelo do ML vence (a aba "extra info" tem a data); se venceu, pedir para baixar outro.
4. raw.json: `parse.py` na planilha mais nova da pasta ESTOQUE LINX (com `EAN_OUT=/mnt/project-files/catalogo/mercado-livre/eans.json`).
5. `python3 /mnt/project-files/catalogo/mercado-livre/preenche_ml.py <modelo.xlsx> raw.json <repo> /mnt/project-files/catalogo/mercado-livre/Anunciar-DYUP-tenis.xlsx escolhas.json`
6. Gravar no PC com device_commit_files em `...\Mercado Livre\Anunciar-DYUP-tenis.xlsx`.
7. `status/ml` → `{estado:"pronto", enviado:false, refs:[refs dos anúncios do resumo.json], texto:"N anúncios com X tamanhos e Y pares. Arquivo Anunciar-DYUP-tenis.xlsx na pasta Mercado Livre."}`; o que ficou de fora (resumo.json → fora) vai no texto e na resposta.
Toda atualização do catálogo também roda `python3 mercado-livre/mlbase.py <repo> raw.json mercado-livre/ml-info.json` antes do monta.py, para a lista da página ficar com o estoque do dia.
Anúncio em massa sempre cria anúncios novos: a planilha só leva os tênis com `incluir` e sem `anunciado`. O botão "Já enviei" do painel marca os `refs` do status como `anunciado:true` (e "Desfazer" tira). Preço/estoque dos já anunciados se mudam no próprio ML.
Cada planilha baixada do ML só pode ser enviada UMA vez (até tentativa que falha gasta o código): sempre preencher uma planilha nova. O preenche_ml.py escreve direto no XML do modelo (o ML recusa arquivo regravado pelo openpyxl). Nike é marca bloqueada no ML para produto novo (BLOQ em mlbase.py). Cada tamanho vira um anúncio de catálogo separado no ML.
Regras: gênero pela referência (Asics 1011=masc, 1012=fem; NB M/W); se não der, pela numeração em estoque (39 para cima masculino, abaixo de 39 feminino, regra da loja 02/12/2026); tamanhos dos dois lados ou infantil = a pessoa escolhe no painel. EAN só com dígito verificador válido. Preço = preço cheio do site + acréscimo % (arredonda para ,90). Frete grátis sempre (obrigatório acima de R$ 79). Por enquanto só a aba Tênis.

## Mercado Livre: estoque, preço e fotos dos anúncios (integração, em montagem desde 03/12/2026)
- A cada atualização do catálogo: `python3 /mnt/project-files/catalogo/mercado-livre/mldesejado.py <site> raw.json <saída>/ml-desejado.json <mlconfig.json>` e enviar ml-desejado.json para a pasta Mercado Livre do computador.
- No computador, `ml_sync.py` (Python puro) lê ml-desejado.json e ml-credenciais.json (app_id/secret que o Leonardo preenche; nunca pedir a chave no chat) e acerta estoque por SKU REF-tam, preço e fotos (url com ?v=hash; muda só quando a foto do site muda). `python ml_sync.py` simula; `aplicar` grava; log em ml-sync-log.json.
- Tamanhos novos com estoque que o anúncio não tem são só avisados (ainda não cria variação).

## Categorias do site (04/12/2026)
- Uma fila de quadrados com foto e o nome embaixo, setas para os lados (6 por vez no computador, 2 e meia no celular). Aprovado pelo Leonardo como solução provisória ("ainda não era isso, mas vamos deixar assim"); ele quer voltar ao assunto com exemplos.
- Foto = primeiro produto com foto da categoria; categoria sem nenhuma foto não aparece na fila (continua no menu). O template já lê `LAYOUT.cat_fotos` {grupo: caminho}, mas o build.py ainda não passa esse campo nem copia as fotos; falta isso e a tela no painel.
- Foto da categoria escolhida no painel (08/12/2026): Layout > Categorias tem um seletor por categoria; grava `cat_produtos` {grupo: pid} em layout/atual. O site usa a foto desse produto; se o produto sair do estoque ou estiver em "Automático", volta ao primeiro com foto.

## Parcelamento, Promoção e Novidade (08/12/2026)
- Parcela mínima R$ 69,90, até 10x sem juros (10x a partir de R$ 699). Está em `template.html` (PARC_MIN) e em `pedido.html`.
- Menu: o item "Encordoamento" virou "Promoção" (id `promocao`, link `#promocao`, lista os produtos com desconto do painel; some do menu se não houver nenhum).
- Produto em promoção não leva o selo "Novidade" nem entra em Novidades.

## Google Shopping e Instagram (desde 09/12/2026)
- O build roda `fonte/feed.py`, que grava `feed-google.xml` (um item por tamanho, só produtos com foto, EAN do Linx em g:gtin, preço cheio + sale_price nas promoções) e uma página por produto em `p/<pid>.html` (preço, tamanhos, botão de WhatsApp e dados estruturados). Endereço do arquivo: https://dyup.com.br/feed-google.xml, cadastrado no Google Merchant Center e no Gerenciador de Comércio da Meta pelo Leonardo. Gênero só vai quando o nome do produto diz (Fem/Masc).

## Linx com custo (desde 12/12/2026)
- O Leonardo passou a exportar ExportacaoRegistroInventario-custo-pdv.xls (Custo Icms Unit., Subtotal Custo, Preço Venda Unit, Subtotal, Marg.). parse.py acha "Preço Venda"/"Preço de Venda"; o custo NUNCA vai para site, feed ou ML.
- resumo.py grava também custo_loja, dif_loja (venda − custo) e margem_loja (Marg. do Linx) em resumo/atual; o painel mostra em "Início" (só o dono lê).

## SEO local (12/12/2026)
O build.py chama `fonte/seo.py` depois do feed.py: gera as páginas de busca local (loja-de-corrida-maringa, tenis-de-corrida-maringa, artigos-de-tenis-maringa, roupas-esportivas-maringa e marcas/<marca>.html), o sitemap.xml e o robots.txt, e põe os links dessas páginas no rodapé das páginas de produto. O título, a descrição, os dados da loja (SportingGoodsStore) e o texto "Loja de corrida e artigos esportivos em Maringá" ficam no template.html.
- Fotos com modelo (aprovado pelo Leonardo em 12/12/2026, shorts Lurk): quando o recorte do foto_roupa.py fica ruim, enquadrar a foto original em quadrado 1000×1000 centralizado no produto, mantendo o fundo, e mostrar prévia antes. Ref do Linx com tamanho no fim (SCF101-G): salvar a foto com uma dessas refs.
- Custo por produto no painel (12/12/2026): em toda atualização, `CUSTO_OUT=<scratch>/cus.json python3 parse.py linx.xls > raw.json` e `python3 /mnt/project-files/catalogo/painel/custos.py <scratch>/cus.json ../index.html DD/MM/AAAA > custos.json`, gravar com db_write_files em `custos/atual` (admin). Unidades por embalagem ficam em `embalagem/atual` {pid: n}, editadas pelo Leonardo no painel (Liquidz = caixa; meia Lurk Performance custo de caixa). Margem do painel = (preço praticado no site − custo ÷ embalagem) ÷ preço, só produtos do site. Custo e EAN nunca vão para o repositório nem para o site.

## Bolas (desde 13/12/2026)
- Grupo "Bolas" do Linx entra no site (parse.py GRUPOS, build.py categorias, template ICO e menu Acessórios, feed Tennis Balls). Nome: parse tira "|" e " - " (BOLA HEAD PRO - 3B |TUBO vira HEAD PRO 3B TUBO).
- Tubo de bola (e foto já em fundo branco, sem recorte): aparar o branco, ampliar até 80% do quadrado (tamanho padrão dos produtos) e trocar o branco pelo creme do site (248,247,242) por multiplicação; sem sombra (pedidos de 13/12/2026).
- Fotos com modelo (ex.: shorts Lurk): foto original inteira na altura do quadrado 1000x1000 e o fundo da própria foto estendido nas laterais (emenda suave de 40px); sem recorte (aprovado em 13/12/2026).
- Ajuste de foto pelo painel (13/12/2026): em Produtos > Fotos, o botão ⤢ grava `aj` {z, x, y} na foto do doc `produtos/{pid}` (fotos[]). Ao publicar produtos: para cada foto com aj, `python3 /mnt/project-files/catalogo/painel/ajusta.py /mnt/project-files/catalogo/fotos-padrao <arquivo.jpg> z x y` (guarda o original em fotos-padrao/orig e compõe com ajustes anteriores), olhar o resultado, build, push, mandar a foto para fotos-padrao do PC e tirar o `aj` do doc (a foto do site já tem o ajuste).
