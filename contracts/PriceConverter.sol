// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/math/Math.sol";
import "./interfaces/AggregatorV3Interface.sol";

/// @title PriceConverter
/// @notice Quy đổi tiền pháp định (VND, EUR, JPY...) sang stablecoin bằng Chainlink Price Feeds.
///
/// Mỗi tiền tệ gắn với một feed dạng "CUR / USD" (giá 1 đơn vị tiền tệ tính bằng USD).
/// Stablecoin gắn với feed "USDC / USD" để phản ánh trường hợp stablecoin lệch giá (depeg).
///
/// Công thức:  số token = số tiền fiat x giá(CUR/USD) / giá(USDC/USD)
///
/// USD là đơn vị gốc: nếu không gắn feed thì coi giá USD/USD = 1.
contract PriceConverter is Ownable {
    struct Currency {
        AggregatorV3Interface feed; // feed CUR/USD; address(0) chỉ được phép với USD
        uint8 decimals; // số chữ số thập phân của số tiền fiat (VND = 0, USD = 2, JPY = 0...)
        uint32 maxStaleness; // dữ liệu cũ hơn số giây này sẽ bị từ chối
        bool enabled;
    }

    bytes32 public constant USD = "USD";
    uint256 private constant WAD = 1e18;

    /// @notice Số chữ số thập phân của stablecoin (USDC = 6).
    uint8 public immutable tokenDecimals;

    AggregatorV3Interface public stablecoinFeed;
    uint32 public stablecoinMaxStaleness;

    mapping(bytes32 => Currency) public currencies;
    bytes32[] private _codes;

    event CurrencySet(bytes32 indexed code, address feed, uint8 decimals, uint32 maxStaleness);
    event CurrencyDisabled(bytes32 indexed code);
    event StablecoinFeedSet(address feed, uint32 maxStaleness);

    error UnsupportedCurrency(bytes32 code);
    error InvalidPrice(address feed);
    error StalePrice(address feed, uint256 updatedAt);

    constructor(uint8 _tokenDecimals, address _stablecoinFeed, uint32 _stablecoinMaxStaleness) Ownable(msg.sender) {
        tokenDecimals = _tokenDecimals;
        _setStablecoinFeed(_stablecoinFeed, _stablecoinMaxStaleness);
    }

    // ------------------------------------------------------------------
    // Quản trị
    // ------------------------------------------------------------------

    function setCurrency(bytes32 code, address feed, uint8 decimals, uint32 maxStaleness) external onlyOwner {
        require(code != bytes32(0), "PC: EMPTY_CODE");
        require(feed != address(0) || code == USD, "PC: FEED_REQUIRED");
        require(maxStaleness > 0, "PC: STALENESS");
        if (!_known(code)) _codes.push(code);
        currencies[code] = Currency(AggregatorV3Interface(feed), decimals, maxStaleness, true);
        emit CurrencySet(code, feed, decimals, maxStaleness);
    }

    function disableCurrency(bytes32 code) external onlyOwner {
        currencies[code].enabled = false;
        emit CurrencyDisabled(code);
    }

    function setStablecoinFeed(address feed, uint32 maxStaleness) external onlyOwner {
        _setStablecoinFeed(feed, maxStaleness);
    }

    // ------------------------------------------------------------------
    // Đọc giá
    // ------------------------------------------------------------------

    function isSupported(bytes32 code) public view returns (bool) {
        return currencies[code].enabled;
    }

    function supportedCurrencies() external view returns (bytes32[] memory codes) {
        uint256 n;
        for (uint256 i = 0; i < _codes.length; i++) if (currencies[_codes[i]].enabled) n++;
        codes = new bytes32[](n);
        uint256 j;
        for (uint256 i = 0; i < _codes.length; i++) if (currencies[_codes[i]].enabled) codes[j++] = _codes[i];
    }

    /// @notice Giá 1 đơn vị tiền tệ tính bằng USD, kèm số decimals của feed và thời điểm cập nhật.
    function getUsdPrice(bytes32 code) public view returns (uint256 price, uint8 feedDecimals, uint256 updatedAt) {
        Currency memory c = currencies[code];
        if (!c.enabled) revert UnsupportedCurrency(code);
        if (address(c.feed) == address(0)) return (1, 0, block.timestamp); // USD/USD = 1
        return _read(c.feed, c.maxStaleness);
    }

    /// @notice Giá 1 stablecoin tính bằng USD (thường ~1.00).
    function getStablecoinPrice() public view returns (uint256 price, uint8 feedDecimals, uint256 updatedAt) {
        if (address(stablecoinFeed) == address(0)) return (1, 0, block.timestamp);
        return _read(stablecoinFeed, stablecoinMaxStaleness);
    }

    // ------------------------------------------------------------------
    // Quy đổi
    // ------------------------------------------------------------------

    /// @notice Đổi số tiền fiat (theo decimals của tiền tệ đó) sang USD với 18 chữ số thập phân.
    function toUsdWad(bytes32 code, uint256 amount) public view returns (uint256) {
        (uint256 price, uint8 feedDec, ) = getUsdPrice(code);
        uint8 dec = currencies[code].decimals;
        return Math.mulDiv(amount * price, WAD, 10 ** (uint256(dec) + feedDec));
    }

    /// @notice Đổi USD (18 decimals) sang số tiền của tiền tệ `code`.
    function fromUsdWad(bytes32 code, uint256 usdWad) public view returns (uint256) {
        (uint256 price, uint8 feedDec, ) = getUsdPrice(code);
        uint8 dec = currencies[code].decimals;
        return Math.mulDiv(usdWad, 10 ** (uint256(dec) + feedDec), price * WAD);
    }

    /// @notice Số stablecoin (đơn vị nhỏ nhất) cần trả cho `amount` tiền tệ `code`. Làm tròn lên
    ///         để người bán không bao giờ nhận thiếu.
    function fiatToToken(bytes32 code, uint256 amount) public view returns (uint256) {
        uint256 usdWad = toUsdWad(code, amount);
        (uint256 sp, uint8 sd, ) = getStablecoinPrice();
        return Math.mulDiv(usdWad, 10 ** (uint256(sd) + tokenDecimals), sp * WAD, Math.Rounding.Ceil);
    }

    /// @notice Giá trị của `tokenAmount` stablecoin quy ra tiền tệ `code` (dùng cho off-ramp, báo cáo).
    function tokenToFiat(bytes32 code, uint256 tokenAmount) public view returns (uint256) {
        (uint256 sp, uint8 sd, ) = getStablecoinPrice();
        uint256 usdWad = Math.mulDiv(tokenAmount * sp, WAD, 10 ** (uint256(sd) + tokenDecimals));
        return fromUsdWad(code, usdWad);
    }

    /// @notice Đổi trực tiếp giữa hai tiền tệ fiat qua USD (dùng để hiển thị giá cho khách).
    function convertFiat(bytes32 from, bytes32 to, uint256 amount) external view returns (uint256) {
        return fromUsdWad(to, toUsdWad(from, amount));
    }

    // ------------------------------------------------------------------
    // Nội bộ
    // ------------------------------------------------------------------

    function _read(AggregatorV3Interface feed, uint32 maxStaleness)
        internal
        view
        returns (uint256 price, uint8 feedDecimals, uint256 updatedAt)
    {
        (uint80 roundId, int256 answer, , uint256 _updatedAt, uint80 answeredInRound) = feed.latestRoundData();
        if (answer <= 0 || answeredInRound < roundId) revert InvalidPrice(address(feed));
        if (_updatedAt == 0 || block.timestamp - _updatedAt > maxStaleness) revert StalePrice(address(feed), _updatedAt);
        return (uint256(answer), feed.decimals(), _updatedAt);
    }

    function _setStablecoinFeed(address feed, uint32 maxStaleness) internal {
        require(feed == address(0) || maxStaleness > 0, "PC: STALENESS");
        stablecoinFeed = AggregatorV3Interface(feed);
        stablecoinMaxStaleness = maxStaleness;
        emit StablecoinFeedSet(feed, maxStaleness);
    }

    function _known(bytes32 code) internal view returns (bool) {
        for (uint256 i = 0; i < _codes.length; i++) if (_codes[i] == code) return true;
        return false;
    }
}
