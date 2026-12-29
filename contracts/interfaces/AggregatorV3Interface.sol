// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

// Interface chuẩn của Chainlink Data Feeds (sao chép nguyên văn từ gói npm
// "@chainlink/contracts", file src/v0.8/shared/interfaces/AggregatorV3Interface.sol).
// Mọi Price Feed của Chainlink trên mainnet/testnet đều cài đặt interface này,
// nên PriceConverter dùng được trực tiếp với địa chỉ feed thật.
// solhint-disable-next-line interface-starts-with-i
interface AggregatorV3Interface {
  function decimals() external view returns (uint8);

  function description() external view returns (string memory);

  function version() external view returns (uint256);

  function getRoundData(
    uint80 _roundId
  ) external view returns (uint80 roundId, int256 answer, uint256 startedAt, uint256 updatedAt, uint80 answeredInRound);

  function latestRoundData()
    external
    view
    returns (uint80 roundId, int256 answer, uint256 startedAt, uint256 updatedAt, uint80 answeredInRound);
}
