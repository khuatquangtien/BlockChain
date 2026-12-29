const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time, loadFixture } = require("@nomicfoundation/hardhat-network-helpers");

const b32 = (s) => ethers.encodeBytes32String(s);
const USDC = (n) => ethers.parseUnits(String(n), 6);
const DAY = 24 * 60 * 60;

// Trạng thái đơn hàng (khớp enum OrderStatus trong Marketplace.sol)
const S = { None: 0, Paid: 1, Shipped: 2, Completed: 3, Refunded: 4, Disputed: 5, Resolved: 6 };

async function deployFixture() {
  const [admin, treasury, seller, seller2, buyer, other] = await ethers.getSigners();

  const Feed = await ethers.getContractFactory("MockV3Aggregator");
  const usdcFeed = await Feed.deploy(8, 100_000_000n, "USDC / USD"); // 1.00
  const vndFeed = await Feed.deploy(8, 4_000n, "VND / USD"); // 1 VND = 0.00004 USD (25.000 VND/USD)
  const eurFeed = await Feed.deploy(8, 108_000_000n, "EUR / USD"); // 1.08
  const jpyFeed = await Feed.deploy(8, 670_000n, "JPY / USD"); // 0.0067

  const Converter = await ethers.getContractFactory("PriceConverter");
  const converter = await Converter.deploy(6, await usdcFeed.getAddress(), 3 * DAY);
  await converter.setCurrency(b32("USD"), ethers.ZeroAddress, 2, 3 * DAY);
  await converter.setCurrency(b32("VND"), await vndFeed.getAddress(), 0, 3 * DAY);
  await converter.setCurrency(b32("EUR"), await eurFeed.getAddress(), 2, 3 * DAY);
  await converter.setCurrency(b32("JPY"), await jpyFeed.getAddress(), 0, 3 * DAY);

  const Token = await ethers.getContractFactory("MockERC20");
  const usdc = await Token.deploy("Mock USD Coin", "mUSDC", 6);

  const Market = await ethers.getContractFactory("Marketplace");
  const market = await Market.deploy(await usdc.getAddress(), await converter.getAddress(), treasury.address, 150);

  await usdc.mint(buyer.address, USDC(100_000));
  await usdc.connect(buyer).approve(await market.getAddress(), ethers.MaxUint256);

  // Người bán Việt Nam niêm yết theo VND
  await market.connect(seller).registerSeller("Gốm Bát Tràng", "VN", b32("VND"));
  await market.connect(seller).listProduct("Bình gốm", "Men lam", "", 2_500_000n, b32("VND"), 10, false); // id 1
  await market.connect(seller).listProduct("Ebook", "PDF", "", 250_000n, b32("VND"), 100, true); // id 2 (hàng số)

  return { admin, treasury, seller, seller2, buyer, other, usdc, converter, market, usdcFeed, vndFeed, eurFeed, jpyFeed };
}

describe("PriceConverter", function () {
  it("quy đổi fiat sang stablecoin theo Chainlink", async function () {
    const { converter } = await loadFixture(deployFixture);
    expect(await converter.fiatToToken(b32("VND"), 2_500_000n)).to.equal(USDC(100)); // 2,5tr VND = 100 USDC
    expect(await converter.fiatToToken(b32("EUR"), 10_000n)).to.equal(USDC(108)); // 100,00 EUR
    expect(await converter.fiatToToken(b32("USD"), 1_999n)).to.equal(USDC("19.99"));
    expect(await converter.fiatToToken(b32("JPY"), 15_000n)).to.equal(USDC("100.5"));
  });

  it("tính đến trường hợp stablecoin lệch giá (depeg)", async function () {
    const { converter, usdcFeed } = await loadFixture(deployFixture);
    await usdcFeed.updateAnswer(98_000_000n); // USDC = 0.98 USD
    // 98 USD cần 100 USDC
    expect(await converter.fiatToToken(b32("USD"), 9_800n)).to.equal(USDC(100));
  });

  it("đổi chéo giữa hai tiền tệ fiat", async function () {
    const { converter } = await loadFixture(deployFixture);
    // 108 USD = 100 EUR
    expect(await converter.convertFiat(b32("USD"), b32("EUR"), 10_800n)).to.equal(10_000n);
    // 100 USD = 2.500.000 VND
    expect(await converter.convertFiat(b32("USD"), b32("VND"), 10_000n)).to.equal(2_500_000n);
  });

  it("từ chối giá quá cũ, giá âm và tiền tệ không hỗ trợ", async function () {
    const { converter, vndFeed } = await loadFixture(deployFixture);
    await expect(converter.fiatToToken(b32("GBP"), 100n)).to.be.revertedWithCustomError(converter, "UnsupportedCurrency");

    await vndFeed.updateAnswer(0);
    await expect(converter.fiatToToken(b32("VND"), 100n)).to.be.revertedWithCustomError(converter, "InvalidPrice");

    await vndFeed.updateAnswer(4_000n);
    await time.increase(4 * DAY);
    await expect(converter.fiatToToken(b32("VND"), 100n)).to.be.revertedWithCustomError(converter, "StalePrice");
  });

  it("chỉ owner được cấu hình tiền tệ; liệt kê tiền tệ đang bật", async function () {
    const { converter, other } = await loadFixture(deployFixture);
    await expect(converter.connect(other).setCurrency(b32("GBP"), other.address, 2, 100)).to.be.revertedWithCustomError(
      converter,
      "OwnableUnauthorizedAccount"
    );
    await converter.disableCurrency(b32("JPY"));
    const codes = (await converter.supportedCurrencies()).map(ethers.decodeBytes32String);
    expect(codes).to.deep.equal(["USD", "VND", "EUR"]);
  });
});

