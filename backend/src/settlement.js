/**
 * Off-ramp: quy đổi stablecoin người bán nhận được sang tiền pháp định và chuyển về ngân hàng.
 *
 * Nhà cung cấp off-ramp thật (OTC, sàn giao dịch, đối tác chi trả được cấp phép) cần có
 * phương thức requestPayout(...) trả về bản ghi chi trả. Lớp này chỉ GIẢ LẬP: không chuyển tiền thật.
 * Tỉ giá quy đổi lấy từ PriceConverter (Chainlink) tại thời điểm chi trả.
 */
class MockOfframpProvider {
  /**
   * @param {object} deps
   * @param {(currency: string, tokenAmount: bigint) => Promise<bigint>} deps.quoteFiat  quy đổi token -> fiat
   * @param {number} [deps.feeBps=50]  phí off-ramp giả lập (0,5%)
   */
  constructor({ quoteFiat, feeBps = 50 }) {
    this.quoteFiat = quoteFiat;
    this.feeBps = BigInt(feeBps);
    this.payouts = [];
  }

  async requestPayout({ orderId, seller, sellerName, payoutCurrency, tokenAmount, txHash }) {
    const gross = await this.quoteFiat(payoutCurrency, tokenAmount);
    const fee = (gross * this.feeBps) / 10_000n;
    const payout = {
      payoutId: `PO-${String(this.payouts.length + 1).padStart(6, "0")}`,
      orderId,
      seller,
      sellerName,
      tokenAmount: tokenAmount.toString(),
      currency: payoutCurrency,
      grossFiat: gross.toString(),
      offrampFee: fee.toString(),
      netFiat: (gross - fee).toString(),
      bankRef: `BANK-${Date.now().toString(36).toUpperCase()}`,
      sourceTx: txHash,
      status: "SENT",
      requestedAt: new Date().toISOString(),
    };
    this.payouts.push(payout);
    return payout;
  }

  list({ seller } = {}) {
    const items = seller ? this.payouts.filter((p) => p.seller.toLowerCase() === seller.toLowerCase()) : this.payouts;
    return [...items].reverse();
  }
}

module.exports = { MockOfframpProvider };
