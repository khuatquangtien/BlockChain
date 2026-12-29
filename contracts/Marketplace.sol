// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Pausable.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "./PriceConverter.sol";

/// @title Marketplace - sàn thương mại điện tử xuyên biên giới thanh toán bằng stablecoin
/// @notice
///  - Người bán niêm yết giá theo tiền tệ của mình (VND, JPY, EUR...).
///  - Khi khách mua, hợp đồng đọc tỉ giá Chainlink qua PriceConverter và tính số stablecoin cần trả.
///  - Tiền được giữ trong hợp đồng (escrow) cho tới khi khách xác nhận đã nhận hàng,
///    sau đó chuyển ngay cho người bán (trừ phí sàn). Hàng số (digital) được thanh toán tức thời.
///  - Có hoàn tiền, hủy đơn khi người bán không giao, khiếu nại và admin phân xử.
contract Marketplace is Ownable, Pausable, ReentrancyGuard {
    using SafeERC20 for IERC20;

    // ------------------------------------------------------------------
    // Kiểu dữ liệu
    // ------------------------------------------------------------------

    enum OrderStatus {
        None,
        Paid, // tiền đã vào escrow, chờ người bán giao hàng
        Shipped, // người bán đã giao, chờ khách xác nhận
        Completed, // tiền đã chuyển cho người bán
        Refunded, // tiền đã hoàn cho khách
        Disputed, // khách khiếu nại, chờ admin phân xử
        Resolved // admin đã phân xử
    }

    struct Seller {
        string name;
        string country;
        bytes32 payoutCurrency; // tiền tệ người bán muốn nhận khi off-ramp
        bool registered;
        bool active;
        uint256 totalRevenue; // tổng stablecoin đã nhận (sau phí)
        uint256 completedOrders;
    }

    struct Product {
        uint256 id;
        address seller;
        string title;
        string description;
        string imageUrl;
        uint256 price; // theo decimals của `currency` trong PriceConverter
        bytes32 currency;
        uint256 stock;
        bool instant; // hàng số: giải ngân ngay khi thanh toán
        bool active;
    }

    struct Order {
        uint256 id;
        uint256 productId;
        address buyer;
        address seller;
        uint256 quantity;
        uint256 fiatAmount; // tổng tiền theo tiền tệ niêm yết
        bytes32 currency;
        uint256 tokenAmount; // số stablecoin khách đã trả
        uint256 fee; // phí sàn tính tại thời điểm mua
        uint256 usdRate; // tỉ giá CUR/USD từ Chainlink lúc mua (để đối soát)
        uint8 usdRateDecimals;
        uint64 createdAt;
        uint64 shippedAt;
        OrderStatus status;
    }

    // ------------------------------------------------------------------
    // Trạng thái
    // ------------------------------------------------------------------

    uint16 public constant MAX_FEE_BPS = 1000; // tối đa 10%

    IERC20 public immutable stablecoin;
    PriceConverter public converter;

    address public feeRecipient;
    uint16 public feeBps;
    uint64 public shippingWindow = 7 days; // người bán phải giao trong thời gian này
    uint64 public confirmWindow = 14 days; // quá hạn này người bán được tự nhận tiền

    mapping(address => Seller) public sellers;
    address[] private _sellerList;

    mapping(uint256 => Product) private _products;
    uint256 public productCount;

    mapping(uint256 => Order) private _orders;
    uint256 public orderCount;

    mapping(uint256 => string) public trackingInfo;
    mapping(uint256 => string) public disputeReason;

    uint256 public totalVolume; // tổng stablecoin đã thanh toán qua sàn
    uint256 public totalFees;

    // ------------------------------------------------------------------
    // Sự kiện
    // ------------------------------------------------------------------

    event SellerRegistered(address indexed seller, string name, string country, bytes32 payoutCurrency);
    event SellerStatusChanged(address indexed seller, bool active);
    event ProductListed(uint256 indexed productId, address indexed seller, uint256 price, bytes32 currency, uint256 stock);
    event ProductUpdated(uint256 indexed productId, uint256 price, uint256 stock, bool active);
    event OrderPaid(
        uint256 indexed orderId,
        uint256 indexed productId,
        address indexed buyer,
        address seller,
        uint256 quantity,
        uint256 fiatAmount,
        bytes32 currency,
        uint256 tokenAmount,
        uint256 usdRate
    );
    event OrderShipped(uint256 indexed orderId, string tracking);
    event OrderCompleted(uint256 indexed orderId, address indexed seller, uint256 sellerAmount, uint256 fee);
    event OrderRefunded(uint256 indexed orderId, address indexed buyer, uint256 amount);
    event DisputeOpened(uint256 indexed orderId, address indexed buyer, string reason);
    event DisputeResolved(uint256 indexed orderId, uint256 buyerRefund, uint256 sellerAmount, uint256 fee);
    event FeeUpdated(uint16 feeBps, address feeRecipient);
    event WindowsUpdated(uint64 shippingWindow, uint64 confirmWindow);
    event ConverterUpdated(address converter);

    // ------------------------------------------------------------------
    // Khởi tạo
    // ------------------------------------------------------------------

    constructor(address _stablecoin, address _converter, address _feeRecipient, uint16 _feeBps) Ownable(msg.sender) {
        require(_stablecoin != address(0) && _converter != address(0), "MP: ZERO_ADDR");
        require(_feeRecipient != address(0), "MP: ZERO_FEE_RECIPIENT");
        require(_feeBps <= MAX_FEE_BPS, "MP: FEE_TOO_HIGH");
        stablecoin = IERC20(_stablecoin);
        converter = PriceConverter(_converter);
        feeRecipient = _feeRecipient;
        feeBps = _feeBps;
    }

    // ------------------------------------------------------------------
    // Người bán
    // ------------------------------------------------------------------

    function registerSeller(string calldata name, string calldata country, bytes32 payoutCurrency) external {
        require(!sellers[msg.sender].registered, "MP: ALREADY_SELLER");
        require(bytes(name).length > 0, "MP: EMPTY_NAME");
        require(converter.isSupported(payoutCurrency), "MP: UNSUPPORTED_CURRENCY");
        sellers[msg.sender] = Seller(name, country, payoutCurrency, true, true, 0, 0);
        _sellerList.push(msg.sender);
        emit SellerRegistered(msg.sender, name, country, payoutCurrency);
    }

    function updateSeller(string calldata name, string calldata country, bytes32 payoutCurrency) external {
        Seller storage s = sellers[msg.sender];
        require(s.registered, "MP: NOT_SELLER");
        require(converter.isSupported(payoutCurrency), "MP: UNSUPPORTED_CURRENCY");
        s.name = name;
        s.country = country;
        s.payoutCurrency = payoutCurrency;
        emit SellerRegistered(msg.sender, name, country, payoutCurrency);
    }

    function listProduct(
        string calldata title,
        string calldata description,
        string calldata imageUrl,
        uint256 price,
        bytes32 currency,
        uint256 stock,
        bool instant
    ) external whenNotPaused returns (uint256 productId) {
        Seller storage s = sellers[msg.sender];
        require(s.registered && s.active, "MP: NOT_ACTIVE_SELLER");
        require(bytes(title).length > 0 && price > 0, "MP: INVALID_PRODUCT");
        require(converter.isSupported(currency), "MP: UNSUPPORTED_CURRENCY");

        productId = ++productCount;
        _products[productId] = Product(productId, msg.sender, title, description, imageUrl, price, currency, stock, instant, true);
        emit ProductListed(productId, msg.sender, price, currency, stock);
    }

    function updateProduct(uint256 productId, uint256 price, uint256 stock, bool active) external {
        Product storage p = _products[productId];
        require(p.seller == msg.sender, "MP: NOT_PRODUCT_OWNER");
        require(price > 0, "MP: INVALID_PRICE");
        p.price = price;
        p.stock = stock;
        p.active = active;
        emit ProductUpdated(productId, price, stock, active);
    }

    // ------------------------------------------------------------------
    // Mua hàng
    // ------------------------------------------------------------------

    /// @notice Báo giá on-chain: tổng tiền fiat, số stablecoin phải trả và phí sàn.
    function quote(uint256 productId, uint256 quantity)
        public
        view
        returns (uint256 fiatAmount, uint256 tokenAmount, uint256 fee)
    {
        Product storage p = _products[productId];
        require(p.id != 0, "MP: NO_PRODUCT");
        fiatAmount = p.price * quantity;
        tokenAmount = converter.fiatToToken(p.currency, fiatAmount);
        fee = (tokenAmount * feeBps) / 10_000;
    }

    /// @notice Mua hàng. Khách phải approve stablecoin cho hợp đồng trước.
    /// @param maxTokenAmount số stablecoin tối đa khách chấp nhận trả (chống trượt giá khi tỉ giá đổi).
    function checkout(uint256 productId, uint256 quantity, uint256 maxTokenAmount)
        external
        whenNotPaused
        nonReentrant
        returns (uint256 orderId)
    {
        Product storage p = _products[productId];
        require(p.id != 0 && p.active, "MP: PRODUCT_UNAVAILABLE");
        require(sellers[p.seller].active, "MP: SELLER_INACTIVE");
        require(quantity > 0 && p.stock >= quantity, "MP: OUT_OF_STOCK");
        require(msg.sender != p.seller, "MP: SELF_PURCHASE");

        (uint256 fiatAmount, uint256 tokenAmount, uint256 fee) = quote(productId, quantity);
        require(tokenAmount > 0, "MP: ZERO_AMOUNT");
        require(tokenAmount <= maxTokenAmount, "MP: SLIPPAGE");
        (uint256 rate, uint8 rateDec, ) = converter.getUsdPrice(p.currency);

        p.stock -= quantity;
        orderId = ++orderCount;
        _orders[orderId] = Order({
            id: orderId,
            productId: productId,
            buyer: msg.sender,
            seller: p.seller,
            quantity: quantity,
            fiatAmount: fiatAmount,
            currency: p.currency,
            tokenAmount: tokenAmount,
            fee: fee,
            usdRate: rate,
            usdRateDecimals: rateDec,
            createdAt: uint64(block.timestamp),
            shippedAt: 0,
            status: OrderStatus.Paid
        });
        totalVolume += tokenAmount;

        stablecoin.safeTransferFrom(msg.sender, address(this), tokenAmount);
        emit OrderPaid(orderId, productId, msg.sender, p.seller, quantity, fiatAmount, p.currency, tokenAmount, rate);

        // Hàng số: thanh toán tức thời cho người bán.
        if (p.instant) _release(_orders[orderId]);
    }

    // ------------------------------------------------------------------
    // Vòng đời đơn hàng
    // ------------------------------------------------------------------

    function markShipped(uint256 orderId, string calldata tracking) external {
        Order storage o = _orders[orderId];
        require(o.seller == msg.sender, "MP: NOT_SELLER_OF_ORDER");
        require(o.status == OrderStatus.Paid, "MP: BAD_STATUS");
        o.status = OrderStatus.Shipped;
        o.shippedAt = uint64(block.timestamp);
        trackingInfo[orderId] = tracking;
        emit OrderShipped(orderId, tracking);
    }

    /// @notice Khách xác nhận đã nhận hàng -> giải ngân cho người bán.
    function confirmDelivery(uint256 orderId) external nonReentrant {
        Order storage o = _orders[orderId];
        require(o.buyer == msg.sender, "MP: NOT_BUYER");
        require(o.status == OrderStatus.Shipped || o.status == OrderStatus.Paid, "MP: BAD_STATUS");
        _release(o);
    }

    /// @notice Khách không xác nhận sau `confirmWindow` kể từ khi giao: người bán tự nhận tiền.
    function claimPayment(uint256 orderId) external nonReentrant {
        Order storage o = _orders[orderId];
        require(o.seller == msg.sender, "MP: NOT_SELLER_OF_ORDER");
        require(o.status == OrderStatus.Shipped, "MP: BAD_STATUS");
        require(block.timestamp > o.shippedAt + confirmWindow, "MP: TOO_EARLY");
        _release(o);
    }

    /// @notice Người bán không giao hàng sau `shippingWindow`: khách hủy và nhận lại tiền.
    function cancelOrder(uint256 orderId) external nonReentrant {
        Order storage o = _orders[orderId];
        require(o.buyer == msg.sender, "MP: NOT_BUYER");
        require(o.status == OrderStatus.Paid, "MP: BAD_STATUS");
        require(block.timestamp > o.createdAt + shippingWindow, "MP: TOO_EARLY");
        _refund(o, true);
    }

    /// @notice Người bán chủ động hoàn tiền (hết hàng, khách đổi ý...).
    function refundOrder(uint256 orderId) external nonReentrant {
        Order storage o = _orders[orderId];
        require(o.seller == msg.sender, "MP: NOT_SELLER_OF_ORDER");
        require(
            o.status == OrderStatus.Paid || o.status == OrderStatus.Shipped || o.status == OrderStatus.Disputed,
            "MP: BAD_STATUS"
        );
        _refund(o, o.status == OrderStatus.Paid);
    }

    function openDispute(uint256 orderId, string calldata reason) external {
        Order storage o = _orders[orderId];
        require(o.buyer == msg.sender, "MP: NOT_BUYER");
        require(o.status == OrderStatus.Paid || o.status == OrderStatus.Shipped, "MP: BAD_STATUS");
        o.status = OrderStatus.Disputed;
        disputeReason[orderId] = reason;
        emit DisputeOpened(orderId, msg.sender, reason);
    }

    /// @notice Admin phân xử: hoàn `refundBps`/10000 cho khách, phần còn lại cho người bán (trừ phí theo tỉ lệ).
    function resolveDispute(uint256 orderId, uint16 refundBps) external onlyOwner nonReentrant {
        Order storage o = _orders[orderId];
        require(o.status == OrderStatus.Disputed, "MP: NOT_DISPUTED");
        require(refundBps <= 10_000, "MP: BAD_BPS");

        uint256 buyerRefund = (o.tokenAmount * refundBps) / 10_000;
        uint256 sellerGross = o.tokenAmount - buyerRefund;
        uint256 fee = (sellerGross * feeBps) / 10_000;
        uint256 sellerAmount = sellerGross - fee;

        o.status = OrderStatus.Resolved;
        o.fee = fee;
        if (sellerAmount > 0) {
            Seller storage s = sellers[o.seller];
            s.totalRevenue += sellerAmount;
            s.completedOrders += 1;
        }
        totalFees += fee;

        if (buyerRefund > 0) stablecoin.safeTransfer(o.buyer, buyerRefund);
        if (sellerAmount > 0) stablecoin.safeTransfer(o.seller, sellerAmount);
        if (fee > 0) stablecoin.safeTransfer(feeRecipient, fee);
        emit DisputeResolved(orderId, buyerRefund, sellerAmount, fee);
    }

    // ------------------------------------------------------------------
    // Quản trị
    // ------------------------------------------------------------------

    function setFee(uint16 _feeBps, address _feeRecipient) external onlyOwner {
        require(_feeBps <= MAX_FEE_BPS, "MP: FEE_TOO_HIGH");
        require(_feeRecipient != address(0), "MP: ZERO_FEE_RECIPIENT");
        feeBps = _feeBps;
        feeRecipient = _feeRecipient;
        emit FeeUpdated(_feeBps, _feeRecipient);
    }

    function setWindows(uint64 _shippingWindow, uint64 _confirmWindow) external onlyOwner {
        require(_shippingWindow > 0 && _confirmWindow > 0, "MP: BAD_WINDOW");
        shippingWindow = _shippingWindow;
        confirmWindow = _confirmWindow;
        emit WindowsUpdated(_shippingWindow, _confirmWindow);
    }

    function setConverter(address _converter) external onlyOwner {
        require(_converter != address(0), "MP: ZERO_ADDR");
        converter = PriceConverter(_converter);
        emit ConverterUpdated(_converter);
    }

    function setSellerActive(address seller, bool active) external onlyOwner {
        require(sellers[seller].registered, "MP: NOT_SELLER");
        sellers[seller].active = active;
        emit SellerStatusChanged(seller, active);
    }

    function pause() external onlyOwner {
        _pause();
    }

    function unpause() external onlyOwner {
        _unpause();
    }

    // ------------------------------------------------------------------
    // Truy vấn
    // ------------------------------------------------------------------

    function getProduct(uint256 productId) external view returns (Product memory) {
        return _products[productId];
    }

    function getOrder(uint256 orderId) external view returns (Order memory) {
        return _orders[orderId];
    }

    function getSellers() external view returns (address[] memory) {
        return _sellerList;
    }

    // ------------------------------------------------------------------
    // Nội bộ
    // ------------------------------------------------------------------

    function _release(Order storage o) internal {
        uint256 fee = o.fee;
        uint256 sellerAmount = o.tokenAmount - fee;
        o.status = OrderStatus.Completed;

        Seller storage s = sellers[o.seller];
        s.totalRevenue += sellerAmount;
        s.completedOrders += 1;
        totalFees += fee;

        stablecoin.safeTransfer(o.seller, sellerAmount);
        if (fee > 0) stablecoin.safeTransfer(feeRecipient, fee);
        emit OrderCompleted(o.id, o.seller, sellerAmount, fee);
    }

    function _refund(Order storage o, bool restock) internal {
        o.status = OrderStatus.Refunded;
        o.fee = 0;
        if (restock) _products[o.productId].stock += o.quantity;
        stablecoin.safeTransfer(o.buyer, o.tokenAmount);
        emit OrderRefunded(o.id, o.buyer, o.tokenAmount);
    }
}
