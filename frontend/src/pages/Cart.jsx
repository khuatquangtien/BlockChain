import { useEffect, useMemo, useState } from "react";
import { ethers } from "ethers";
import { useApp } from "../lib/AppContext";
import { useApi } from "../lib/api";
import {
  convertMinor,
  countryLabel,
  errMsg,
  fmtFiat,
  fmtMajor,
  fmtToken,
  short,
} from "../lib/format";

export default function Cart({ onGoShop, onGoOrders, onRequireLogin }) {
  const {
    config,
    contracts,
    user,
    signer,
    address,
    balance,
    currency,
    rateTable,
    currencyDecimals,
    tick,
    cart,
    updateCartQty,
    removeFromCart,
    clearCart,
    sendTx,
    toast,
  } = useApp();

  const { data: products } = useApi("/products?all=1", tick);
  const { data: stats } = useApi("/stats", tick);

  const [slippageBps, setSlippageBps] = useState(100); // 1.0%
  const [quotes, setQuotes] = useState({}); // productId -> { fiatAmount, tokenAmount, fee }
  const [quoteErr, setQuoteErr] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  // Ghép item trong giỏ với dữ liệu sản phẩm mới nhất từ blockchain
  const items = useMemo(() => {
    const map = new Map((products || []).map((p) => [p.id, p]));
    return cart
      .map((c) => {
        const p = map.get(c.productId);
        if (!p) return null;
        const isSelf = !!(address && address.toLowerCase() === p.seller.toLowerCase());
        const unavailable = !p.active || p.stock <= 0 || isSelf;
        const clampedQty = p.stock > 0 ? Math.min(c.qty, p.stock) : c.qty;
        return { ...c, qty: clampedQty, product: p, isSelf, unavailable };
      })
      .filter(Boolean);
  }, [cart, products, address]);

  const payableItems = useMemo(() => items.filter((i) => !i.unavailable), [items]);

  // Lấy báo giá on-chain từ Marketplace.quote() cho tất cả sản phẩm trong giỏ
  useEffect(() => {
    let cancel = false;
    async function loadQuotes() {
      if (!contracts || payableItems.length === 0) {
        setQuotes({});
        setQuoteErr(null);
        return;
      }
      try {
        setQuoteErr(null);
        const results = await Promise.all(
          payableItems.map(async (item) => {
            const [fiatAmount, tokenAmount, fee] = await contracts.market.quote(item.productId, item.qty);
            return [item.productId, { fiatAmount, tokenAmount, fee }];
          })
        );
        if (!cancel) setQuotes(Object.fromEntries(results));
      } catch (e) {
        if (!cancel) setQuoteErr(errMsg(e));
      }
    }
    loadQuotes();
    return () => {
      cancel = true;
    };
  }, [contracts, payableItems, tick]);

  const totals = useMemo(() => {
    let tokenTotal = 0n;
    let feeTotal = 0n;
    let convertedDisplay = 0;
    let hasConverted = true;

    for (const item of payableItems) {
      const q = quotes[item.productId];
      if (q) {
        tokenTotal += q.tokenAmount;
        feeTotal += q.fee;
      }
      const c = convertMinor(String(BigInt(item.product.price) * BigInt(item.qty)), item.product.currency, currency, rateTable);
      if (c === null) hasConverted = false;
      else convertedDisplay += c;
    }

    const maxTokenTotal = (tokenTotal * BigInt(10000 + slippageBps)) / 10000n;
    return {
      tokenTotal,
      feeTotal,
      maxTokenTotal,
      convertedDisplay: hasConverted ? convertedDisplay : null,
      ready: payableItems.length > 0 && payableItems.every((i) => !!quotes[i.productId]),
    };
  }, [payableItems, quotes, slippageBps, currency, rateTable]);

  const insufficientBalance = balance !== null && totals.tokenTotal > 0n && balance < totals.tokenTotal;

  const handleCheckoutAll = async () => {
    if (!user) {
      toast("info", "Vui lòng đăng nhập tài khoản để thanh toán giỏ hàng.");
      onRequireLogin?.();
      return;
    }
    if (!address || !signer) {
      toast(
        "error",
        "Tài khoản này chưa gắn ví ký giao dịch. Hãy đăng xuất và đăng ký/đăng nhập tài khoản có liên kết ví MetaMask (mạng Sepolia)."
      );
      return;
    }
    if (stats?.paused) {
      toast("error", "Sàn đang tạm dừng giao dịch.");
      return;
    }
    if (!totals.ready || payableItems.length === 0) return;
    if (insufficientBalance) {
      toast("error", "Số dư USDC không đủ. Hãy bấm nút Faucet trên thanh tiêu đề để nhận thêm mUSDC.");
      return;
    }

    setSubmitting(true);
    let paidCount = 0;
    try {
      // Bước 1: Approve USDC 1 lần cho tổng giỏ hàng
      const allowance = await contracts.token.allowance(address, config.addresses.marketplace);
      if (allowance < totals.maxTokenTotal) {
        const approveReceipt = await sendTx("Cấp quyền chi tiêu USDC (Approve)", () =>
          contracts.token.approve(config.addresses.marketplace, ethers.MaxUint256)
        );
        if (!approveReceipt) return;
      }

      // Bước 2: Thanh toán từng sản phẩm trong giỏ lên Smart Contract
      for (let idx = 0; idx < payableItems.length; idx++) {
        const item = payableItems[idx];
        const q = quotes[item.productId];
        const itemMaxToken = (q.tokenAmount * BigInt(10000 + slippageBps)) / 10000n;
        const label =
          payableItems.length > 1
            ? `Thanh toán (${idx + 1}/${payableItems.length}): ${item.product.title}`
            : item.product.instant
            ? `Thanh toán tức thời: ${item.product.title}`
            : `Thanh toán Escrow: ${item.product.title}`;

        const receipt = await sendTx(label, () =>
          contracts.market.checkout(item.productId, item.qty, itemMaxToken)
        );
        if (!receipt) break;

        paidCount++;
        removeFromCart(item.productId);
      }

      if (paidCount > 0) {
        toast("success", `Đã thanh toán thành công ${paidCount} sản phẩm bằng USDC!`);
        if (paidCount === payableItems.length) {
          onGoOrders?.();
        }
      }
    } catch (e) {
      toast("error", errMsg(e));
    } finally {
      setSubmitting(false);
    }
  };

  if (cart.length === 0) {
    return (
      <div className="card empty stack-sm">
        <h2>🛒 Giỏ hàng của bạn đang trống</h2>
        <p className="muted">Hãy chọn sản phẩm yêu thích từ cửa hàng để thêm vào giỏ và thanh toán bằng USDC.</p>
        <div>
          <button className="btn primary" onClick={onGoShop}>
            🛍️ Khám phá cửa hàng ngay
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="stack">
      <div className="page-head">
        <div>
          <h2>🛒 Giỏ hàng ({items.reduce((s, i) => s + i.qty, 0)} sản phẩm)</h2>
          <p className="muted small">Kiểm tra lại số lượng, báo giá tỷ giá Chainlink Oracle và tiến hành thanh toán bằng USDC.</p>
        </div>
        <div className="btn-row">
          <button className="btn ghost sm" onClick={onGoShop} disabled={submitting}>
            ← Tiếp tục mua sắm
          </button>
          <button className="btn danger-outline sm" onClick={clearCart} disabled={submitting}>
            Xóa giỏ hàng
          </button>
        </div>
      </div>

      {stats?.paused && <div className="alert error">Sàn đang tạm dừng giao dịch bởi quản trị viên.</div>}
      {quoteErr && <div className="alert error">{quoteErr}</div>}

      <div className="cart-layout">
        {/* Danh sách sản phẩm trong giỏ */}
        <section className="stack-sm">
          {items.map((item) => {
            const p = item.product;
            const pDec = currencyDecimals[p.currency] ?? 0;
            const q = quotes[item.productId];
            const lineNative = (BigInt(p.price) * BigInt(item.qty)).toString();
            const lineConv = convertMinor(lineNative, p.currency, currency, rateTable);

            return (
              <article key={p.id} className={`card cart-item ${item.unavailable ? "cart-item-disabled" : ""}`}>
                <div className="cart-item-main">
                  <div className="product-icon">{p.imageUrl || "📦"}</div>
                  <div className="cart-item-info">
                    <div className="cart-item-head">
                      <h3>{p.title}</h3>
                      <span className={`badge ${p.instant ? "instant" : "escrow"}`}>
                        {p.instant ? "⚡ Thanh toán tức thời" : "🔒 Escrow bảo vệ"}
                      </span>
                    </div>
                    <div className="small muted">
                      {p.sellerInfo?.name || short(p.seller)} · {countryLabel(p.sellerInfo?.country)} · Kho còn: {p.stock}
                    </div>
                    {item.isSelf && <div className="small error">Không thể tự mua sản phẩm của chính bạn.</div>}
                    {!p.active && <div className="small error">Sản phẩm hiện đã ngừng bán.</div>}
                    {p.stock <= 0 && <div className="small error">Sản phẩm đã hết hàng.</div>}
                  </div>
                </div>

                <div className="cart-item-footer">
                  <div className="qty-control">
                    <button
                      type="button"
                      className="btn ghost sm"
                      disabled={submitting || item.qty <= 1}
                      onClick={() => updateCartQty(p.id, item.qty - 1, p.stock)}
                    >
                      −
                    </button>
                    <input
                      type="number"
                      className="qty-input"
                      min={1}
                      max={Math.max(1, p.stock)}
                      value={item.qty}
                      disabled={submitting || item.unavailable}
                      onChange={(e) => updateCartQty(p.id, Number(e.target.value) || 1, p.stock)}
                    />
                    <button
                      type="button"
                      className="btn ghost sm"
                      disabled={submitting || item.qty >= p.stock}
                      onClick={() => updateCartQty(p.id, item.qty + 1, p.stock)}
                    >
                      +
                    </button>
                  </div>

                  <div className="cart-item-price">
                    <div className="price-native">{fmtFiat(lineNative, p.currency, pDec)}</div>
                    <div className="small muted">
                      {currency !== p.currency && lineConv !== null && <span>≈ {fmtMajor(lineConv, currency)} · </span>}
                      <span className="usdc-est">
                        {q ? fmtToken(q.tokenAmount, config.tokenDecimals, 4) : "Đang báo giá..."}
                      </span>
                    </div>
                  </div>

                  <button
                    type="button"
                    className="btn danger-outline sm"
                    disabled={submitting}
                    onClick={() => removeFromCart(p.id)}
                  >
                    Xóa
                  </button>
                </div>
              </article>
            );
          })}
        </section>

        {/* Bảng tổng kết & Thanh toán */}
        <aside className="card cart-summary stack-sm">
          <h3>💳 Tóm tắt thanh toán</h3>

          <label className="auth-field">
            <span>Biên độ chống trượt giá (Slippage)</span>
            <select value={slippageBps} onChange={(e) => setSlippageBps(Number(e.target.value))} disabled={submitting}>
              <option value={50}>0.5%</option>
              <option value={100}>1.0% (Khuyên dùng)</option>
              <option value={300}>3.0%</option>
            </select>
          </label>

          <div className="quote-box">
            <div className="quote-row">
              <span>Số mặt hàng thanh toán</span>
              <strong>{payableItems.length} mặt hàng</strong>
            </div>
            {totals.convertedDisplay !== null && (
              <div className="quote-row">
                <span>Quy đổi tham khảo ({currency})</span>
                <span>≈ {fmtMajor(totals.convertedDisplay, currency)}</span>
              </div>
            )}
            <div className="quote-row highlight">
              <span>Tổng thanh toán USDC</span>
              <strong>{totals.ready ? fmtToken(totals.tokenTotal, config.tokenDecimals, 4) : "Đang tính..."}</strong>
            </div>
            <div className="quote-row small muted">
              <span>Phí sàn (tính trên USDC)</span>
              <span>{totals.ready ? fmtToken(totals.feeTotal, config.tokenDecimals, 4) : "—"}</span>
            </div>
            <div className="quote-row small muted">
              <span>Mức tối đa chấp nhận (kèm slippage)</span>
              <span>{totals.ready ? fmtToken(totals.maxTokenTotal, config.tokenDecimals, 4) : "—"}</span>
            </div>
            {user && (
              <div className="quote-row small">
                <span>Số dư ví hiện tại</span>
                <strong className={insufficientBalance ? "error" : ""}>
                  {balance !== null ? fmtToken(balance, config.tokenDecimals, 4) : "…"}
                </strong>
              </div>
            )}
          </div>

          {insufficientBalance && (
            <div className="alert warn">
              Số dư mUSDC không đủ. Bấm nút <strong>🚰 Faucet</strong> trên thanh tiêu đề để nhận thêm 1.000 mUSDC thử nghiệm.
            </div>
          )}

          {!user ? (
            <button className="btn primary full" onClick={onRequireLogin}>
              👤 Đăng nhập để thanh toán
            </button>
          ) : (
            <button
              className="btn primary full"
              disabled={submitting || !totals.ready || payableItems.length === 0 || !!quoteErr || stats?.paused || insufficientBalance}
              onClick={handleCheckoutAll}
            >
              {submitting
                ? "Đang gửi giao dịch lên Blockchain..."
                : `Thanh toán & Mua ngay (${fmtToken(totals.tokenTotal, config.tokenDecimals, 2)})`}
            </button>
          )}

          <p className="small muted">
            Hệ thống sẽ tự động cấp quyền USDC (nếu cần) và thực hiện giao dịch on-chain. Hàng số được giải ngân tức thời; hàng vật lý được khóa an toàn trong Escrow.
          </p>
        </aside>
      </div>
    </div>
  );
}
