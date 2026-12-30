import { useState } from "react";
import { useApp } from "../lib/AppContext";
import { COUNTRY, errMsg } from "../lib/format";

export default function Auth({ initialMode = "login", onSuccess, onSwitchMode }) {
  const { config, login, register, connectMetaMask } = useApp();
  const mode = initialMode === "register" ? "register" : "login";

  // Login state
  const [loginEmail, setLoginEmail] = useState("");
  const [loginPassword, setLoginPassword] = useState("");

  // Register state
  const [role, setRole] = useState("buyer"); // "buyer" | "seller"
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [country, setCountry] = useState("VN");
  const [currency, setCurrency] = useState("VND");
  const [shopName, setShopName] = useState("");
  const [payoutCurrency, setPayoutCurrency] = useState("VND");
  const isLocal = config ? !!config.isLocal : true;
  const [walletType, setWalletType] = useState(isLocal ? "local" : "metamask"); // "local" | "metamask"
  const [mmAddress, setMmAddress] = useState("");

  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const currencies = config?.currencies || [
    { code: "VND" },
    { code: "USD" },
    { code: "EUR" },
    { code: "JPY" },
    { code: "GBP" },
  ];

  const handleConnectMM = async () => {
    setError(null);
    try {
      const addr = await connectMetaMask();
      setMmAddress(addr);
      setWalletType("metamask");
    } catch (e) {
      setError(errMsg(e));
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const u = await login(loginEmail, loginPassword);
      onSuccess?.(u);
    } catch (err) {
      setError(errMsg(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError(null);
    if (password !== confirmPassword) {
      setError("Mật khẩu xác nhận không khớp.");
      return;
    }
    if (walletType === "metamask" && !mmAddress) {
      setError("Vui lòng kết nối ví MetaMask trước khi hoàn tất đăng ký.");
      return;
    }
    setSubmitting(true);
    try {
      const u = await register({
        name,
        email,
        password,
        role,
        country,
        currency,
        walletType,
        walletAddress: walletType === "metamask" ? mmAddress : undefined,
        shopName: role === "seller" ? shopName : undefined,
        payoutCurrency: role === "seller" ? payoutCurrency : undefined,
      });
      onSuccess?.(u);
    } catch (err) {
      setError(errMsg(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-layout">
      <section className="card auth-banner">
        <div className="pill">🌏 GLOBAL MART · Thanh toán xuyên biên giới</div>
        <h1>{mode === "login" ? "Chào mừng bạn quay trở lại" : "Tạo tài khoản GlobalMart"}</h1>
        <p className="muted">
          Sàn thương mại điện tử quốc tế thanh toán bằng <strong>Stablecoin (USDC)</strong> với tỷ giá minh bạch từ{" "}
          <strong>Chainlink Price Feeds</strong> và bảo vệ giao dịch qua <strong>Smart Contract Escrow</strong>.
        </p>
        <ul className="auth-perks">
          <li>
            <strong>🛒 Khách hàng (Người mua):</strong> Mua hàng đa quốc gia, quy đổi nội tệ tự động, được Escrow bảo vệ khi giao hàng.
          </li>
          <li>
            <strong>🏪 Người bán:</strong> Niêm yết giá theo nội tệ (VND, JPY, EUR...), nhận thanh toán toàn cầu và tự động off-ramp.
          </li>
          <li>
            <strong>🚀 Nâng cấp linh hoạt:</strong> Người mua có thể đăng ký mở cửa hàng để trở thành Người bán bất cứ lúc nào.
          </li>
        </ul>
      </section>

      <section className="card auth-card">
        <div className="auth-tabs">
          <button
            type="button"
            className={`auth-tab ${mode === "login" ? "active" : ""}`}
            onClick={() => {
              setError(null);
              onSwitchMode?.("login");
            }}
          >
            Đăng nhập
          </button>
          <button
            type="button"
            className={`auth-tab ${mode === "register" ? "active" : ""}`}
            onClick={() => {
              setError(null);
              onSwitchMode?.("register");
            }}
          >
            Đăng ký tài khoản
          </button>
        </div>

        {error && <div className="alert error">{error}</div>}

        {mode === "login" ? (
          <form className="stack-sm" onSubmit={handleLogin}>
            <label className="auth-field">
              <span>Email</span>
              <input
                type="email"
                required
                placeholder="ban@example.com"
                value={loginEmail}
                onChange={(e) => setLoginEmail(e.target.value)}
              />
            </label>
            <label className="auth-field">
              <span>Mật khẩu</span>
              <input
                type="password"
                required
                placeholder="Nhập mật khẩu..."
                value={loginPassword}
                onChange={(e) => setLoginPassword(e.target.value)}
              />
            </label>
            <button type="submit" className="btn primary full" disabled={submitting}>
              {submitting ? "Đang đăng nhập..." : "Đăng nhập"}
            </button>
            <p className="small muted auth-switch-note">
              Chưa có tài khoản?{" "}
              <button type="button" className="link" onClick={() => onSwitchMode?.("register")}>
                Đăng ký ngay
              </button>
            </p>
          </form>
        ) : (
          <form className="stack-sm" onSubmit={handleRegister}>
            <div>
              <span className="label">Chọn vai trò tài khoản</span>
              <div className="role-picker">
                <button
                  type="button"
                  className={`role-option ${role === "buyer" ? "selected" : ""}`}
                  onClick={() => setRole("buyer")}
                >
                  <div className="role-icon">🛒</div>
                  <div className="role-title">Khách hàng (Người mua)</div>
                  <div className="small muted">Mua sắm quốc tế & thanh toán USDC</div>
                </button>
                <button
                  type="button"
                  className={`role-option ${role === "seller" ? "selected" : ""}`}
                  onClick={() => setRole("seller")}
                >
                  <div className="role-icon">🏪</div>
                  <div className="role-title">Người bán</div>
                  <div className="small muted">Mở cửa hàng & niêm yết sản phẩm</div>
                </button>
              </div>
            </div>

            <div className="form-row">
              <label>
                <span>Họ và tên</span>
                <input
                  type="text"
                  required
                  placeholder="Nguyễn Văn A"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </label>
              <label>
                <span>Email</span>
                <input
                  type="email"
                  required
                  placeholder="ban@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </label>
            </div>

            <div className="form-row">
              <label>
                <span>Mật khẩu (tối thiểu 6 ký tự)</span>
                <input
                  type="password"
                  required
                  minLength={6}
                  placeholder="••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </label>
              <label>
                <span>Xác nhận mật khẩu</span>
                <input
                  type="password"
                  required
                  minLength={6}
                  placeholder="••••••"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                />
              </label>
            </div>

            <div className="form-row">
              <label>
                <span>Quốc gia</span>
                <select value={country} onChange={(e) => setCountry(e.target.value)}>
                  {Object.entries(COUNTRY).map(([code, info]) => (
                    <option key={code} value={code}>
                      {info.flag} {info.name}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                <span>Tiền tệ hiển thị</span>
                <select value={currency} onChange={(e) => setCurrency(e.target.value)}>
                  {currencies.map((c) => (
                    <option key={c.code} value={c.code}>
                      {c.code}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            {role === "seller" && (
              <div className="subcard">
                <strong>🏪 Thông tin cửa hàng</strong>
                <div className="form-row">
                  <label>
                    <span>Tên cửa hàng</span>
                    <input
                      type="text"
                      required
                      placeholder="VD: Cửa hàng Đặc sản Việt"
                      value={shopName}
                      onChange={(e) => setShopName(e.target.value)}
                    />
                  </label>
                  <label>
                    <span>Tiền tệ nhận off-ramp</span>
                    <select value={payoutCurrency} onChange={(e) => setPayoutCurrency(e.target.value)}>
                      {currencies.map((c) => (
                        <option key={c.code} value={c.code}>
                          {c.code}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>
              </div>
            )}

            <div className="subcard">
              <strong>👛 Ví Blockchain cho giao dịch</strong>
              {isLocal ? (
                <label className="checkbox-field">
                  <input
                    type="radio"
                    name="walletType"
                    checked={walletType === "local"}
                    onChange={() => setWalletType("local")}
                  />
                  <span>Tự động tạo ví trên hệ thống (tặng sẵn 1.000 mUSDC thử nghiệm)</span>
                </label>
              ) : (
                <p className="small muted" style={{ margin: "4px 0 8px" }}>
                  Trên mạng công khai ({config?.network}), vui lòng liên kết ví MetaMask cá nhân để ký giao dịch.
                </p>
              )}
              <label className="checkbox-field">
                <input
                  type="radio"
                  name="walletType"
                  checked={walletType === "metamask"}
                  onChange={() => setWalletType("metamask")}
                />
                <span>Liên kết ví MetaMask cá nhân</span>
              </label>
              {walletType === "metamask" && (
                <div className="btn-row">
                  <button type="button" className="btn ghost sm" onClick={handleConnectMM}>
                    🦊 {mmAddress ? "Đổi ví MetaMask" : "Kết nối MetaMask"}
                  </button>
                  {mmAddress && <span className="mono small">{mmAddress}</span>}
                </div>
              )}
            </div>

            <button type="submit" className="btn primary full" disabled={submitting}>
              {submitting ? "Đang tạo tài khoản..." : role === "seller" ? "Đăng ký & Mở cửa hàng" : "Đăng ký tài khoản"}
            </button>
            <p className="small muted auth-switch-note">
              Đã có tài khoản?{" "}
              <button type="button" className="link" onClick={() => onSwitchMode?.("login")}>
                Đăng nhập
              </button>
            </p>
          </form>
        )}
      </section>
    </div>
  );
}
