import { useEffect, useState } from "react";
import { ethers } from "ethers";
import { useApp } from "../lib/AppContext";
import { fmtMajor, fmtTime, fmtToken, short, errMsg } from "../lib/format";

export default function Oracle() {
  const { config, rates, contracts, currencyDecimals, isAdmin, sendTx, toast } = useApp();
  const canSimulate = !!(config?.isLocal && isAdmin);
  const [drafts, setDrafts] = useState({}); // key -> string

  const [calcAmount, setCalcAmount] = useState("2500000");
  const [calcCurrency, setCalcCurrency] = useState("VND");
  const [onchainUsdc, setOnchainUsdc] = useState(null);
  const [onchainConv, setOnchainConv] = useState({});

  useEffect(() => {
    let cancel = false;
    async function compute() {
      if (!contracts || !config?.currencies?.length) return;
      const amtStr = calcAmount.trim();
      if (!amtStr || Number(amtStr) <= 0) {
        setOnchainUsdc(null);
        setOnchainConv({});
        return;
      }
      try {
        const dec = currencyDecimals[calcCurrency] ?? 0;
        const minor = ethers.parseUnits(amtStr, dec);
        const fromB32 = ethers.encodeBytes32String(calcCurrency);
        const tokenAmt = await contracts.converter.fiatToToken(fromB32, minor);

        const entries = await Promise.all(
          config.currencies.map(async (c) => {
            const val =
              c.code === calcCurrency
                ? minor
                : await contracts.converter.convertFiat(fromB32, ethers.encodeBytes32String(c.code), minor);
            return [c.code, val];
          })
        );
        if (cancel) return;
        setOnchainUsdc(tokenAmt);
        setOnchainConv(Object.fromEntries(entries));
      } catch (e) {
        if (!cancel) toast("error", errMsg(e));
      }
    }
    compute();
    return () => {
      cancel = true;
    };
  }, [contracts, config, calcAmount, calcCurrency, currencyDecimals, rates, toast]);

  const updateFeed = (label, address, feedDecimals, newUsdPrice) => {
    const answer = ethers.parseUnits(String(newUsdPrice).trim(), feedDecimals);
    return sendTx(`Cập nhật Oracle ${label}`, () => contracts.feed(address).updateAnswer(answer));
  };

  const sc = rates?.stablecoin;

  return (
    <div className="stack">
      <section className="card">
        <h2>📈 Oracle tỷ giá Chainlink Price Feeds</h2>
        <p className="muted">
          Hợp đồng <code className="mono">PriceConverter.sol</code> đọc trực tiếp hàm{" "}
          <code className="mono">latestRoundData()</code> chuẩn <code className="mono">AggregatorV3Interface</code>{" "}
          (kèm kiểm tra giá dương, round hoàn chỉnh và thời gian hết hạn <code className="mono">maxStaleness</code>).
          Công thức on-chain:{" "}
          <code className="mono">số USDC = số tiền fiat × giá(CUR/USD) / giá(USDC/USD)</code>.
        </p>
      </section>

      <section className="card">
        <h3>📊 Danh sách Price Feed đang hoạt động</h3>
        {!rates ? (
          <p className="muted">Đang tải dữ liệu tỷ giá...</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Cặp tỷ giá</th>
                  <th>Địa chỉ Feed</th>
                  <th>Nguồn</th>
                  <th>Giá (USD)</th>
                  <th>Quy đổi tham khảo</th>
                  <th>Cập nhật lúc</th>
                  {canSimulate && <th>Mô phỏng biến động tỷ giá</th>}
                </tr>
              </thead>
              <tbody>
                {sc && (
                  <tr>
                    <td>
                      <strong>USDC / USD</strong>
                    </td>
                    <td className="mono small">{short(config.feeds?.USDC?.address)}</td>
                    <td>
                      <span className={`badge ${sc.mock ? "warn" : "status-completed"}`}>
                        {sc.mock ? "MockV3Aggregator" : "Chainlink Live"}
                      </span>
                    </td>
                    <td className="mono">
                      ${(Number(sc.price) / 10 ** sc.feedDecimals).toFixed(4)}
                    </td>
                    <td className="small muted">Neo giá stablecoin (chống depeg)</td>
                    <td className="small muted">{fmtTime(sc.updatedAt)}</td>
                    {canSimulate && (
                      <td>
                        {sc.mock && (
                          <div className="btn-row">
                            <input
                              type="number"
                              step="0.01"
                              className="input-xs"
                              placeholder="1.00"
                              value={drafts.USDC ?? ""}
                              onChange={(e) => setDrafts((d) => ({ ...d, USDC: e.target.value }))}
                            />
                            <button
                              className="btn ghost sm"
                              disabled={!drafts.USDC}
                              onClick={() =>
                                updateFeed("USDC/USD", config.feeds.USDC.address, sc.feedDecimals, drafts.USDC)
                              }
                            >
                              Đặt
                            </button>
                            <button
                              className="btn ghost sm"
                              onClick={() => updateFeed("USDC depeg 0.97$", config.feeds.USDC.address, sc.feedDecimals, "0.97")}
                            >
                              Depeg 0.97$
                            </button>
                            <button
                              className="btn ghost sm"
                              onClick={() => updateFeed("USDC về 1.00$", config.feeds.USDC.address, sc.feedDecimals, "1.00")}
                            >
                              1.00$
                            </button>
                          </div>
                        )}
                      </td>
                    )}
                  </tr>
                )}

                {rates.rates.map((r) => {
                  const usdVal = Number(r.price) / 10 ** r.feedDecimals;
                  const inv = usdVal > 0 ? 1 / usdVal : 0;
                  const feedAddr = config.feeds?.[r.code]?.address;
                  return (
                    <tr key={r.code}>
                      <td>
                        <strong>{r.description || `${r.code} / USD`}</strong>
                      </td>
                      <td className="mono small">{feedAddr ? short(feedAddr) : "Gốc USD"}</td>
                      <td>
                        {r.code === "USD" ? (
                          <span className="badge neutral">Đơn vị gốc</span>
                        ) : (
                          <span className={`badge ${r.mock ? "warn" : "status-completed"}`}>
                            {r.mock ? "MockV3Aggregator" : "Chainlink Live"}
                          </span>
                        )}
                      </td>
                      <td className="mono">${usdVal.toFixed(6)}</td>
                      <td className="small">
                        {r.code === "USD" ? "1 USD = 1.00 USD" : `1 USD = ${inv.toLocaleString("en-US", { maximumFractionDigits: 2 })} ${r.code}`}
                      </td>
                      <td className="small muted">{fmtTime(r.updatedAt)}</td>
                      {canSimulate && (
                        <td>
                          {r.mock && feedAddr && (
                            <div className="btn-row">
                              <input
                                type="number"
                                step="any"
                                className="input-xs"
                                placeholder={usdVal.toFixed(5)}
                                value={drafts[r.code] ?? ""}
                                onChange={(e) => setDrafts((d) => ({ ...d, [r.code]: e.target.value }))}
                              />
                              <button
                                className="btn ghost sm"
                                disabled={!drafts[r.code]}
                                onClick={() =>
                                  updateFeed(`${r.code}/USD`, feedAddr, r.feedDecimals, drafts[r.code])
                                }
                              >
                                Cập nhật
                              </button>
                              {r.code === "VND" && (
                                <button
                                  className="btn ghost sm"
                                  onClick={() => updateFeed("VND (+10% giá)", feedAddr, r.feedDecimals, "0.000044")}
                                >
                                  Thử +10%
                                </button>
                              )}
                            </div>
                          )}
                        </td>
                      )}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="card">
        <h3>🧮 Máy tính quy đổi trực tiếp từ Smart Contract</h3>
        <div className="form-row">
          <label>
            <span>Số tiền gốc</span>
            <input
              type="number"
              step="any"
              value={calcAmount}
              onChange={(e) => setCalcAmount(e.target.value)}
            />
          </label>
          <label>
            <span>Tiền tệ</span>
            <select value={calcCurrency} onChange={(e) => setCalcCurrency(e.target.value)}>
              {(config?.currencies || []).map((c) => (
                <option key={c.code} value={c.code}>
                  {c.code}
                </option>
              ))}
            </select>
          </label>
        </div>

        {onchainUsdc !== null && (
          <div className="calc-results">
            <div className="kpi-mini highlight">
              <div className="kpi-label">Số Stablecoin cần trả (PriceConverter.fiatToToken)</div>
              <div className="kpi-val">{fmtToken(onchainUsdc, config.tokenDecimals, 4)}</div>
            </div>
            {(config?.currencies || []).map((c) => {
              const v = onchainConv[c.code];
              if (v === undefined) return null;
              const dec = currencyDecimals[c.code] ?? 0;
              return (
                <div key={c.code} className="kpi-mini">
                  <div className="kpi-label">{c.code}</div>
                  <div className="kpi-val">{fmtMajor(Number(ethers.formatUnits(v, dec)), c.code)}</div>
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
