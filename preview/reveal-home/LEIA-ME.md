# Home pós-reveal "They look back" (12/10)

Troca o hero do Crossing na home pela parede de gatos revelados que seguem o mouse.
O corredor de portas e o resto da home ficam iguais.

**Só subir depois do setBaseURI (reveal), com ok do Netto digitado na thread de deploy.**

1. Numa pasta nova no PC: `py baixar.py` (baixa do commit fixo e confere sha256).
2. Baixar a home ATUAL do site para `live/index.html` (cópia fresca, não backup antigo).
3. `py aplicar.py` (Makers escondido) ou `py aplicar.py --makers` (só depois do "liga os makers").
   Para se algo no index mudou (assert). Saída em `stage/public_html/`.
4. Backup do index.html do servidor como `index.bak-reveal-home.html`.
5. Subir para public_html/: `index.html`, `reveal-home.css`, `reveal-home.js`, `assets/reveal-home/wall.webp`.
   Não usar hosting_deploy (substitui o site inteiro). Sem hPanel: ver memória hostinger-upload-without-hpanel.
6. Conferir no celular e no PC: parede gira as cabeças, Find your cat (ex. 300) mostra o gato e os traits,
   botão Mint no menu, nenhum "2,022" ou contagem.

O que a página usa do servidor: `/reveal/metadata/N` e `/reveal/html/N.html` (já no ar).
Preço 0.0015 ETH está no texto do hero e no botão do menu: se mudar, trocar em reveal-section.html e aplicar.py.
Para voltar: repor `index.bak-reveal-home.html` como index.html.
