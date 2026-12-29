import { useMemo, useState } from "react";
import { useApp } from "../lib/AppContext";
import { useApi } from "../lib/api";
import {
  COUNTRY,
  convertMinor,
  countryLabel,
  fmtFiat,
  fmtMajor,
  fmtToken,
  short,
} from "../lib/format";

export default function Shop({ onGoCart }) {
  const { config, address, currency, rateTable, currencyDecimals, tick, isAdmin, cart, cartCount, addToCart } = useApp();
  const { data: products, error: prodErr } = useApi("/products", tick);
  const { data: stats } = useApi("/stats", tick);

  const [search, setSearch] = useState("");
  const [countryFilter, setCountryFilter] = useState("ALL");
  const [typeFilter, setTypeFilter] = useState("ALL"); // ALL | ESCROW | INSTANT

  const cartMap = useMemo(() => new Map(cart.map((i) => [i.productId, i.qty])), [cart]);

  const countries = useMemo(() => {
    const set = new Set();
    for (const p of products || []) {
      if (p.sellerInfo?.country) set.add(p.sellerInfo.country);
    }
    return [...set];
  }, [products]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return (products || []).filter((p) => {
      if (countryFilter !== "ALL" && p.sellerInfo?.country !== countryFilter) return false;
      if (typeFilter === "INSTANT" && !p.instant) return false;
      if (typeFilter === "ESCROW" && p.instant) return false;
      if (q) {
        const hay = `${p.title} ${p.description} ${p.sellerInfo?.name || ""} ${p.currency}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [products, search, countryFilter, typeFilter]);

  return (
    <div className="stack">
      <section className="hero card">
        <div className="hero-text">
          <div className="pill">🌐 Thanh toán xuyên biên giới · Chainlink Price Feeds + Stablecoin Escrow</div>
          <h1>Mua sắm toàn cầu, thanh toán tức thời bằng USDC</h1>
          <p className="muted">
            Người bán niêm yết giá bằng nội tệ (VND, JPY, EUR…). Smart contract đọc tỷ giá từ{" "}
            <strong>Chainlink Price Feeds</strong> để tính chính xác số USDC cần trả, giữ tiền trong{" "}
            <strong>Escrow</strong> (hoặc giải ngân tức thời cho hàng số) và tự động kích hoạt off-ramp.
          </p>
        </div>
        {stats && (
          <div className="hero-kpis">
            <div className="kpi-mini">
              <div className="kpi-label">Tổng giao dịch</div>
              <div className="kpi-val">{fmtToken(stats.totalVolume, config.tokenDecimals)}</div>
            </div>
            <div className="kpi-mini">
              <div className="kpi-label">Đang giữ Escrow</div>
              <div className="kpi-val">{fmtToken(stats.escrowBalance, config.tokenDecimals)}</div>
            </div>
            <div className="kpi-mini">
              <div className="kpi-label">Đơn hàng / Cửa hàng</div>
              <div className="kpi-val">
                {stats.orderCount} / {stats.sellerCount}
              </div>
            </div>
          </div>
        )}
      </section>

      {stats?.paused && (
        <div className="alert error">Sàn đang tạm dừng giao dịch bởi quản trị viên.</div>
      )}

      {!isAdmin && cartCount > 0 && (
        <section className="card cart-banner">
          <div>
            <strong>🛒 Bạn đang có {cartCount} sản phẩm trong giỏ hàng</strong>
            <div className="small muted">Vào giỏ hàng để xem báo giá USDC từ Chainlink Oracle và tiến hành thanh toán.</div>
          </div>
          <button className="btn primary sm" onClick={onGoCart}>
            Đi tới giỏ hàng & Thanh toán →
          </button>
        </section>
      )}

      <section className="card toolbar">
        <input
          type="search"
          placeholder="Tìm sản phẩm, tên shop, tiền tệ..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select value={countryFilter} onChange={(e) => setCountryFilter(e.target.value)}>
          <option value="ALL">Tất cả quốc gia</option>
          {countries.map((c) => (
            <option key={c} value={c}>
              {COUNTRY[c] ? `${COUNTRY[c].flag} ${COUNTRY[c].name}` : c}
            </option>
          ))}
        </select>
        <select value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
          <option value="ALL">Tất cả loại hình</option>
          <option value="ESCROW">🔒 Hàng vật lý (Escrow)</option>
          <option value="INSTANT">⚡ Hàng số (Thanh toán tức thời)</option>
        </select>
      </section>

      {prodErr && <div className="alert error">{prodErr}</div>}

      {!products ? (
        <div className="card empty">Đang tải sản phẩm từ blockchain...</div>
      ) : filtered.length === 0 ? (
        <div className="card empty">Không có sản phẩm phù hợp.</div>
      ) : (
        <section className="grid products">
          {filtered.map((p) => {
            const pDec = currencyDecimals[p.currency] ?? 0;
            const converted = convertMinor(p.price, p.currency, currency, rateTable);
            const usdcEst = convertMinor(p.price, p.currency, "USD", rateTable);
            const isSelf = address && address.toLowerCase() === p.seller.toLowerCase();
            const inCartQty = cartMap.get(p.id) || 0;

            return (
              <article key={p.id} className="card product-card">
                <div className="product-head">
                  <div className="product-icon">{p.imageUrl || "📦"}</div>
                  <div className="badges">
                    <span className={`badge ${p.instant ? "instant" : "escrow"}`}>
                      {p.instant ? "⚡ Thanh toán tức thời" : "🔒 Escrow bảo vệ"}
                    </span>
                    <span className="badge neutral">Kho: {p.stock}</span>
                  </div>
                </div>

                <h3 className="product-title">{p.title}</h3>
                <p className="product-desc">{p.description || "Không có mô tả."}</p>

                <div className="seller-line">
                  <span>{p.sellerInfo?.name || short(p.seller)}</span>
                  <span>{countryLabel(p.sellerInfo?.country)}</span>
                </div>

                <div className="price-box">
                  <div className="price-native">{fmtFiat(p.price, p.currency, pDec)}</div>
                  <div className="price-converted">
                    {currency !== p.currency && converted !== null && (
                      <span>≈ {fmtMajor(converted, currency)} · </span>
                    )}
                    <span className="usdc-est">
                      {usdcEst !== null ? `≈ ${usdcEst.toFixed(2)} USDC` : "Đọc từ Oracle"}
                    </span>
                  </div>
                </div>

                {!isAdmin && (
                  <div className="product-card-actions">
                    <button
                      className="btn primary full"
                      disabled={p.stock <= 0 || isSelf || stats?.paused || inCartQty >= p.stock}
                      onClick={() => addToCart(p, 1)}
                    >
                      {isSelf
                        ? "Sản phẩm của bạn"
                        : p.stock <= 0
                        ? "Hết hàng"
                        : inCartQty >= p.stock
                        ? `Đã đạt tối đa trong giỏ (${inCartQty})`
                        : inCartQty > 0
                        ? `🛒 Thêm nữa (đang có ${inCartQty})`
                        : "🛒 Thêm vào giỏ hàng"}
                    </button>
                    {inCartQty > 0 && (
                      <button className="btn ghost sm full" onClick={onGoCart}>
                        Xem giỏ hàng & Thanh toán →
                      </button>
                    )}
                  </div>
                )}
              </article>
            );
          })}
        </section>
      )}
    </div>
  );
}
