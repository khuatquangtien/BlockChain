const fs = require("fs");
const path = require("path");
const { ethers, network } = require("hardhat");

/**
 * Triển khai toàn bộ hệ thống và (trên mạng local) tạo dữ liệu mẫu.
 *
 *   npx hardhat node                                        (terminal 1)
 *   npx hardhat run scripts/deploy.js --network localhost   (terminal 2)
 *
 * Vai trò các tài khoản Hardhat trong demo:
 *   #0 admin sàn (owner)          #1 ví nhận phí sàn (treasury)
 *   #2 người bán Việt Nam (VND)   #3 người bán Nhật Bản (JPY)   #6 người bán Pháp (EUR)
 *   #4 khách hàng Mỹ              #5 khách hàng Đức
 *
 * Trên Sepolia: đặt địa chỉ feed thật trong .env (FEED_USDC_USD, FEED_EUR_USD, ...).
 * Tiền tệ nào không có feed thật (ví dụ VND) sẽ dùng MockV3Aggregator.
 */

const b32 = ethers.encodeBytes32String;
const DAY = 24 * 60 * 60;
const IS_LOCAL = ["hardhat", "localhost"].includes(network.name);

// Tỉ giá khởi tạo cho feed giả lập (8 decimals, giống Chainlink)
const CURRENCIES = [
  { code: "USD", decimals: 2, mock: null, env: null },
  { code: "VND", decimals: 0, mock: 4_000n, env: "FEED_VND_USD", label: "VND / USD" }, // 25.000 VND = 1 USD
  { code: "EUR", decimals: 2, mock: 108_000_000n, env: "FEED_EUR_USD", label: "EUR / USD" },
  { code: "JPY", decimals: 0, mock: 670_000n, env: "FEED_JPY_USD", label: "JPY / USD" },
  { code: "GBP", decimals: 2, mock: 127_000_000n, env: "FEED_GBP_USD", label: "GBP / USD" },
];

async function deployMockFeed(answer, label) {
  const Feed = await ethers.getContractFactory("MockV3Aggregator");
  const feed = await Feed.deploy(8, answer, label);
  await feed.waitForDeployment();
  return feed.getAddress();
}

async function main() {
  const signers = await ethers.getSigners();
  const admin = signers[0];
  const treasury = IS_LOCAL ? signers[1] : admin;
  console.log(`Mạng: ${network.name}, admin: ${admin.address}`);

  // ---------- Oracle ----------
  const realStaleness = 26 * 60 * 60; // feed fiat của Chainlink cập nhật tối thiểu mỗi 24h
  const mockStaleness = 365 * DAY; // feed giả lập: không hết hạn trong lúc demo (kể cả khi tua thời gian)

  const feeds = {};
  let usdcFeed = process.env.FEED_USDC_USD;
  let usdcMock = false;
  if (IS_LOCAL || !usdcFeed) {
    usdcFeed = await deployMockFeed(100_000_000n, "USDC / USD");
    usdcMock = true;
  }
  feeds.USDC = { address: usdcFeed, mock: usdcMock };

  const Converter = await ethers.getContractFactory("PriceConverter");
  const converter = await Converter.deploy(6, usdcFeed, usdcMock ? mockStaleness : realStaleness);
  await converter.waitForDeployment();

  for (const c of CURRENCIES) {
    if (!c.mock) {
      await (await converter.setCurrency(b32(c.code), ethers.ZeroAddress, c.decimals, mockStaleness)).wait();
      continue;
    }
    let addr = IS_LOCAL ? null : process.env[c.env];
    const mock = !addr;
    if (mock) addr = await deployMockFeed(c.mock, c.label);
    await (await converter.setCurrency(b32(c.code), addr, c.decimals, mock ? mockStaleness : realStaleness)).wait();
    feeds[c.code] = { address: addr, mock };
  }

  // ---------- Stablecoin ----------
  let stablecoin = !IS_LOCAL && process.env.STABLECOIN_ADDRESS;
  let stablecoinMock = false;
  if (!stablecoin) {
    const Token = await ethers.getContractFactory("MockERC20");
    const token = await Token.deploy("Mock USD Coin", "mUSDC", 6);
    await token.waitForDeployment();
    stablecoin = await token.getAddress();
    stablecoinMock = true;
  }

  // ---------- Marketplace ----------
  const Market = await ethers.getContractFactory("Marketplace");
  const market = await Market.deploy(stablecoin, await converter.getAddress(), treasury.address, 150); // phí 1,5%
  await market.waitForDeployment();

  const { chainId } = await ethers.provider.getNetwork();
  const deployment = {
    network: network.name,
    chainId: Number(chainId),
    deployedAt: new Date().toISOString(),
    startBlock: await ethers.provider.getBlockNumber(),
    marketplace: await market.getAddress(),
    converter: await converter.getAddress(),
    stablecoin,
    stablecoinMock,
    tokenDecimals: 6,
    feeds,
    admin: admin.address,
    treasury: treasury.address,
  };

  if (IS_LOCAL) {
    deployment.roles = await seed({ signers, market, stablecoin });
  }

  const outDir = path.join(__dirname, "..", "deployments");
  fs.mkdirSync(outDir, { recursive: true });
  const outFile = path.join(outDir, `${network.name}.json`);
  fs.writeFileSync(outFile, JSON.stringify(deployment, null, 2));
  console.log(deployment);
  console.log(`Đã ghi ${outFile}`);
}

