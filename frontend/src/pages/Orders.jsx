import { useMemo, useState } from "react";
import { useApp } from "../lib/AppContext";
import { useApi } from "../lib/api";
import {
  ORDER_STATUS_VI,
  countryLabel,
  errMsg,
  fmtDuration,
  fmtFiat,
  fmtTime,
  fmtToken,
  short,
} from "../lib/format";

const STATUS_FILTERS = [
  { id: "ALL", label: "Tất cả" },
  { id: "Paid", label: "Đã thanh toán" },
  { id: "Shipped", label: "Đang giao" },
  { id: "Completed", label: "Hoàn tất" },
  { id: "Disputed", label: "Khiếu nại" },
  { id: "Refunded", label: "Đã hoàn tiền" },
  { id: "Resolved", label: "Đã phân xử" },
];

export default function Orders() {
  const { config, contracts, readProvider, address, currencyDecimals, tick, refresh, sendTx, toast } = useApp();
  const { data: orders, error } = useApi("/orders", tick);
  const { data: stats } = useApi("/stats", tick);

  const [scope, setScope] = useState("mine"); // mine | all
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [disputeDraft, setDisputeDraft] = useState({}); // orderId -> string | undefined

  const filtered = useMemo(() => {
    return (orders || []).filter((o) => {
      if (scope === "mine" && address && o.buyer.toLowerCase() !== address.toLowerCase()) return false;
      if (statusFilter !== "ALL" && o.status !== statusFilter) return false;
      return true;
    });
  }, [orders, scope, statusFilter, address]);

  const fastForward = async (days) => {
    try {
      await readProvider.send("evm_increaseTime", [days * 86400]);
      await readProvider.send("evm_mine", []);
      toast("success", `Đã tua nhanh +${days} ngày trên mạng local.`);
      refresh();
    } catch (e) {
      toast("error", errMsg(e));
    }
  };

  return (
    <div className="stack">
      <div className="page-head">
        <div>
          <h2>📦 Theo dõi đơn hàng & Escrow</h2>
          <p className="muted">
            Tiền thanh toán được khóa trong smart contract cho tới khi nhận hàng.{" "}
            {stats && (
              <span>
                Hạn giao hàng: <strong>{fmtDuration(stats.shippingWindow)}</strong> · Hạn tự động giải ngân:{" "}
                <strong>{fmtDuration(stats.confirmWindow)}</strong>.
              </span>
            )}
          </p>
        </div>
      </div>

      {config?.isLocal && (
        <div className="card demo-bar">
          <div>
            <strong>⏩ Tua nhanh thời gian trên mạng local (Demo)</strong>
            <div className="small muted">Dùng để thử chức năng hủy đơn quá hạn giao hoặc người bán thu tiền quá hạn xác nhận.</div>
          </div>
          <div className="btn-row">
            <button className="btn ghost sm" onClick={() => fastForward(8)}>
              +8 ngày (quá hạn giao)
            </button>
            <button className="btn ghost sm" onClick={() => fastForward(15)}>
              +15 ngày (quá hạn xác nhận)
            </button>
          </div>
        </div>
      )}

      <section className="card toolbar">
        <div className="btn-row">
          <button className={`btn sm ${scope === "mine" ? "primary" : "ghost"}`} onClick={() => setScope("mine")}>
            Đơn mua của tôi
          </button>
          <button className={`btn sm ${scope === "all" ? "primary" : "ghost"}`} onClick={() => setScope("all")}>
            Tất cả đơn trên sàn ({orders?.length ?? 0})
          </button>
        </div>
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          {STATUS_FILTERS.map((s) => (
            <option key={s.id} value={s.id}>
              {s.label}
            </option>
          ))}
        </select>
      </section>

      {error && <div className="alert error">{error}</div>}

      {!orders ? (
        <div className="card empty">Đang tải danh sách đơn hàng...</div>
      ) : filtered.length === 0 ? (
        <div className="card empty">
          {scope === "mine"
            ? "Ví hiện tại chưa có đơn mua nào. Bạn có thể chuyển sang 'Tất cả đơn trên sàn' hoặc mua hàng ở tab Cửa hàng."
            : "Không có đơn hàng nào khớp bộ lọc."}
        </div>
      ) : (
        <div className="stack">
          {filtered.map((o) => {
            const pDec = currencyDecimals[o.currency] ?? 0;
            const isBuyer = address && address.toLowerCase() === o.buyer.toLowerCase();
            const rateNum = Number(o.usdRate) / 10 ** o.usdRateDecimals;
            const disputeOpen = disputeDraft[o.id] !== undefined;

            return (
              <article key={o.id} className="card order-card">
                <div className="order-head">
                  <div>
                    <div className="order-title">
                      <span className="mono muted">#{o.id}</span>{" "}
                      <span>{o.product?.imageUrl || "📦"}</span>{" "}
                      <strong>{o.product?.title || `Sản phẩm #${o.productId}`}</strong>
                      <span className="muted"> × {o.quantity}</span>
                    </div>
                    <div className="small muted">
                      Tạo lúc {fmtTime(o.createdAt)}
                      {o.shippedAt > 0 && ` · Giao lúc ${fmtTime(o.shippedAt)}`}
                    </div>
                  </div>
                  <span className={`badge status-${o.status.toLowerCase()}`}>
                    {ORDER_STATUS_VI[o.status] || o.status}
                  </span>
                </div>

                <div className="order-grid">
                  <div>
                    <div className="label">Người mua</div>
                    <div className="mono small">{short(o.buyer)}</div>
                  </div>
                  <div>
                    <div className="label">Người bán</div>
                    <div>
                      {o.sellerInfo?.name || short(o.seller)}{" "}
                      <span className="small muted">{countryLabel(o.sellerInfo?.country)}</span>
                    </div>
                  </div>
                  <div>
                    <div className="label">Giá niêm yết</div>
                    <div>{fmtFiat(o.fiatAmount, o.currency, pDec)}</div>
                  </div>
                  <div>
                    <div className="label">Tỉ giá Oracle lúc mua</div>
                    <div className="mono small">
                      1 {o.currency} = {rateNum.toFixed(6)} USD
                    </div>
                  </div>
                  <div>
                    <div className="label">Đã trả USDC</div>
                    <strong>{fmtToken(o.tokenAmount, config.tokenDecimals, 4)}</strong>
                  </div>
                  <div>
                    <div className="label">Phí sàn</div>
                    <div>{fmtToken(o.fee, config.tokenDecimals, 4)}</div>
                  </div>
                  {o.tracking && (
                    <div>
                      <div className="label">Mã vận đơn</div>
                      <div className="mono small">{o.tracking}</div>
                    </div>
                  )}
                  {o.payoutId && (
                    <div>
                      <div className="label">Off-ramp Payout</div>
                      <div className="mono small">{o.payoutId}</div>
                    </div>
                  )}
                </div>

                {o.disputeReason && (
                  <div className="alert warn">
                    <strong>Lý do khiếu nại:</strong> {o.disputeReason}
                  </div>
                )}

                {o.timeline?.length > 0 && (
                  <div className="timeline">
                    {o.timeline.map((ev, idx) => (
                      <div key={idx} className="timeline-item">
                        <span className="dot" />
                        <span className="mono small">{ev.type}</span>
                        <span className="small muted">Block #{ev.block}</span>
                        {ev.type === "OfframpPayout" && ev.data?.payoutId && (
                          <span className="small">
                            → Chi trả {ev.data.netFiat} {ev.data.currency} ({ev.data.bankRef})
                          </span>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {isBuyer && (o.status === "Paid" || o.status === "Shipped") && (
                  <div className="order-actions">
                    <div className="btn-row">
                      <button
                        className="btn primary sm"
                        onClick={() =>
                          sendTx(`Xác nhận đã nhận đơn #${o.id}`, () => contracts.market.confirmDelivery(o.id))
                        }
                      >
                        ✅ Đã nhận hàng (Giải ngân)
                      </button>
                      <button
                        className="btn ghost sm"
                        onClick={() =>
                          setDisputeDraft((d) => ({ ...d, [o.id]: disputeOpen ? undefined : "" }))
                        }
                      >
                        ⚠️ Khiếu nại
                      </button>
                      {o.status === "Paid" && (
                        <button
                          className="btn danger-outline sm"
                          onClick={() =>
                            sendTx(`Hủy đơn quá hạn #${o.id}`, () => contracts.market.cancelOrder(o.id))
                          }
                        >
                          ↩️ Hủy đơn (Quá hạn giao)
                        </button>
                      )}
                    </div>

                    {disputeOpen && (
                      <div className="inline-form">
                        <input
                          type="text"
                          placeholder="Nhập lý do khiếu nại (ví dụ: Hàng hỏng, sai mô tả)..."
                          value={disputeDraft[o.id]}
                          onChange={(e) => setDisputeDraft((d) => ({ ...d, [o.id]: e.target.value }))}
                        />
                        <button
                          className="btn danger sm"
                          disabled={!disputeDraft[o.id]?.trim()}
                          onClick={async () => {
                            const ok = await sendTx(`Mở khiếu nại đơn #${o.id}`, () =>
                              contracts.market.openDispute(o.id, disputeDraft[o.id].trim())
                            );
                            if (ok) setDisputeDraft((d) => ({ ...d, [o.id]: undefined }));
                          }}
                        >
                          Gửi khiếu nại
                        </button>
                      </div>
                    )}
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
