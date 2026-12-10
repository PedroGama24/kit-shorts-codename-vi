---
tags: [cvi, shorts, edicao]
---
# Padrão visual (padrão da indústria, desde 23/11)

← [[Comece aqui]]

Pedro (23/11): "todos os vídeos vão mudar para esse estilo de padrão". Referência: canal **Cloide** (GTA 6, shorts de 0,7–2 mi). O motor `tools/short_industria.py` já faz quase tudo isto; o trabalho é preencher o `config.py` direito.

## Formato
- 1080×1920, 60 fps. Gameplay em **~76 % da altura**, a mesma cena borrada atrás (faixas claras, sem escurecer).
- **Cenas de 3–5 s mostrando a ação inteira** (chega, entra, senta). Nada de corte de 1 s.
- Recorte de cada plano **centrado no PERSONAGEM** ("muitas vezes não aparece o personagem"): olhar a folha da fonte com grade antes de decidir o centro x.
- Plano mais forte no segundo ~1,7, ainda sob o gancho (seta vermelha quando houver detalhe).
- 50–65 s no padrão; os narrados aprovados ficaram em 66–75 s.

## Texto
- **Só no gancho**: 1–2 palavras por vez, Montserrat Black Italic ~100 px, branco com contorno preto e sombra; continuação em **amarelo→laranja** na linha de baixo ("SE ESCONDEU" → "SE ESCONDEU / NA DELEGACIA"). No máximo 2 amarelas no gancho. Palavra nova entra com um pulo.
- **Depois do gancho a tela fica limpa**: sem legenda, sem título, sem contador, sem número de item.

## Setas
- Vermelho sólido, corpo afinando, contorno preto, sombra. Só quando explica um detalhe.

## Cor
- Pedro (23/11): "o branco mais branco, o azul mais azul… nossas imagens são muito escuras". O motor mede cada cena e leva para brilho ~112, curva S, saturação ×1,15–1,5, vibrance e nitidez.
- Cena noturna: fixar `curva`/`sat` no plano (o automático estoura verde/vermelho): 7º item da tupla, ex. `dict(curva=.8, sat=1.2)`.

## Capa
- Quadro limpo com o personagem grande e de frente + 2 linhas no alto (branca / amarela), texto em y≈280 para não cortar na grade do canal.

## Insta/TikTok
- O mesmo vídeo + final de seguir (logo, pílula SEGUE, narração), com a música por baixo até o fim. Feito pelo `social` do motor (precisa dos assets do Pedro, ver [[Ferramentas e contas]]).
