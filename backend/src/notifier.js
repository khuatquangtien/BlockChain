/**
 * Gửi thông báo sự kiện (đơn hàng, chi trả) tới hệ thống bên ngoài qua webhook.
 * Không cấu hình WEBHOOK_URL thì không gửi gì. Lỗi webhook không làm dừng indexer.
 */
class WebhookNotifier {
  constructor(url, fetchFn = globalThis.fetch) {
    this.url = url;
    this.fetch = fetchFn;
    this.sent = 0;
  }

  async notify(type, payload) {
    if (!this.url) return;
    try {
      await this.fetch(this.url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ type, payload, at: new Date().toISOString() }),
      });
      this.sent += 1;
    } catch (err) {
      console.error("[webhook]", err.message);
    }
  }
}

module.exports = { WebhookNotifier };
