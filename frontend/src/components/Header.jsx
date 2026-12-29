import { ethers } from "ethers";
import { useApp } from "../lib/AppContext";
import { fmtToken, short } from "../lib/format";

const ROLE_LABEL = {
  buyer: "Người mua",
  seller: "Người bán",
  admin: "Quản trị viên",
};

export default function Header({ tabs, tab, onTab, onLogout }) {
  const { config, user, address, balance, currency, setCurrency, contracts, sendTx, isAdmin, cartCount } = useApp();

  const faucet = () =>
    sendTx("Nhận 1.000 mUSDC thử nghiệm", () => contracts.token.mint(address, ethers.parseUnits("1000", 6)));

  return (
    <header className="header">
      <div className="header-top">
        <div className="container header-row">
          <div className="brand" onClick={() => onTab("shop")}>
            <span className="logo" aria-hidden="true">
              <svg viewBox="0 0 48 48" width="42" height="42" fill="none" xmlns="http://www.w3.org/2000/svg">
                <defs>
                  <linearGradient id="gm-bg" x1="0" y1="0" x2="48" y2="48" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#1f2937" />
                    <stop offset="100%" stopColor="#0f172a" />
                  </linearGradient>
                  <linearGradient id="gm-gold" x1="10" y1="10" x2="38" y2="38" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#fef08a" />
                    <stop offset="50%" stopColor="#facc15" />
                    <stop offset="100%" stopColor="#f59e0b" />
                  </linearGradient>
                </defs>
                <rect x="1.5" y="1.5" width="45" height="45" rx="13" fill="url(#gm-bg)" stroke="#ffffff" strokeOpacity="0.35" strokeWidth="1.5" />
                <circle cx="24" cy="24" r="12.5" stroke="url(#gm-gold)" strokeWidth="2.3" />
                <ellipse cx="24" cy="24" rx="5.8" ry="12.5" stroke="url(#gm-gold)" strokeWidth="1.9" />
                <path d="M12 24H36" stroke="url(#gm-gold)" strokeWidth="1.9" strokeLinecap="round" />
                <path d="M14.5 17.5C17.4 18.8 20.6 19.5 24 19.5C27.4 19.5 30.6 18.8 33.5 17.5" stroke="#fde047" strokeWidth="1.5" strokeLinecap="round" />
                <path d="M14.5 30.5C17.4 29.2 20.6 28.5 24 28.5C27.4 28.5 30.6 29.2 33.5 30.5" stroke="#fde047" strokeWidth="1.5" strokeLinecap="round" />
                <path d="M9.5 28.5C12.5 34.2 23.5 35.8 32.5 30.2C36.8 27.5 39.2 23.6 39 20" stroke="#ffffff" strokeWidth="2.2" strokeLinecap="round" />
                <circle cx="38.5" cy="18.2" r="2.6" fill="#ffffff" />
              </svg>
            </span>
            <div>
              <div className="brand-name">GLOBAL MART</div>
              <div className="brand-sub">Sàn TMĐT xuyên biên giới · thanh toán stablecoin</div>
            </div>
          </div>

          <div className="header-tools">
            <label className="field-inline">
              <span>Hiển thị giá</span>
              <select value={currency} onChange={(e) => setCurrency(e.target.value)}>
                {(config?.currencies || []).map((c) => (
                  <option key={c.code}>{c.code}</option>
                ))}
              </select>
            </label>

            {!isAdmin && (
              <button
                className={`btn ghost sm cart-header-btn ${tab === "cart" ? "active-auth-btn" : ""}`}
                onClick={() => onTab("cart")}
                title="Xem giỏ hàng và thanh toán"
              >
                🛒 Giỏ hàng
                {cartCount > 0 && <span className="cart-badge">{cartCount}</span>}
              </button>
            )}

            {user ? (
              <>
                <div className="wallet user-chip">
                  <div className="user-chip-top">
                    <strong>{user.name}</strong>
                    <span className={`role-pill role-${user.role}`}>{ROLE_LABEL[user.role] || user.role}</span>
                  </div>
                  <div className="user-chip-sub">
                    <span className="mono">{short(address || user.walletAddress)}</span>
                    <span className="small">{balance !== null ? fmtToken(balance) : "…"}</span>
                  </div>
                </div>

                {config?.stablecoinMock && address && !isAdmin && (
                  <button className="btn ghost sm" onClick={faucet} title="Nhận thêm 1.000 mUSDC thử nghiệm">
                    🚰 Faucet
                  </button>
                )}

                <button className="btn ghost sm" onClick={onLogout}>
                  Đăng xuất
                </button>
              </>
            ) : (
              <div className="btn-row">
                <button
                  className={`btn ghost sm ${tab === "login" ? "active-auth-btn" : ""}`}
                  onClick={() => onTab("login")}
                >
                  👤 Đăng nhập
                </button>
                <button
                  className="btn auth-cta-dark sm"
                  onClick={() => onTab("register")}
                >
                  Đăng ký
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
      <div className="header-nav">
        <nav className="container tabs">
          {tabs.map((t) => (
            <button key={t.id} className={`tab ${tab === t.id ? "active" : ""}`} onClick={() => onTab(t.id)}>
              {t.label}
            </button>
          ))}
        </nav>
      </div>
    </header>
  );
}
