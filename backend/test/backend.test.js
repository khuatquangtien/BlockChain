const fs = require("fs");
const os = require("os");
const path = require("path");
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { MockOfframpProvider } = require("../src/settlement");
const { WebhookNotifier } = require("../src/notifier");
const { loadConfig } = require("../src/config");
const { jsonSafe } = require("../src/mappers");
const { AuthService } = require("../src/auth");

test("off-ramp quy đổi token sang tiền tệ người bán và trừ phí", async () => {
  // 98,5 USDC -> 2.462.500 VND (25.000 VND/USD)
  const quoteFiat = async (currency, amount) => {
    assert.equal(currency, "VND");
    return (amount * 25_000n) / 1_000_000n;
  };
  const offramp = new MockOfframpProvider({ quoteFiat, feeBps: 50 });
  const p = await offramp.requestPayout({
    orderId: 1,
    seller: "0xAbC",
    sellerName: "Shop",
    payoutCurrency: "VND",
    tokenAmount: 98_500_000n,
    txHash: "0x1",
  });
  assert.equal(p.payoutId, "PO-000001");
  assert.equal(p.grossFiat, "2462500");
  assert.equal(p.offrampFee, "12312");
  assert.equal(p.netFiat, "2450188");
  assert.equal(offramp.list({ seller: "0xabc" }).length, 1);
  assert.equal(offramp.list({ seller: "0xdef" }).length, 0);
});

test("webhook: không gửi khi chưa cấu hình, lỗi mạng không làm dừng hệ thống", async () => {
  let calls = 0;
  await new WebhookNotifier(null, async () => calls++).notify("X", {});
  assert.equal(calls, 0);

  const ok = new WebhookNotifier("http://hook", async (url, init) => {
    calls++;
    assert.equal(JSON.parse(init.body).type, "OrderPaid");
  });
  await ok.notify("OrderPaid", { id: 1 });
  assert.equal(calls, 1);

  const failing = new WebhookNotifier("http://hook", async () => {
    throw new Error("down");
  });
  await failing.notify("OrderPaid", {}); // không ném lỗi
});

test("cấu hình mặc định và BigInt -> JSON", () => {
  const c = loadConfig({});
  assert.equal(c.network, "localhost");
  assert.equal(c.port, 3000);
  assert.match(c.deploymentFile, /deployments[\\/]localhost\.json$/);
  assert.deepEqual(jsonSafe({ a: 10n ** 20n }), { a: "100000000000000000000" });
});


test("auth: đăng ký, đăng nhập, xác thực token và nâng cấp Người mua -> Người bán", async () => {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "globalmart-auth-"));
  const dataFile = path.join(tmpDir, "users.json");
  try {
    const auth = new AuthService({ dataFile, secret: "test-secret", getCtx: () => null });

    // Đăng ký Người mua
    const reg = await auth.register({
      email: "khach@example.com",
      password: "password123",
      name: "Nguyễn Văn A",
      role: "buyer",
      country: "VN",
      currency: "VND",
    });
    assert.equal(reg.user.role, "buyer");
    assert.ok(reg.token);
    assert.ok(reg.user.walletAddress.startsWith("0x"));

    // Đăng nhập đúng & sai mật khẩu
    const loggedIn = await auth.login({ email: "khach@example.com", password: "password123" });
    assert.equal(loggedIn.user.email, "khach@example.com");
    await assert.rejects(() => auth.login({ email: "khach@example.com", password: "wrong" }), /không đúng/);

    // Xác thực token và nâng cấp lên Người bán
    const verified = auth.verifyToken(loggedIn.token);
    assert.equal(verified.email, "khach@example.com");

    const upgraded = await auth.upgradeToSeller(verified, {
      shopName: "Shop Quà Việt",
      country: "VN",
      payoutCurrency: "VND",
    });
    assert.equal(upgraded.user.role, "seller");
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});
