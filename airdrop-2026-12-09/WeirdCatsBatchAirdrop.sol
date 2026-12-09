// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IERC721 {
    function transferFrom(address from, address to, uint256 tokenId) external;
}

/// Envia varios NFTs de uma vez a partir da carteira de quem chama.
/// Antes: na colecao, a carteira de reserva chama setApprovalForAll(este contrato, true).
/// Depois: chama send(colecao, [destinos], [tokenIds]) e, ao final, setApprovalForAll(este contrato, false).
/// So move NFTs de quem assina (msg.sender); ninguem mais consegue usar a aprovacao.
contract WeirdCatsBatchAirdrop {
    function send(address nft, address[] calldata to, uint256[] calldata ids) external {
        require(to.length == ids.length, "len");
        for (uint256 i = 0; i < ids.length; i++) {
            IERC721(nft).transferFrom(msg.sender, to[i], ids[i]);
        }
    }
}
