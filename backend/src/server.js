const fs = require("fs");
const path = require("path");
const express = require("express");
const { ethers } = require("ethers");
const { b32ToStr, jsonSafe } = require("./mappers");

/**
 * API REST cho frontend.
 * @param {() => {chain, indexer, settlement}} getCtx  trả về ngữ cảnh hiện tại (đổi khi deploy lại)
 */
function createApp({ getCtx, config, auth }) {
  const app = express();
  app.use(express.json());
  app.use((req, res, next) => {
    res.set("Access-Control-Allow-Origin", "*");
    res.set("Access-Control-Allow-Headers", "Content-Type, Authorization");
    res.set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
    if (req.method === "OPTIONS") return res.sendStatus(204);
    next();
  });

  const requireAuth = (req) => {
    if (!auth) throw Object.assign(new Error("Dịch vụ xác thực chưa khởi tạo."), { status: 503 });
    const header = req.headers.authorization || "";
    const token = header.startsWith("Bearer ") ? header.slice(7).trim() : null;
    const user = auth.verifyToken(token);
    if (!user) throw Object.assign(new Error("Phiên đăng nhập không hợp lệ hoặc đã hết hạn."), { status: 401 });
    return user;
  };

  const ctx = () => {
    const c = getCtx();
    if (!c) {
      const err = new Error("Chưa kết nối blockchain. Kiểm tra hardhat node và file deployments.");
      err.status = 503;
      throw err;
    }
    return c;
  };
  const wrap = (fn) => async (req, res) => {
    try {
      res.json(jsonSafe(await fn(req, res)));
    } catch (err) {
      res.status(err.status || 500).json({ error: err.shortMessage || err.message });
    }
  };

  async function currencies(converter) {
    const codes = await converter.supportedCurrencies();
    return Promise.all(
      codes.map(async (raw) => {
        const c = await converter.currencies(raw);
        return { code: b32ToStr(raw), decimals: Number(c.decimals), feed: c.feed };
      })
    );
  }

  app.get("/api/health", wrap(async () => {
    const { indexer } = ctx();
    return { ok: true, ready: indexer.ready, latestBlock: indexer.latestBlock };
  }));

  // ---------- Xác thực & Phân quyền ----------
  app.post("/api/auth/register", wrap(async (req) => {
    if (!auth) throw Object.assign(new Error("Dịch vụ xác thực chưa khởi tạo."), { status: 503 });
    return auth.register(req.body || {});
  }));

  app.post("/api/auth/login", wrap(async (req) => {
    if (!auth) throw Object.assign(new Error("Dịch vụ xác thực chưa khởi tạo."), { status: 503 });
    return auth.login(req.body || {});
  }));

  app.get("/api/auth/me", wrap(async (req) => {
    const user = requireAuth(req);
    return { user: auth.sanitizeUser(user, true) };
  }));

  app.post("/api/auth/upgrade-seller", wrap(async (req) => {
    const user = requireAuth(req);
    return auth.upgradeToSeller(user, req.body || {});
  }));

  app.get("/api/config", wrap(async () => {
    const { chain } = ctx();
    const d = chain.deployment;
    return {
      network: d.network,
      chainId: d.chainId,
      isLocal: d.chainId === 31337,
      rpcUrl: process.env.PUBLIC_RPC_URL || config.rpcUrl,
      deployedAt: d.deployedAt,
      addresses: { marketplace: d.marketplace, converter: d.converter, stablecoin: d.stablecoin },
      stablecoinMock: d.stablecoinMock,
      tokenDecimals: d.tokenDecimals,
      feeds: d.feeds,
      roles: d.roles || null,
      currencies: await currencies(chain.converter),
      abis: chain.abis,
    };
  }));

  app.get("/api/rates", wrap(async () => {
    const { chain } = ctx();
    const { converter, deployment } = chain;
    const list = await currencies(converter);
    const rates = await Promise.all(
      list.map(async (c) => {
        const [price, feedDecimals, updatedAt] = await converter.getUsdPrice(ethersB32(c.code));
        const info = deployment.feeds[c.code] || null;
        let description = c.code === "USD" ? "USD / USD (gốc)" : null;
        if (info) description = await chain.feed(info.address).description().catch(() => `${c.code} / USD`);
        return { ...c, price, feedDecimals: Number(feedDecimals), updatedAt: Number(updatedAt), mock: info?.mock ?? false, description };
      })
    );
    const [sp, sd, su] = await converter.getStablecoinPrice();
    return {
      stablecoin: { price: sp, feedDecimals: Number(sd), updatedAt: Number(su), ...deployment.feeds.USDC },
      rates,
    };
  }));

  app.get("/api/products", wrap(async (req) => ctx().indexer.listProducts({ seller: req.query.seller, includeInactive: req.query.all === "1" })));
  app.get("/api/products/:id", wrap(async (req) => {
    const p = ctx().indexer.listProducts({ includeInactive: true }).find((x) => x.id === Number(req.params.id));
    if (!p) throw Object.assign(new Error("Không có sản phẩm"), { status: 404 });
    return p;
  }));

  app.get("/api/orders", wrap(async (req) => ctx().indexer.listOrders(req.query)));
  app.get("/api/orders/:id", wrap(async (req) => {
    const o = ctx().indexer.getOrder(req.params.id);
    if (!o) throw Object.assign(new Error("Không có đơn hàng"), { status: 404 });
    return o;
  }));

  app.get("/api/sellers", wrap(async () => ctx().indexer.listSellers()));
  app.get("/api/activity", wrap(async (req) => ctx().indexer.activity.slice(0, Number(req.query.limit || 50))));
  app.get("/api/payouts", wrap(async (req) => ctx().settlement.list({ seller: req.query.seller })));

  app.get("/api/stats", wrap(async () => {
    const { chain, indexer } = ctx();
    const m = chain.market;
    const [totalVolume, totalFees, orderCount, productCount, feeBps, feeRecipient, shippingWindow, confirmWindow, paused, owner] =
      await Promise.all([
        m.totalVolume(), m.totalFees(), m.orderCount(), m.productCount(), m.feeBps(), m.feeRecipient(),
        m.shippingWindow(), m.confirmWindow(), m.paused(), m.owner(),
      ]);
    const byStatus = {};
    for (const o of indexer.orders.values()) byStatus[o.status] = (byStatus[o.status] || 0) + 1;
    return {
      totalVolume, totalFees, orderCount: Number(orderCount), productCount: Number(productCount),
      feeBps: Number(feeBps), feeRecipient, shippingWindow: Number(shippingWindow), confirmWindow: Number(confirmWindow),
      paused, owner, byStatus, sellerCount: indexer.sellers.size, latestBlock: indexer.latestBlock,
      escrowBalance: await chain.token.balanceOf(chain.deployment.marketplace),
    };
  }));

  app.use("/api", (req, res) => res.status(404).json({ error: "Không có API này" }));

  // Phục vụ frontend đã build (npm run build trong thư mục frontend)
  const dist = path.join(config.root, "frontend", "dist");
  if (fs.existsSync(dist)) {
    app.use(express.static(dist));
    app.get("*", (req, res) => res.sendFile(path.join(dist, "index.html")));
  } else {
    app.get("/", (req, res) =>
      res.type("text/plain; charset=utf-8").send("Backend đang chạy. Frontend: chạy `npm run dev` trong thư mục frontend rồi mở http://localhost:5173")
    );
  }

  return app;
}

function ethersB32(s) {
  return ethers.encodeBytes32String(s);
}

module.exports = { createApp };
