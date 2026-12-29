const fs = require("fs");
const path = require("path");
const { ethers } = require("ethers");
const { loadConfig, loadDotEnv } = require("./config");
const { connect } = require("./contracts");
const { Indexer } = require("./indexer");
const { MockOfframpProvider } = require("./settlement");
const { WebhookNotifier } = require("./notifier");
const { AuthService } = require("./auth");
const { createApp } = require("./server");

/**
 * Khởi động backend: API + indexer sự kiện + off-ramp giả lập.
 * Tự kết nối lại khi file deployments thay đổi (sau khi deploy lại) nên không cần khởi động lại backend.
 */
async function start() {
  loadDotEnv();
  const config = loadConfig();
  const notifier = new WebhookNotifier(config.webhookUrl);
  let ctx = null;
  let loading = false;

  async function load() {
    if (loading) return;
    loading = true;
    try {
      const chain = connect(config);
      const code = await chain.provider.getCode(chain.deployment.marketplace);
      if (code === "0x") throw new Error(`Không có contract tại ${chain.deployment.marketplace}. Hardhat node đã khởi động lại? Hãy deploy lại.`);
      const settlement = new MockOfframpProvider({
        quoteFiat: (currency, amount) => chain.converter.tokenToFiat(ethers.encodeBytes32String(currency), amount),
      });
      const indexer = new Indexer({ chain, settlement, notifier, confirmations: config.confirmations });
      await indexer.poll();
      ctx = { chain, indexer, settlement };
      console.log(`[backend] Đã kết nối ${chain.deployment.network} (chainId ${chain.deployment.chainId}), marketplace ${chain.deployment.marketplace}`);
      console.log(`[backend] ${indexer.products.size} sản phẩm, ${indexer.orders.size} đơn hàng`);
    } catch (err) {
      ctx = null;
      console.error("[backend]", err.shortMessage || err.message);
    } finally {
      loading = false;
    }
  }

  await load();
  fs.watchFile(config.deploymentFile, { interval: 1000 }, () => {
    console.log("[backend] Phát hiện deploy mới, kết nối lại...");
    load();
  });

  setInterval(async () => {
    if (!ctx) return load();
    try {
      await ctx.indexer.poll();
    } catch (err) {
      console.error("[indexer]", err.shortMessage || err.message);
      ctx = null; // node có thể đã tắt/khởi động lại: thử kết nối lại vòng sau
    }
  }, config.pollIntervalMs);

  const auth = new AuthService({
    dataFile: path.join(config.root, "backend", "data", "users.json"),
    getCtx: () => ctx,
  });

  const app = createApp({ getCtx: () => ctx, config, auth });
  app.listen(config.port, () => console.log(`[backend] API tại http://localhost:${config.port}/api`));
}

if (require.main === module) {
  start().catch((err) => {
    console.error(err);
    process.exitCode = 1;
  });
}

module.exports = { start };