/** Dữ liệu mẫu cho demo local. */
async function seed({ signers, market, stablecoin }) {
  const [, , sellerVN, sellerJP, buyerUS, buyerDE, sellerFR] = signers;
  const token = await ethers.getContractAt("MockERC20", stablecoin);
  const marketAddr = await market.getAddress();
  const USDC = (n) => ethers.parseUnits(String(n), 6);

  for (const b of [buyerUS, buyerDE]) {
    await (await token.mint(b.address, USDC(10_000))).wait();
  }

  const shops = [
    {
      signer: sellerVN,
      name: "Làng nghề Việt",
      country: "VN",
      payout: "VND",
      products: [
        ["Bình gốm Bát Tràng men lam", "Bình gốm thủ công cao 30cm, vẽ tay men lam truyền thống.", "🏺", 2_500_000n, "VND", 20, false],
        ["Cà phê Robusta Đắk Lắk 1kg", "Rang mộc, xay theo yêu cầu. Giao quốc tế 5-7 ngày.", "☕", 350_000n, "VND", 100, false],
        ["Áo dài lụa tơ tằm", "Lụa Vạn Phúc, may đo theo số đo khách gửi.", "👘", 3_200_000n, "VND", 10, false],
        ["Ebook: Ẩm thực Việt Nam", "Sách điện tử 120 công thức, tải ngay sau khi thanh toán.", "📘", 199_000n, "VND", 999, true],
      ],
    },
    {
      signer: sellerJP,
      name: "Tokyo Craft",
      country: "JP",
      payout: "JPY",
      products: [
        ["Dao Santoku thép Damascus", "Dao bếp Nhật 67 lớp thép, lưỡi 18cm.", "🔪", 18_000n, "JPY", 15, false],
        ["Trà Matcha Uji 100g", "Matcha nghi lễ hạng A từ Kyoto.", "🍵", 3_500n, "JPY", 50, false],
        ["Khóa học tiếng Nhật N5 online", "Truy cập trọn đời, nhận mã kích hoạt ngay.", "🎓", 5_000n, "JPY", 999, true],
      ],
    },
    {
      signer: sellerFR,
      name: "Maison de Paris",
      country: "FR",
      payout: "EUR",
      products: [
        ["Rượu vang Bordeaux 2018", "Vang đỏ AOC Bordeaux, chai 750ml.", "🍷", 3_500n, "EUR", 30, false],
        ["Nước hoa Eau de Parfum 50ml", "Hương hoa nhài và gỗ đàn hương.", "🌸", 8_990n, "EUR", 12, false],
      ],
    },
  ];

  for (const shop of shops) {
    const m = market.connect(shop.signer);
    await (await m.registerSeller(shop.name, shop.country, b32(shop.payout))).wait();
    for (const [title, desc, img, price, cur, stock, instant] of shop.products) {
      await (await m.listProduct(title, desc, img, price, b32(cur), stock, instant)).wait();
    }
  }

  // Vài đơn hàng mẫu để dashboard có dữ liệu
  for (const b of [buyerUS, buyerDE]) {
    await (await token.connect(b).approve(marketAddr, ethers.MaxUint256)).wait();
  }
  const buy = async (buyer, productId, qty) => {
    const [, tokenAmount] = await market.quote(productId, qty);
    await (await market.connect(buyer).checkout(productId, qty, tokenAmount)).wait();
    return Number(await market.orderCount());
  };
  const o1 = await buy(buyerUS, 2, 2); // cà phê: giao + xác nhận -> hoàn tất
  await (await market.connect(sellerVN).markShipped(o1, "VNPOST EE123456789VN")).wait();
  await (await market.connect(buyerUS).confirmDelivery(o1)).wait();
  const o2 = await buy(buyerDE, 5, 1); // dao Santoku: đã giao, chờ xác nhận
  await (await market.connect(sellerJP).markShipped(o2, "JAPAN POST RR987654321JP")).wait();
  await buy(buyerUS, 1, 1); // bình gốm: chờ giao
  await buy(buyerDE, 4, 1); // ebook: thanh toán tức thời

  return {
    admin: signers[0].address,
    treasury: signers[1].address,
    sellerVN: sellerVN.address,
    sellerJP: sellerJP.address,
    sellerFR: sellerFR.address,
    buyerUS: buyerUS.address,
    buyerDE: buyerDE.address,
  };
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
