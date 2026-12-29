import { useEffect, useMemo, useState } from "react";
import { ethers } from "ethers";
import { useApp } from "../lib/AppContext";
import { useApi } from "../lib/api";
import {
  COUNTRY,
  ORDER_STATUS_VI,
  convertMinor,
  countryLabel,
  fmtFiat,
  fmtMajor,
  fmtTime,
  fmtToken,
  short,
} from "../lib/format";

const EMOJIS = ["📦", "🏺", "☕", "👘", "📘", "🔪", "🍵", "🎓", "🍷", "🌸", "🎧", "💻"];

export default function Seller({ upgradeMode = false, onUpgraded }) {
  const { config, contracts, user, address, walletMode, currencyDecimals, rateTable, tick, sendTx, upgradeToSeller, toast } = useApp();
  const [upgrading, setUpgrading] = useState(false);
  const { data: sellers } = useApi("/sellers", tick);
  const { data: allProducts } = useApi("/products?all=1", tick);
  const { data: allOrders } = useApi("/orders", tick);
  const { data: payouts } = useApi(address ? `/payouts?seller=${address}` : null, tick);

  const profile = useMemo(
    () => (sellers || []).find((s) => address && s.address.toLowerCase() === address.toLowerCase()),
    [sellers, address]
  );

  const myProducts = useMemo(
    () => (allProducts || []).filter((p) => address && p.seller.toLowerCase() === address.toLowerCase()),
    [allProducts, address]
  );

  const myOrders = useMemo(
    () => (allOrders || []).filter((o) => address && o.seller.toLowerCase() === address.toLowerCase()),
    [allOrders, address]
  );

  const [editingProfile, setEditingProfile] = useState(false);
  const [shopName, setShopName] = useState("");
  const [shopCountry, setShopCountry] = useState("VN");
  const [payoutCurrency, setPayoutCurrency] = useState("VND");

  useEffect(() => {
    if (profile) {
      setShopName(profile.name);
      setShopCountry(profile.country || "VN");
      setPayoutCurrency(profile.payoutCurrency || "VND");
    } else {
      setShopName("");
      setShopCountry("VN");
      setPayoutCurrency("VND");
      setEditingProfile(false);
    }
  }, [profile]);

  const [title, setTitle] = useState("");
  const [desc, setDesc] = useState("");
  const [icon, setIcon] = useState("📦");
  const [priceInput, setPriceInput] = useState("");
  const [prodCurrency, setProdCurrency] = useState("VND");
  const [stockInput, setStockInput] = useState("10");
  const [instant, setInstant] = useState(false);

  const [trackingDraft, setTrackingDraft] = useState({});
  const [editingProduct, setEditingProduct] = useState(null); // {id, price, stock, active, currency}

  if (!address) {
    return <div className="card empty">Vui lòng đăng nhập tài khoản Người bán để sử dụng Kênh người bán.</div>;
  }

  if (upgradeMode || user?.role === "buyer") {
    const handleUpgrade = async (e) => {
      e.preventDefault();
      if (!shopName.trim()) return;
      setUpgrading(true);
      try {
        if (walletMode === "metamask" && !profile) {
          const code = ethers.encodeBytes32String(payoutCurrency);
          const receipt = await sendTx("Đăng ký cửa hàng lên Blockchain", () =>
            contracts.market.registerSeller(shopName.trim(), shopCountry, code)
          );
          if (!receipt) return;
        }
        await upgradeToSeller({
          shopName: shopName.trim(),
          country: shopCountry,
          payoutCurrency,
        });
        onUpgraded?.();
      } catch (err) {
        toast("error", err.message || "Không thể nâng cấp tài khoản.");
      } finally {
        setUpgrading(false);
      }
    };

    return (
      <div className="stack">
        <section className="card hero">
          <div className="hero-text">
            <div className="pill">🏪 Nâng cấp tài khoản · Mở cửa hàng xuyên biên giới</div>
            <h1>Trở thành Người bán trên GlobalMart</h1>
            <p className="muted">
              Tài khoản <strong>{user?.name}</strong> hiện đang ở vai trò <strong>Người mua</strong>. Điền thông tin cửa hàng bên dưới để nâng cấp lên{" "}
              <strong>Người bán</strong>, niêm yết sản phẩm theo nội tệ và nhận thanh toán quốc tế qua USDC + Off-ramp tự động.
            </p>
          </div>
        </section>

        <section className="card">
          <h3>Thông tin cửa hàng mới</h3>
          <form className="form-grid" onSubmit={handleUpgrade}>
            <label>
              <span>Tên cửa hàng</span>
              <input
                type="text"
                required
                placeholder="VD: Đặc sản Việt Nam Global"
                value={shopName}
                onChange={(e) => setShopName(e.target.value)}
              />
            </label>
            <label>
              <span>Quốc gia</span>
              <select value={shopCountry} onChange={(e) => setShopCountry(e.target.value)}>
                {Object.entries(COUNTRY).map(([code, info]) => (
                  <option key={code} value={code}>
                    {info.flag} {info.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              <span>Tiền tệ nhận off-ramp</span>
              <select value={payoutCurrency} onChange={(e) => setPayoutCurrency(e.target.value)}>
                {(config?.currencies || []).map((c) => (
                  <option key={c.code} value={c.code}>
                    {c.code}
                  </option>
                ))}
              </select>
            </label>
            <div className="form-actions">
              <button type="submit" className="btn primary" disabled={upgrading}>
                {upgrading ? "Đang nâng cấp..." : "🚀 Xác nhận nâng cấp lên Người bán"}
              </button>
            </div>
          </form>
        </section>
      </div>
    );
  }

  const handleSaveSeller = async (e) => {
    e.preventDefault();
    if (!shopName.trim()) return;
    const code = ethers.encodeBytes32String(payoutCurrency);
    const receipt = await sendTx(
      profile ? "Cập nhật thông tin cửa hàng" : "Đăng ký cửa hàng mới",
      () =>
        profile
          ? contracts.market.updateSeller(shopName.trim(), shopCountry, code)
          : contracts.market.registerSeller(shopName.trim(), shopCountry, code)
    );
    if (receipt) setEditingProfile(false);
  };

  const handleListProduct = async (e) => {
    e.preventDefault();
    const dec = currencyDecimals[prodCurrency] ?? 0;
    const priceMinor = ethers.parseUnits(priceInput.trim() || "0", dec);
    const receipt = await sendTx(`Đăng sản phẩm "${title.trim()}"`, () =>
      contracts.market.listProduct(
        title.trim(),
        desc.trim(),
        icon,
        priceMinor,
        ethers.encodeBytes32String(prodCurrency),
        BigInt(stockInput || 0),
        instant
      )
    );
    if (receipt) {
      setTitle("");
      setDesc("");
      setPriceInput("");
      setStockInput("10");
      setInstant(false);
    }
  };

  const pendingEscrowCount = myOrders.filter((o) => o.status === "Paid" || o.status === "Shipped").length;
  const estPayoutFiat = profile
    ? convertMinor(profile.totalRevenue, "USD", profile.payoutCurrency, {
        ...rateTable,
        USD: { usd: 1, decimals: config.tokenDecimals },
      })
    : null;

  return (
    <div className="stack">
      {!profile?.registered || editingProfile ? (
        <section className="card">
          <div className="modal-head">
            <h2>{profile?.registered ? "✏️ Cập nhật cửa hàng" : "🏪 Đăng ký làm người bán xuyên biên giới"}</h2>
            {editingProfile && (
              <button className="link" onClick={() => setEditingProfile(false)}>
                Hủy
              </button>
            )}
          </div>
          <p className="muted">
            Bạn có thể niêm yết sản phẩm bằng nội tệ của mình và chọn loại tiền tệ nhận về qua off-ramp khi đơn hoàn tất.
          </p>
          <form className="form-grid" onSubmit={handleSaveSeller}>
            <label>
              <span>Tên cửa hàng</span>
              <input
                required
                placeholder="Ví dụ: Gốm sứ Bát Tràng"
                value={shopName}
                onChange={(e) => setShopName(e.target.value)}
              />
            </label>
            <label>
              <span>Quốc gia</span>
              <select value={shopCountry} onChange={(e) => setShopCountry(e.target.value)}>
                {Object.entries(COUNTRY).map(([code, c]) => (
                  <option key={code} value={code}>
                    {c.flag} {c.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              <span>Tiền tệ nhận off-ramp</span>
              <select value={payoutCurrency} onChange={(e) => setPayoutCurrency(e.target.value)}>
                {(config?.currencies || []).map((c) => (
                  <option key={c.code} value={c.code}>
                    {c.code}
                  </option>
                ))}
              </select>
            </label>
            <div className="form-actions">
              <button className="btn primary" type="submit">
                {profile?.registered ? "Lưu thay đổi" : "Đăng ký on-chain"}
              </button>
            </div>
          </form>
        </section>
      ) : (
        <>
          <section className="card seller-summary">
            <div className="seller-info">
              <div className="row-gap">
                <h2>🏪 {profile.name}</h2>
                <span className={`badge ${profile.active ? "status-completed" : "status-disputed"}`}>
                  {profile.active ? "Đang hoạt động" : "Đang bị khóa"}
                </span>
              </div>
              <div className="muted small">
                {countryLabel(profile.country)} · Tiền tệ off-ramp: <strong>{profile.payoutCurrency}</strong> · Ví:{" "}
                <span className="mono">{short(profile.address)}</span>{" "}
                <button className="link" onClick={() => setEditingProfile(true)}>
                  Sửa
                </button>
              </div>
            </div>
            <div className="hero-kpis">
              <div className="kpi-mini">
                <div className="kpi-label">Doanh thu đã nhận</div>
                <div className="kpi-val">{fmtToken(profile.totalRevenue, config.tokenDecimals)}</div>
                {estPayoutFiat !== null && (
                  <div className="small muted">≈ {fmtMajor(estPayoutFiat, profile.payoutCurrency)}</div>
                )}
              </div>
              <div className="kpi-mini">
                <div className="kpi-label">Đơn hoàn tất / Chờ xử lý</div>
                <div className="kpi-val">
                  {profile.completedOrders} / {pendingEscrowCount}
                </div>
              </div>
            </div>
          </section>

          <section className="card">
            <h3>➕ Đăng sản phẩm mới</h3>
            <form className="form-grid" onSubmit={handleListProduct}>
              <label>
                <span>Tên sản phẩm</span>
                <input required placeholder="Ví dụ: Cà phê Arabica Cầu Đất" value={title} onChange={(e) => setTitle(e.target.value)} />
              </label>
              <label>
                <span>Biểu tượng</span>
                <select value={icon} onChange={(e) => setIcon(e.target.value)}>
                  {EMOJIS.map((em) => (
                    <option key={em} value={em}>
                      {em}
                    </option>
                  ))}
                </select>
              </label>
              <label className="col-span-2">
                <span>Mô tả</span>
                <input placeholder="Mô tả ngắn về sản phẩm và vận chuyển..." value={desc} onChange={(e) => setDesc(e.target.value)} />
              </label>
              <label>
                <span>Giá niêm yết ({prodCurrency})</span>
                <input
                  required
                  type="number"
                  step="any"
                  min="0.01"
                  placeholder={prodCurrency === "VND" ? "350000" : "25.50"}
                  value={priceInput}
                  onChange={(e) => setPriceInput(e.target.value)}
                />
              </label>
              <label>
                <span>Tiền tệ niêm yết</span>
                <select value={prodCurrency} onChange={(e) => setProdCurrency(e.target.value)}>
                  {(config?.currencies || []).map((c) => (
                    <option key={c.code} value={c.code}>
                      {c.code}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                <span>Tồn kho</span>
                <input required type="number" min="0" value={stockInput} onChange={(e) => setStockInput(e.target.value)} />
              </label>
              <label className="checkbox-field">
                <input type="checkbox" checked={instant} onChange={(e) => setInstant(e.target.checked)} />
                <span>⚡ Hàng số (giải ngân tức thời, không qua escrow)</span>
              </label>
              <div className="form-actions">
                <button className="btn primary" type="submit" disabled={!profile.active}>
                  Đăng sản phẩm on-chain
                </button>
              </div>
            </form>
          </section>

          <section className="card">
            <h3>📋 Sản phẩm của cửa hàng ({myProducts.length})</h3>
            {myProducts.length === 0 ? (
              <p className="muted">Chưa có sản phẩm nào.</p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Sản phẩm</th>
                      <th>Giá niêm yết</th>
                      <th>Kho</th>
                      <th>Loại</th>
                      <th>Trạng thái</th>
                      <th>Thao tác</th>
                    </tr>
                  </thead>
                  <tbody>
                    {myProducts.map((p) => {
                      const pDec = currencyDecimals[p.currency] ?? 0;
                      const isEdit = editingProduct?.id === p.id;
                      return (
                        <tr key={p.id}>
                          <td className="mono">#{p.id}</td>
                          <td>
                            {p.imageUrl} <strong>{p.title}</strong>
                          </td>
                          <td>
                            {isEdit ? (
                              <input
                                type="number"
                                step="any"
                                className="input-xs"
                                value={editingProduct.price}
                                onChange={(e) =>
                                  setEditingProduct((x) => ({ ...x, price: e.target.value }))
                                }
                              />
                            ) : (
                              fmtFiat(p.price, p.currency, pDec)
                            )}
                          </td>
                          <td>
                            {isEdit ? (
                              <input
                                type="number"
                                className="input-xs"
                                value={editingProduct.stock}
                                onChange={(e) =>
                                  setEditingProduct((x) => ({ ...x, stock: e.target.value }))
                                }
                              />
                            ) : (
                              p.stock
                            )}
                          </td>
                          <td>{p.instant ? "⚡ Tức thời" : "🔒 Escrow"}</td>
                          <td>
                            <span className={`badge ${p.active ? "status-completed" : "neutral"}`}>
                              {p.active ? "Đang bán" : "Đã ẩn"}
                            </span>
                          </td>
                          <td>
                            {isEdit ? (
                              <div className="btn-row">
                                <button
                                  className="btn primary sm"
                                  onClick={async () => {
                                    const minor = ethers.parseUnits(String(editingProduct.price || 0), pDec);
                                    const ok = await sendTx(`Cập nhật SP #${p.id}`, () =>
                                      contracts.market.updateProduct(
                                        p.id,
                                        minor,
                                        BigInt(editingProduct.stock || 0),
                                        p.active
                                      )
                                    );
                                    if (ok) setEditingProduct(null);
                                  }}
                                >
                                  Lưu
                                </button>
                                <button className="btn ghost sm" onClick={() => setEditingProduct(null)}>
                                  Hủy
                                </button>
                              </div>
                            ) : (
                              <div className="btn-row">
                                <button
                                  className="btn ghost sm"
                                  onClick={() =>
                                    setEditingProduct({
                                      id: p.id,
                                      price: ethers.formatUnits(p.price, pDec),
                                      stock: p.stock,
                                    })
                                  }
                                >
                                  Sửa
                                </button>
                                <button
                                  className="btn ghost sm"
                                  onClick={() =>
                                    sendTx(
                                      p.active ? `Ẩn SP #${p.id}` : `Mở bán SP #${p.id}`,
                                      () => contracts.market.updateProduct(p.id, p.price, p.stock, !p.active)
                                    )
                                  }
                                >
                                  {p.active ? "Ẩn" : "Mở bán"}
                                </button>
                              </div>
                            )}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <section className="card">
            <h3>📬 Đơn hàng cần xử lý ({myOrders.length})</h3>
            {myOrders.length === 0 ? (
              <p className="muted">Chưa có đơn hàng nào.</p>
            ) : (
              <div className="stack-sm">
                {myOrders.map((o) => {
                  const pDec = currencyDecimals[o.currency] ?? 0;
                  return (
                    <div key={o.id} className="subcard">
                      <div className="order-head">
                        <div>
                          <span className="mono muted">#{o.id}</span>{" "}
                          <strong>{o.product?.title || `SP #${o.productId}`}</strong> × {o.quantity} · Khách:{" "}
                          <span className="mono small">{short(o.buyer)}</span>
                        </div>
                        <span className={`badge status-${o.status.toLowerCase()}`}>
                          {ORDER_STATUS_VI[o.status] || o.status}
                        </span>
                      </div>
                      <div className="small muted">
                        Giá trị: {fmtFiat(o.fiatAmount, o.currency, pDec)} · Thanh toán:{" "}
                        <strong>{fmtToken(o.tokenAmount, config.tokenDecimals)}</strong> (phí{" "}
                        {fmtToken(o.fee, config.tokenDecimals)})
                        {o.tracking && ` · Vận đơn: ${o.tracking}`}
                      </div>
                      {o.disputeReason && (
                        <div className="alert warn">Khiếu nại của khách: {o.disputeReason}</div>
                      )}

                      {o.status === "Paid" && (
                        <div className="inline-form">
                          <input
                            type="text"
                            placeholder="Nhập mã vận đơn (ví dụ: VNPOST-9988)..."
                            value={trackingDraft[o.id] || ""}
                            onChange={(e) => setTrackingDraft((d) => ({ ...d, [o.id]: e.target.value }))}
                          />
                          <button
                            className="btn primary sm"
                            disabled={!(trackingDraft[o.id] || "").trim()}
                            onClick={() =>
                              sendTx(`Giao hàng đơn #${o.id}`, () =>
                                contracts.market.markShipped(o.id, trackingDraft[o.id].trim())
                              )
                            }
                          >
                            🚚 Đánh dấu đã giao
                          </button>
                          <button
                            className="btn danger-outline sm"
                            onClick={() =>
                              sendTx(`Hoàn tiền đơn #${o.id}`, () => contracts.market.refundOrder(o.id))
                            }
                          >
                            ↩️ Hoàn tiền
                          </button>
                        </div>
                      )}

                      {o.status === "Shipped" && (
                        <div className="btn-row">
                          <button
                            className="btn primary sm"
                            onClick={() =>
                              sendTx(`Thu tiền đơn #${o.id}`, () => contracts.market.claimPayment(o.id))
                            }
                          >
                            💰 Thu tiền (Quá hạn xác nhận)
                          </button>
                          <button
                            className="btn danger-outline sm"
                            onClick={() =>
                              sendTx(`Hoàn tiền đơn #${o.id}`, () => contracts.market.refundOrder(o.id))
                            }
                          >
                            ↩️ Hoàn tiền
                          </button>
                        </div>
                      )}

                      {o.status === "Disputed" && (
                        <div className="btn-row">
                          <button
                            className="btn danger-outline sm"
                            onClick={() =>
                              sendTx(`Hoàn tiền đơn #${o.id}`, () => contracts.market.refundOrder(o.id))
                            }
                          >
                            ↩️ Đồng ý hoàn tiền cho khách
                          </button>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </section>

          <section className="card">
            <h3>🏦 Lịch sử chi trả Off-ramp về ngân hàng (Giả lập)</h3>
            {!payouts || payouts.length === 0 ? (
              <p className="muted">Chưa có giao dịch off-ramp nào cho cửa hàng này.</p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Mã Payout</th>
                      <th>Đơn hàng</th>
                      <th>USDC nhận</th>
                      <th>Quy đổi gộp</th>
                      <th>Phí Off-ramp (0.5%)</th>
                      <th>Thực nhận ngân hàng</th>
                      <th>Mã tham chiếu</th>
                      <th>Thời gian</th>
                    </tr>
                  </thead>
                  <tbody>
                    {payouts.map((p) => {
                      const dec = currencyDecimals[p.currency] ?? 0;
                      return (
                        <tr key={p.payoutId}>
                          <td className="mono">{p.payoutId}</td>
                          <td className="mono">#{p.orderId}</td>
                          <td>{fmtToken(p.tokenAmount, config.tokenDecimals)}</td>
                          <td>{fmtFiat(p.grossFiat, p.currency, dec)}</td>
                          <td>{fmtFiat(p.offrampFee, p.currency, dec)}</td>
                          <td>
                            <strong>{fmtFiat(p.netFiat, p.currency, dec)}</strong>
                          </td>
                          <td className="mono small">{p.bankRef}</td>
                          <td className="small muted">{new Date(p.requestedAt).toLocaleString("vi-VN")}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
