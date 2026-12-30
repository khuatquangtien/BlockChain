const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { ethers } = require("ethers");

const HARDHAT_MNEMONIC = "test test test test test test test test test test test junk";
const TOKEN_TTL_SEC = 7 * 24 * 60 * 60; // 7 ngày

function hashPassword(password, salt = crypto.randomBytes(16).toString("hex")) {
  const hash = crypto.scryptSync(password, salt, 64).toString("hex");
  return { salt, hash };
}

function verifyPassword(password, salt, expectedHash) {
  const hash = crypto.scryptSync(password, salt, 64).toString("hex");
  const a = Buffer.from(hash, "hex");
  const b = Buffer.from(expectedHash, "hex");
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

function hardhatPrivateKey(index) {
  return ethers.HDNodeWallet.fromPhrase(HARDHAT_MNEMONIC, "", `m/44'/60'/0'/0/${index}`).privateKey;
}

function hardhatAddress(index) {
  return ethers.HDNodeWallet.fromPhrase(HARDHAT_MNEMONIC, "", `m/44'/60'/0'/0/${index}`).address;
}

/**
 * Quản lý tài khoản người dùng (Đăng ký, Đăng nhập, Phân quyền, Nâng cấp Người bán).
 * Dữ liệu lưu trong file JSON để gọn nhẹ cho đồ án; mật khẩu được băm bằng scrypt.
 */
class AuthService {
  constructor({ dataFile, secret, getCtx }) {
    this.dataFile = dataFile;
    this.secret = secret || process.env.AUTH_SECRET || "globalmart-blockchain-secret-key-2026";
    this.getCtx = getCtx;
    this.users = this._load();
    this._ensureSeededUsers();
    this._fundQueue = Promise.resolve();
  }

  _load() {
    try {
      if (fs.existsSync(this.dataFile)) {
        const raw = JSON.parse(fs.readFileSync(this.dataFile, "utf8"));
        if (Array.isArray(raw)) return raw;
      }
    } catch (e) {
      console.error("[auth] Lỗi đọc file users:", e.message);
    }
    return [];
  }

  _save() {
    fs.mkdirSync(path.dirname(this.dataFile), { recursive: true });
    fs.writeFileSync(this.dataFile, JSON.stringify(this.users, null, 2));
  }

  /** Tạo sẵn các tài khoản hệ thống khớp với dữ liệu seed của deploy.js (mật khẩu mặc định: 123456). */
  _ensureSeededUsers() {
    const defaults = [
      { email: "admin@globalmart.vn", name: "Admin GlobalMart", role: "admin", country: "VN", currency: "USD", index: 0 },
      { email: "seller.vn@globalmart.vn", name: "Làng nghề Việt", role: "seller", country: "VN", currency: "VND", index: 2 },
      { email: "seller.jp@globalmart.vn", name: "Tokyo Craft", role: "seller", country: "JP", currency: "JPY", index: 3 },
      { email: "seller.fr@globalmart.vn", name: "Maison de Paris", role: "seller", country: "FR", currency: "EUR", index: 6 },
      { email: "buyer.us@globalmart.vn", name: "Khách hàng Mỹ", role: "buyer", country: "US", currency: "USD", index: 4 },
      { email: "buyer.de@globalmart.vn", name: "Khách hàng Đức", role: "buyer", country: "DE", currency: "EUR", index: 5 },
    ];

    let changed = false;
    for (const d of defaults) {
      if (this.users.some((u) => u.email.toLowerCase() === d.email)) continue;
      const { salt, hash } = hashPassword("123456");
      this.users.push({
        id: `usr_${d.role}_${d.index}`,
        email: d.email,
        name: d.name,
        role: d.role,
        country: d.country,
        currency: d.currency,
        walletType: "local",
        walletAddress: hardhatAddress(d.index),
        walletPrivateKey: hardhatPrivateKey(d.index),
        salt,
        passwordHash: hash,
        createdAt: new Date().toISOString(),
      });
      changed = true;
    }
    if (changed) this._save();
  }

  _signToken(user) {
    const payload = {
      sub: user.id,
      email: user.email,
      role: user.role,
      exp: Math.floor(Date.now() / 1000) + TOKEN_TTL_SEC,
    };
    const body = Buffer.from(JSON.stringify(payload)).toString("base64url");
    const sig = crypto.createHmac("sha256", this.secret).update(body).digest("base64url");
    return `${body}.${sig}`;
  }

  verifyToken(token) {
    if (!token || typeof token !== "string") return null;
    const parts = token.split(".");
    if (parts.length !== 2) return null;
    const [body, sig] = parts;
    const expected = crypto.createHmac("sha256", this.secret).update(body).digest("base64url");
    const a = Buffer.from(sig);
    const b = Buffer.from(expected);
    if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;
    try {
      const payload = JSON.parse(Buffer.from(body, "base64url").toString("utf8"));
      if (payload.exp < Math.floor(Date.now() / 1000)) return null;
      return this.users.find((u) => u.id === payload.sub) || null;
    } catch {
      return null;
    }
  }

  sanitizeUser(user, includeKey = false) {
    const out = {
      id: user.id,
      email: user.email,
      name: user.name,
      role: user.role,
      country: user.country,
      currency: user.currency,
      walletType: user.walletType,
      walletAddress: user.walletAddress,
      createdAt: user.createdAt,
    };
    const isLocal = this.getCtx?.()?.chain?.deployment?.chainId === 31337;
    if (includeKey && isLocal && user.walletType === "local" && user.walletPrivateKey) {
      out.walletPrivateKey = user.walletPrivateKey;
    }
    return out;
  }

  /** Cấp ETH phí gas và 1.000 mUSDC thử nghiệm cho ví mới tạo trên mạng local Hardhat. */
  async _fundLocalWallet(walletAddress) {
    const run = async () => {
      const ctx = this.getCtx?.();
      if (!ctx || ctx.chain.deployment.chainId !== 31337) return;
      const provider = ctx.chain.provider;
      const adminWallet = new ethers.Wallet(hardhatPrivateKey(0), provider);
      const nextNonce = async () =>
        Number(await provider.send("eth_getTransactionCount", [adminWallet.address, "pending"]));

      const balEth = await provider.getBalance(walletAddress);
      if (balEth < ethers.parseEther("0.2")) {
        const txEth = await adminWallet.sendTransaction({
          to: walletAddress,
          value: ethers.parseEther("1.0"),
          nonce: await nextNonce(),
        });
        await txEth.wait();
      }
      if (ctx.chain.deployment.stablecoinMock) {
        const token = ctx.chain.token.connect(adminWallet);
        const balUsdc = await token.balanceOf(walletAddress);
        if (balUsdc === 0n) {
          const txMint = await token.mint(
            walletAddress,
            ethers.parseUnits("1000", ctx.chain.deployment.tokenDecimals || 6),
            { nonce: await nextNonce() }
          );
          await txMint.wait();
        }
      }
    };
    const task = this._fundQueue.then(run, run);
    this._fundQueue = task.catch(() => {});
    return task;
  }

  /** Đăng ký thông tin người bán lên smart contract Marketplace nếu ví là local. */
  async _registerSellerOnChain(user, { shopName, country, payoutCurrency }) {
    const ctx = this.getCtx?.();
    if (!ctx || ctx.chain.deployment.chainId !== 31337) return;
    if (user.walletType !== "local" || !user.walletPrivateKey) return;

    const existing = await ctx.chain.market.sellers(user.walletAddress);
    if (existing.registered) return;

    const sellerWallet = new ethers.Wallet(user.walletPrivateKey, ctx.chain.provider);
    const market = ctx.chain.market.connect(sellerWallet);
    const tx = await market.registerSeller(
      shopName || user.name,
      country || user.country || "VN",
      ethers.encodeBytes32String(payoutCurrency || user.currency || "VND")
    );
    await tx.wait();
  }

  async register({ email, password, name, role = "buyer", country = "VN", currency = "VND", walletType = "local", walletAddress, shopName, payoutCurrency }) {
    const normEmail = String(email || "").trim().toLowerCase();
    const normName = String(name || "").trim();
    if (!normEmail || !normEmail.includes("@")) {
      throw Object.assign(new Error("Email không hợp lệ."), { status: 400 });
    }
    if (!password || String(password).length < 6) {
      throw Object.assign(new Error("Mật khẩu phải có ít nhất 6 ký tự."), { status: 400 });
    }
    if (!normName) {
      throw Object.assign(new Error("Vui lòng nhập họ và tên."), { status: 400 });
    }
    if (!["buyer", "seller"].includes(role)) {
      throw Object.assign(new Error("Vai trò đăng ký chỉ được là Người mua hoặc Người bán."), { status: 400 });
    }
    if (role === "seller" && !String(shopName || "").trim()) {
      throw Object.assign(new Error("Vui lòng nhập tên cửa hàng."), { status: 400 });
    }
    if (this.users.some((u) => u.email.toLowerCase() === normEmail)) {
      throw Object.assign(new Error("Email này đã được đăng ký."), { status: 409 });
    }

    let finalWalletType = walletType === "metamask" ? "metamask" : "local";
    const activeChainId = this.getCtx?.()?.chain?.deployment?.chainId;
    if (finalWalletType === "local" && activeChainId && activeChainId !== 31337) {
      throw Object.assign(
        new Error("Trên mạng công khai, vui lòng chọn liên kết ví MetaMask để đăng ký."),
        { status: 400 }
      );
    }
    let finalAddress = null;
    let privateKey = null;

    if (finalWalletType === "metamask") {
      if (!walletAddress || !ethers.isAddress(walletAddress)) {
        throw Object.assign(new Error("Địa chỉ ví MetaMask không hợp lệ."), { status: 400 });
      }
      finalAddress = ethers.getAddress(walletAddress);
    } else {
      const w = ethers.Wallet.createRandom();
      finalAddress = w.address;
      privateKey = w.privateKey;
    }

    const { salt, hash } = hashPassword(String(password));
    const user = {
      id: `usr_${crypto.randomBytes(6).toString("hex")}`,
      email: normEmail,
      name: normName,
      role,
      country: String(country || "VN").toUpperCase(),
      currency: String(currency || "USD").toUpperCase(),
      walletType: finalWalletType,
      walletAddress: finalAddress,
      walletPrivateKey: privateKey,
      salt,
      passwordHash: hash,
      createdAt: new Date().toISOString(),
    };

    if (finalWalletType === "local") {
      await this._fundLocalWallet(finalAddress);
      if (role === "seller") {
        await this._registerSellerOnChain(user, {
          shopName: String(shopName).trim(),
          country: user.country,
          payoutCurrency: String(payoutCurrency || user.currency).toUpperCase(),
        });
      }
    }

    this.users.push(user);
    this._save();

    return {
      token: this._signToken(user),
      user: this.sanitizeUser(user, true),
    };
  }

  async login({ email, password }) {
    const normEmail = String(email || "").trim().toLowerCase();
    const user = this.users.find((u) => u.email.toLowerCase() === normEmail);
    if (!user || !verifyPassword(String(password || ""), user.salt, user.passwordHash)) {
      throw Object.assign(new Error("Email hoặc mật khẩu không đúng."), { status: 401 });
    }
    // Đảm bảo ví local có đủ gas nếu Hardhat node vừa khởi động lại
    if (user.walletType === "local" && user.walletAddress) {
      await this._fundLocalWallet(user.walletAddress).catch(() => {});
    }
    return {
      token: this._signToken(user),
      user: this.sanitizeUser(user, true),
    };
  }

  async upgradeToSeller(user, { shopName, country, payoutCurrency }) {
    if (!user) throw Object.assign(new Error("Chưa đăng nhập."), { status: 401 });
    if (user.role === "admin") {
      throw Object.assign(new Error("Tài khoản Admin không cần nâng cấp Người bán."), { status: 400 });
    }
    const cleanShop = String(shopName || "").trim();
    if (!cleanShop) {
      throw Object.assign(new Error("Vui lòng nhập tên cửa hàng."), { status: 400 });
    }
    const cleanCountry = String(country || user.country || "VN").toUpperCase();
    const cleanPayout = String(payoutCurrency || user.currency || "VND").toUpperCase();

    if (user.walletType === "local") {
      await this._fundLocalWallet(user.walletAddress);
      await this._registerSellerOnChain(user, {
        shopName: cleanShop,
        country: cleanCountry,
        payoutCurrency: cleanPayout,
      });
    }

    user.role = "seller";
    user.country = cleanCountry;
    this._save();

    return {
      token: this._signToken(user),
      user: this.sanitizeUser(user, true),
    };
  }
}

module.exports = { AuthService, hashPassword, verifyPassword };