describe("Marketplace", function () {
  it("báo giá on-chain và mua hàng: tiền vào escrow", async function () {
    const { market, usdc, buyer, seller } = await loadFixture(deployFixture);
    const [fiat, token, fee] = await market.quote(1, 2);
    expect(fiat).to.equal(5_000_000n);
    expect(token).to.equal(USDC(200));
    expect(fee).to.equal(USDC(3)); // 1,5%

    await expect(market.connect(buyer).checkout(1, 2, token))
      .to.emit(market, "OrderPaid")
      .withArgs(1, 1, buyer.address, seller.address, 2, fiat, b32("VND"), token, 4_000n);

    expect(await usdc.balanceOf(await market.getAddress())).to.equal(USDC(200));
    const o = await market.getOrder(1);
    expect(o.status).to.equal(S.Paid);
    expect((await market.getProduct(1)).stock).to.equal(8);
  });

  it("chống trượt giá: tỉ giá tăng vượt mức khách chấp nhận thì giao dịch bị hủy", async function () {
    const { market, buyer, vndFeed } = await loadFixture(deployFixture);
    const [, token] = await market.quote(1, 1);
    await vndFeed.updateAnswer(4_400n); // VND tăng giá 10%
    await expect(market.connect(buyer).checkout(1, 1, token)).to.be.revertedWith("MP: SLIPPAGE");
  });

  it("luồng đầy đủ: giao hàng -> khách xác nhận -> người bán nhận tiền ngay, sàn nhận phí", async function () {
    const { market, usdc, buyer, seller, treasury } = await loadFixture(deployFixture);
    await market.connect(buyer).checkout(1, 1, USDC(100));
    await market.connect(seller).markShipped(1, "VNPOST-123");
    expect(await market.trackingInfo(1)).to.equal("VNPOST-123");

    await expect(market.connect(buyer).confirmDelivery(1))
      .to.emit(market, "OrderCompleted")
      .withArgs(1, seller.address, USDC("98.5"), USDC("1.5"));

    expect(await usdc.balanceOf(seller.address)).to.equal(USDC("98.5"));
    expect(await usdc.balanceOf(treasury.address)).to.equal(USDC("1.5"));
    expect((await market.getOrder(1)).status).to.equal(S.Completed);
    const s = await market.sellers(seller.address);
    expect(s.totalRevenue).to.equal(USDC("98.5"));
    expect(await market.totalFees()).to.equal(USDC("1.5"));
  });

  it("hàng số được thanh toán tức thời cho người bán", async function () {
    const { market, usdc, buyer, seller } = await loadFixture(deployFixture);
    await expect(market.connect(buyer).checkout(2, 1, USDC(10))).to.emit(market, "OrderCompleted");
    expect(await usdc.balanceOf(seller.address)).to.equal(USDC("9.85"));
    expect((await market.getOrder(1)).status).to.equal(S.Completed);
  });

  it("khách hủy đơn khi người bán không giao đúng hạn", async function () {
    const { market, usdc, buyer } = await loadFixture(deployFixture);
    await market.connect(buyer).checkout(1, 1, USDC(100));
    await expect(market.connect(buyer).cancelOrder(1)).to.be.revertedWith("MP: TOO_EARLY");
    await time.increase(8 * DAY);
    await expect(market.connect(buyer).cancelOrder(1)).to.emit(market, "OrderRefunded").withArgs(1, buyer.address, USDC(100));
    expect(await usdc.balanceOf(buyer.address)).to.equal(USDC(100_000));
    expect((await market.getProduct(1)).stock).to.equal(10); // hoàn lại kho
  });

  it("người bán tự nhận tiền khi khách không xác nhận sau thời hạn", async function () {
    const { market, usdc, buyer, seller } = await loadFixture(deployFixture);
    await market.connect(buyer).checkout(1, 1, USDC(100));
    await market.connect(seller).markShipped(1, "X");
    await expect(market.connect(seller).claimPayment(1)).to.be.revertedWith("MP: TOO_EARLY");
    await time.increase(15 * DAY);
    await market.connect(seller).claimPayment(1);
    expect(await usdc.balanceOf(seller.address)).to.equal(USDC("98.5"));
  });

  it("người bán chủ động hoàn tiền", async function () {
    const { market, usdc, buyer, seller } = await loadFixture(deployFixture);
    await market.connect(buyer).checkout(1, 1, USDC(100));
    await market.connect(seller).refundOrder(1);
    expect(await usdc.balanceOf(buyer.address)).to.equal(USDC(100_000));
    expect((await market.getOrder(1)).status).to.equal(S.Refunded);
  });

  it("khiếu nại và admin phân xử chia tiền", async function () {
    const { market, usdc, buyer, seller, treasury, other } = await loadFixture(deployFixture);
    await market.connect(buyer).checkout(1, 1, USDC(100));
    await market.connect(seller).markShipped(1, "X");
    await expect(market.connect(buyer).openDispute(1, "Hàng bị vỡ")).to.emit(market, "DisputeOpened");
    expect(await market.disputeReason(1)).to.equal("Hàng bị vỡ");
    await expect(market.connect(buyer).confirmDelivery(1)).to.be.revertedWith("MP: BAD_STATUS");
    await expect(market.connect(other).resolveDispute(1, 5000)).to.be.revertedWithCustomError(
      market,
      "OwnableUnauthorizedAccount"
    );

    // Hoàn 60% cho khách; 40% còn lại cho người bán, trừ 1,5% phí
    await expect(market.resolveDispute(1, 6000))
      .to.emit(market, "DisputeResolved")
      .withArgs(1, USDC(60), USDC("39.4"), USDC("0.6"));
    expect(await usdc.balanceOf(buyer.address)).to.equal(USDC(100_000 - 40));
    expect(await usdc.balanceOf(seller.address)).to.equal(USDC("39.4"));
    expect(await usdc.balanceOf(treasury.address)).to.equal(USDC("0.6"));
    expect(await usdc.balanceOf(await market.getAddress())).to.equal(0);
  });

  it("kiểm tra quyền và điều kiện", async function () {
    const { market, buyer, seller, other } = await loadFixture(deployFixture);
    await expect(market.connect(other).listProduct("A", "", "", 1, b32("VND"), 1, false)).to.be.revertedWith(
      "MP: NOT_ACTIVE_SELLER"
    );
    await expect(market.connect(other).registerSeller("Shop", "US", b32("GBP"))).to.be.revertedWith(
      "MP: UNSUPPORTED_CURRENCY"
    );
    await expect(market.connect(seller).checkout(1, 1, USDC(100))).to.be.revertedWith("MP: SELF_PURCHASE");
    await expect(market.connect(buyer).checkout(1, 11, USDC(10_000))).to.be.revertedWith("MP: OUT_OF_STOCK");

    await market.connect(buyer).checkout(1, 1, USDC(100));
    await expect(market.connect(other).markShipped(1, "X")).to.be.revertedWith("MP: NOT_SELLER_OF_ORDER");
    await expect(market.connect(other).confirmDelivery(1)).to.be.revertedWith("MP: NOT_BUYER");
    await expect(market.connect(other).updateProduct(1, 1, 1, true)).to.be.revertedWith("MP: NOT_PRODUCT_OWNER");
  });

  it("admin: phí, tạm dừng sàn, khóa người bán", async function () {
    const { market, buyer, seller, other } = await loadFixture(deployFixture);
    await expect(market.setFee(1001, other.address)).to.be.revertedWith("MP: FEE_TOO_HIGH");
    await market.setFee(200, other.address);
    const [, token, fee] = await market.quote(1, 1);
    expect(fee).to.equal((token * 200n) / 10_000n);

    await market.pause();
    await expect(market.connect(buyer).checkout(1, 1, token)).to.be.revertedWithCustomError(market, "EnforcedPause");
    await market.unpause();

    await market.setSellerActive(seller.address, false);
    await expect(market.connect(buyer).checkout(1, 1, token)).to.be.revertedWith("MP: SELLER_INACTIVE");
  });
});
