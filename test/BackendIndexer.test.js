const { expect } = require("chai");
const { ethers } = require("hardhat");
const { Indexer } = require("../backend/src/indexer");
const { MockOfframpProvider } = require("../backend/src/settlement");

const b32 = ethers.encodeBytes32String;
const USDC = (n) => ethers.parseUnits(String(n), 6);

/** Kiểm thử tích hợp: indexer backend đọc sự kiện thật từ Marketplace và gọi off-ramp. */
describe("Backend indexer (tích hợp)", function () {
  it("dựng lại sản phẩm, đơn hàng, timeline và chi trả off-ramp theo VND", async function () {
    const [admin, treasury, seller, buyer] = await ethers.getSigners();
    const Feed = await ethers.getContractFactory("MockV3Aggregator");
    const usdcFeed = await Feed.deploy(8, 100_000_000n, "USDC / USD");
    const vndFeed = await Feed.deploy(8, 4_000n, "VND / USD");
    const converter = await (await ethers.getContractFactory("PriceConverter")).deploy(6, await usdcFeed.getAddress(), 86400);
    await converter.setCurrency(b32("VND"), await vndFeed.getAddress(), 0, 86400);
    const usdc = await (await ethers.getContractFactory("MockERC20")).deploy("Mock USD Coin", "mUSDC", 6);
    const market = await (await ethers.getContractFactory("Marketplace")).deploy(
      await usdc.getAddress(), await converter.getAddress(), treasury.address, 150
    );

    await usdc.mint(buyer.address, USDC(1000));
    await usdc.connect(buyer).approve(await market.getAddress(), ethers.MaxUint256);
    await market.connect(seller).registerSeller("Shop VN", "VN", b32("VND"));
    await market.connect(seller).listProduct("Bình gốm", "", "🏺", 2_500_000n, b32("VND"), 5, false);
    await market.connect(buyer).checkout(1, 1, USDC(100));
    await market.connect(seller).markShipped(1, "VN123");
    await market.connect(buyer).confirmDelivery(1);

    const settlement = new MockOfframpProvider({
      quoteFiat: (cur, amount) => converter.tokenToFiat(b32(cur), amount),
    });
    const chain = { market, provider: ethers.provider, deployment: { startBlock: 0 } };
    const indexer = new Indexer({ chain, settlement, notifier: { notify: async () => {} }, confirmations: 1 });
    await indexer.poll();

    const [product] = indexer.listProducts();
    expect(product.title).to.equal("Bình gốm");
    expect(product.stock).to.equal(4);
    expect(product.sellerInfo.name).to.equal("Shop VN");

    const order = indexer.getOrder(1);
    expect(order.status).to.equal("Completed");
    expect(order.tracking).to.equal("VN123");
    expect(order.timeline.map((e) => e.type)).to.deep.equal(["OrderPaid", "OrderShipped", "OrderCompleted", "OfframpPayout"]);
    expect(indexer.listOrders({ buyer: buyer.address })).to.have.length(1);

    const [payout] = settlement.list();
    expect(payout.currency).to.equal("VND");
    expect(payout.tokenAmount).to.equal(USDC("98.5").toString());
    expect(payout.grossFiat).to.equal("2462500"); // 98,5 USDC x 25.000
  });
});
