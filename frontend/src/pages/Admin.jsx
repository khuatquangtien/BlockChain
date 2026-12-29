import { useEffect, useMemo, useState } from "react";
import { useApp } from "../lib/AppContext";
import { useApi } from "../lib/api";
import { countryLabel, fmtDuration, fmtTime, fmtToken, short } from "../lib/format";

export default function Admin() {
  const { config, contracts, address, isAdmin, tick, sendTx } = useApp();
  const { data: stats } = useApi("/stats", tick);
  const { data: orders } = useApi("/orders", tick);
  const { data: sellers } = useApi("/sellers", tick);
  const { data: activity } = useApi("/activity?limit=30", tick);

  const canAdmin =
    isAdmin || !!(address && stats?.owner && address.toLowerCase() === stats.owner.toLowerCase());

  const disputedOrders = useMemo(
    () => (orders || []).filter((o) => o.status === "Disputed"),
    [orders]
  );

  const [refundPct, setRefundPct] = useState({}); // orderId -> 0..100
  const [feePctInput, setFeePctInput] = useState("");
  const [feeRecipientInput, setFeeRecipientInput] = useState("");
  const [shipDaysInput, setShipDaysInput] = useState("");
  const [confirmDaysInput, setConfirmDaysInput] = useState("");

  useEffect(() => {
    if (!stats) return;
    setFeePctInput((stats.feeBps / 100).toString());
    setFeeRecipientInput(stats.feeRecipient);
    setShipDaysInput(Math.round(stats.shippingWindow / 86400).toString());
    setConfirmDaysInput(Math.round(stats.confirmWindow / 86400).toString());
  }, [stats]);

  return (
    <div className="stack">
      <div className="page-head">
        <div>
          <h2>🛡️ Bảng điều khiển Quản trị sàn</h2>
          <p className="muted">
            Admin hợp đồng: <span className="mono">{stats ? short(stats.owner) : "…"}</span>{" "}
            {!canAdmin && config?.isLocal && (
              <span className="warn-text">(Đang xem bằng ví thường — chọn "Admin sàn (#0)" ở góc trên để thực hiện thao tác quản trị)</span>
            )}
          </p>
        </div>
      </div>

      {stats && (
        <section className="grid kpis">
          <div className="card kpi">
            <div className="kpi-label">Tổng khối lượng</div>
            <div className="kpi-val">{fmtToken(stats.totalVolume, config.tokenDecimals)}</div>
          </div>
          <div className="card kpi">
            <div className="kpi-label">Tiền đang giữ Escrow</div>
            <div className="kpi-val">{fmtToken(stats.escrowBalance, config.tokenDecimals)}</div>
          </div>
          <div className="card kpi">
            <div className="kpi-label">Tổng phí sàn thu được</div>
            <div className="kpi-val">{fmtToken(stats.totalFees, config.tokenDecimals)}</div>
          </div>
          <div className="card kpi">
            <div className="kpi-label">Trạng thái hợp đồng</div>
            <div className="kpi-val">
              <span className={`badge ${stats.paused ? "status-disputed" : "status-completed"}`}>
                {stats.paused ? "Đã tạm dừng" : "Đang hoạt động"}
              </span>
            </div>
          </div>
        </section>
      )}

      <section className="card">
        <h3>⚖️ Phân xử khiếu nại ({disputedOrders.length})</h3>
        {disputedOrders.length === 0 ? (
          <p className="muted">Hiện không có đơn hàng nào đang khiếu nại.</p>
        ) : (
          <div className="stack-sm">
            {disputedOrders.map((o) => {
              const pct = refundPct[o.id] ?? 50;
              const refundBps = BigInt(pct * 100);
              const total = BigInt(o.tokenAmount);
              const buyerRefund = (total * refundBps) / 10000n;
              const sellerGross = total - buyerRefund;
              const fee = (sellerGross * BigInt(stats?.feeBps || 0)) / 10000n;
              const sellerNet = sellerGross - fee;

              return (
                <div key={o.id} className="subcard">
                  <div className="order-head">
                    <div>
                      <strong>
                        Đơn #{o.id} – {o.product?.title}
                      </strong>
                      <div className="small muted">
                        Khách: <span className="mono">{short(o.buyer)}</span> · Người bán:{" "}
                        {o.sellerInfo?.name || short(o.seller)} · Giá trị:{" "}
                        <strong>{fmtToken(o.tokenAmount, config.tokenDecimals)}</strong>
                      </div>
                    </div>
                    <span className="badge status-disputed">Đang khiếu nại</span>
                  </div>

                  <div className="alert warn">
                    <strong>Lý do:</strong> {o.disputeReason || "Không ghi rõ"}
                  </div>

                  <div className="dispute-controls">
                    <label>
                      <span>Tỷ lệ hoàn tiền cho khách: <strong>{pct}%</strong></span>
                      <input
                        type="range"
                        min={0}
                        max={100}
                        step={5}
                        value={pct}
                        onChange={(e) => setRefundPct((r) => ({ ...r, [o.id]: Number(e.target.value) }))}
                      />
                    </label>
                    <div className="small muted">
                      Hoàn khách: <strong>{fmtToken(buyerRefund, config.tokenDecimals, 4)}</strong> · Trả người bán:{" "}
                      <strong>{fmtToken(sellerNet, config.tokenDecimals, 4)}</strong> · Phí sàn:{" "}
                      <strong>{fmtToken(fee, config.tokenDecimals, 4)}</strong>
                    </div>
                    <button
                      className="btn primary sm"
                      disabled={!canAdmin}
                      onClick={() =>
                        sendTx(`Phân xử đơn #${o.id} (hoàn ${pct}%)`, () =>
                          contracts.market.resolveDispute(o.id, refundBps)
                        )
                      }
                    >
                      ⚖️ Phân xử on-chain
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {stats && (
        <section className="card">
          <h3>⚙️ Tham số hợp đồng Marketplace</h3>
          <div className="admin-forms">
            <div className="subcard">
              <h4>Phí sàn & ví nhận phí</h4>
              <div className="form-grid">
                <label>
                  <span>Phí sàn (%, tối đa 10%)</span>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    max="10"
                    value={feePctInput}
                    onChange={(e) => setFeePctInput(e.target.value)}
                  />
                </label>
                <label>
                  <span>Địa chỉ nhận phí (Treasury)</span>
                  <input
                    className="mono"
                    value={feeRecipientInput}
                    onChange={(e) => setFeeRecipientInput(e.target.value)}
                  />
                </label>
              </div>
              <button
                className="btn primary sm"
                disabled={!canAdmin}
                onClick={() =>
                  sendTx("Cập nhật phí sàn", () =>
                    contracts.market.setFee(Math.round(Number(feePctInput) * 100), feeRecipientInput.trim())
                  )
                }
              >
                Cập nhật phí
              </button>
            </div>

            <div className="subcard">
              <h4>Thời hạn giao hàng & xác nhận</h4>
              <div className="form-grid">
                <label>
                  <span>Hạn giao hàng (ngày) — hiện tại {fmtDuration(stats.shippingWindow)}</span>
                  <input type="number" min="1" value={shipDaysInput} onChange={(e) => setShipDaysInput(e.target.value)} />
                </label>
                <label>
                  <span>Hạn khách xác nhận (ngày) — hiện tại {fmtDuration(stats.confirmWindow)}</span>
                  <input
                    type="number"
                    min="1"
                    value={confirmDaysInput}
                    onChange={(e) => setConfirmDaysInput(e.target.value)}
                  />
                </label>
              </div>
              <div className="btn-row">
                <button
                  className="btn primary sm"
                  disabled={!canAdmin}
                  onClick={() =>
                    sendTx("Cập nhật thời hạn escrow", () =>
                      contracts.market.setWindows(
                        BigInt(Number(shipDaysInput) * 86400),
                        BigInt(Number(confirmDaysInput) * 86400)
                      )
                    )
                  }
                >
                  Cập nhật thời hạn
                </button>
                <button
                  className={`btn sm ${stats.paused ? "primary" : "danger"}`}
                  disabled={!canAdmin}
                  onClick={() =>
                    sendTx(stats.paused ? "Mở lại sàn" : "Tạm dừng sàn", () =>
                      stats.paused ? contracts.market.unpause() : contracts.market.pause()
                    )
                  }
                >
                  {stats.paused ? "▶ Mở lại sàn" : "⏸ Tạm dừng sàn"}
                </button>
              </div>
            </div>
          </div>
        </section>
      )}

      <section className="card">
        <h3>🏪 Danh sách người bán ({sellers?.length ?? 0})</h3>
        {!sellers || sellers.length === 0 ? (
          <p className="muted">Chưa có người bán nào.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Cửa hàng</th>
                  <th>Quốc gia</th>
                  <th>Ví</th>
                  <th>Off-ramp</th>
                  <th>Đơn hoàn tất</th>
                  <th>Doanh thu</th>
                  <th>Trạng thái</th>
                  <th>Thao tác</th>
                </tr>
              </thead>
              <tbody>
                {sellers.map((s) => (
                  <tr key={s.address}>
                    <td>
                      <strong>{s.name}</strong>
                    </td>
                    <td>{countryLabel(s.country)}</td>
                    <td className="mono small">{short(s.address)}</td>
                    <td>{s.payoutCurrency}</td>
                    <td>{s.completedOrders}</td>
                    <td>{fmtToken(s.totalRevenue, config.tokenDecimals)}</td>
                    <td>
                      <span className={`badge ${s.active ? "status-completed" : "status-disputed"}`}>
                        {s.active ? "Hoạt động" : "Bị khóa"}
                      </span>
                    </td>
                    <td>
                      <button
                        className="btn ghost sm"
                        disabled={!canAdmin}
                        onClick={() =>
                          sendTx(`${s.active ? "Khóa" : "Mở khóa"} ${s.name}`, () =>
                            contracts.market.setSellerActive(s.address, !s.active)
                          )
                        }
                      >
                        {s.active ? "Khóa" : "Mở khóa"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="card">
        <h3>📡 Nhật ký sự kiện Blockchain & Off-ramp</h3>
        {!activity || activity.length === 0 ? (
          <p className="muted">Chưa có sự kiện nào.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Sự kiện</th>
                  <th>Block</th>
                  <th>Đơn</th>
                  <th>Tx Hash</th>
                  <th>Thời gian</th>
                </tr>
              </thead>
              <tbody>
                {activity.map((ev, i) => (
                  <tr key={i}>
                    <td>
                      <span className="badge neutral">{ev.type}</span>
                    </td>
                    <td className="mono small">#{ev.block}</td>
                    <td className="mono small">{ev.orderId ? `#${ev.orderId}` : "—"}</td>
                    <td className="mono small">{ev.txHash ? short(ev.txHash) : "—"}</td>
                    <td className="small muted">{fmtTime(ev.timestamp)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
