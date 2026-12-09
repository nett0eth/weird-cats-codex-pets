# Airdrop 12-09: passo a passo para assinar (Rabby, Chrome Browser 1)

Lista final: 108 gatos para 24 carteiras (`resumo-por-carteira.csv`). 100 saem da reserva #29-128 em 4 envios de 25.
Os 8 restantes (0xd8ce 3, 0xe516 3, 0x0307 2) saem da 0x8d8bea (nett0eth), arquivo `remix-0x8d8bea-8.txt`: mesmos passos a-b-c, 3 assinaturas a mais (total 16). Os 28 canônicos (#1-28) não são tocados.
Coleção: `0x2e93dfa01ad019f84ba501f2f17d9a9ec3a9b248` (Robinhood Chain, chain id 4663).

## 0. Uma vez só: publicar o contrato de envio em lote (~1 assinatura)
1. Abra https://remix.ethereum.org, crie `WeirdCatsBatchAirdrop.sol` e cole o arquivo desta pasta.
2. Aba **Solidity compiler**: versão 0.8.20 ou mais nova, **Compile**.
3. Aba **Deploy & run**: Environment = **Injected Provider (Rabby)**. No Rabby, rede **Robinhood Chain**.
   Qualquer carteira sua pode publicar (ex.: 0xa129).
4. Contrato = `WeirdCatsBatchAirdrop` → **Deploy** → assine no Rabby. Copie o endereço que aparece em "Deployed Contracts" (= AIRDROP).

## 1. Para cada carteira de reserva (0xa129, 0xbc12, 0xcfc5, 0xf4bc): 3 assinaturas
Troque a conta no Rabby para a carteira da vez e recarregue o Remix.

a) **Liberar**: Contrato = `IWeirdCats`, campo **At Address** = endereço da coleção (acima) → At Address.
   Em `setApprovalForAll`: operator = AIRDROP, approved = `true` → transact → assine.
b) **Enviar**: Contrato = `WeirdCatsBatchAirdrop`, **At Address** = AIRDROP.
   Em `send`: cole `nft`, `to` e `ids` do arquivo `remix-<carteira>-25.txt` → transact → assine. São 25 gatos de uma vez.
c) **Tirar a liberação**: de volta no `IWeirdCats`, `setApprovalForAll(AIRDROP, false)` → assine.

| Carteira de reserva | Arquivo | Tokens |
|---|---|---|
| 0xa1292f83e6df0c6442f356319f383366250acff6 | remix-0xa1292f-25.txt | #29-53 |
| 0xbc12ed3e68744fb93f1c2769c1a814357f104bd2 | remix-0xbc12ed-25.txt | #54-78 |
| 0xcfc5b2ce15a3607a3b3fa58852acf9ad7ea6e2b5 | remix-0xcfc5b2-25.txt | #79-103 |
| 0xf4bc0e68b8c18129708034e44f71fb1613275346 | remix-0xf4bc0e-25.txt | #104-128 |

Total: 1 + 4×3 = **13 assinaturas**. Taxa de L2, centavos.

## Conferir
- Depois de cada `send`, no Remix `IWeirdCats.ownerOf(<um id do arquivo>)` deve dar o destino.
- Ou me avise na thread que eu confiro tudo pela OpenSea.

## Se o Remix/Rabby não conectar na Robinhood Chain
Plano B pela OpenSea: em cada carteira de reserva, Perfil → selecionar os gatos de UM destinatário → Transfer → colar o endereço → assinar.
Um envio por par (carteira de reserva, destinatário), uns 30 envios no total. Usar as linhas de `airdrop-detalhado.csv`.
