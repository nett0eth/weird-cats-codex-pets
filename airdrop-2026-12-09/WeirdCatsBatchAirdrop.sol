// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// Interface da coleção Weird Cats, só para o Remix (At Address) liberar/tirar a aprovação e conferir donos.
interface IWeirdCats {
    function setApprovalForAll(address operator, bool approved) external;
    function isApprovedForAll(address owner, address operator) external view returns (bool);
    function ownerOf(uint256 tokenId) external view returns (address);
}

// Envia vários NFTs de uma vez a partir da carteira de quem assina (msg.sender).
// Só move NFTs de quem chama; ninguém mais consegue usar a aprovação.
contract WeirdCatsBatchAirdrop {
    function send(address nft, address[] calldata to, uint256[] calldata ids) external {
        require(to.length == ids.length, "len");
        for (uint256 i = 0; i < ids.length; i++) {
            IWeirdCats_transfer(nft).transferFrom(msg.sender, to[i], ids[i]);
        }
    }
}

interface IWeirdCats_transfer {
    function transferFrom(address from, address to, uint256 tokenId) external;
}
