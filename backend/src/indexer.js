const { mapOrder, mapProduct, mapSeller, jsonSafe } = require("./mappers");

/**
 * Indexer: lắng nghe sự kiện của Marketplace trên blockchain và dựng lại trạng thái
 * (sản phẩm, đơn hàng, người bán, lịch sử) trong bộ nhớ để API trả về nhanh.
 *
 * Blockchain là nguồn dữ liệu gốc: khi khởi động lại, indexer quét lại từ block triển khai
 * nên không mất dữ liệu. Sau khi đơn hoàn tất và đủ số block xác nhận, indexer gọi off-ramp
 * để chi trả tiền pháp định cho người bán.
 */
class Indexer {
  constructor({ chain, settlement, notifier, confirmations = 1, maxActivity = 300 }) {
    this.chain = chain;
    this.market = chain.market;
    this.provider = chain.provider;
    this.settlement = settlement;
    this.notifier = notifier;
    this.confirmations = confirmations;
    this.maxActivity = maxActivity;

    const isLocal = chain.deployment.chainId === 31337;
    this.chunkSize = Number(process.env.LOG_CHUNK_SIZE || (isLocal ? 2000 : 10));
    this.nextBlock = chain.deployment.startBlock
      ? isLocal
        ? Math.max(0, chain.deployment.startBlock - 50)
        : chain.deployment.startBlock
      : 0;
    this.latestBlock = 0;
    this.products = new Map();
    this.orders = new Map();
    this.sellers = new Map();
    this.timelines = new Map(); // orderId -> [{type, txHash, block, timestamp, data}]
    this.activity = [];
    this.pendingPayouts = [];
    this.blockTimes = new Map();
    this.ready = false;
  }

  async poll() {
    const latest = await this.provider.getBlockNumber();
    this.latestBlock = latest;
    while (this.nextBlock <= latest) {
      const to = Math.min(latest, this.nextBlock + this.chunkSize - 1);
      const events = await this.market.queryFilter("*", this.nextBlock, to);
      for (const ev of events) await this.handle(ev);
      this.nextBlock = to + 1;
    }
    await this.processPayouts(latest);
    this.ready = true;
  }

  async blockTime(blockNumber) {
    if (!this.blockTimes.has(blockNumber)) {
      const block = await this.provider.getBlock(blockNumber);
      this.blockTimes.set(blockNumber, block ? block.timestamp : 0);
    }
    return this.blockTimes.get(blockNumber);
  }

  async handle(ev) {
    if (!ev.eventName) return; // log không giải mã được
    const a = ev.args;
    const entry = {
      type: ev.eventName,
      block: ev.blockNumber,
      txHash: ev.transactionHash,
      timestamp: await this.blockTime(ev.blockNumber),
      data: jsonSafe(a.toObject ? a.toObject() : {}),
    };

    switch (ev.eventName) {
      case "SellerRegistered":
      case "SellerStatusChanged":
        await this.refreshSeller(a.seller);
        break;
      case "ProductListed":
      case "ProductUpdated":
        await this.refreshProduct(a.productId);
        break;
      case "OrderPaid":
        await this.refreshOrder(a.orderId);
        await this.refreshProduct(a.productId);
        break;
      case "OrderShipped":
      case "DisputeOpened":
        await this.refreshOrder(a.orderId);
        break;
      case "OrderRefunded": {
        const o = await this.refreshOrder(a.orderId);
        await this.refreshProduct(o.productId);
        break;
      }
      case "OrderCompleted": {
        const o = await this.refreshOrder(a.orderId);
        await this.refreshSeller(o.seller);
        this.pendingPayouts.push({ orderId: o.id, seller: o.seller, amount: a.sellerAmount, block: ev.blockNumber, txHash: ev.transactionHash });
        break;
      }
      case "DisputeResolved": {
        const o = await this.refreshOrder(a.orderId);
        await this.refreshSeller(o.seller);
        if (a.sellerAmount > 0n) {
          this.pendingPayouts.push({ orderId: o.id, seller: o.seller, amount: a.sellerAmount, block: ev.blockNumber, txHash: ev.transactionHash });
        }
        break;
      }
      default:
        break;
    }

    if (a && a.orderId !== undefined) {
      const id = Number(a.orderId);
      entry.orderId = id;
      if (!this.timelines.has(id)) this.timelines.set(id, []);
      this.timelines.get(id).push(entry);
    }
    this.activity.unshift(entry);
    if (this.activity.length > this.maxActivity) this.activity.pop();
    if (this.ready) await this.notifier.notify(ev.eventName, entry);
  }

  async refreshProduct(id) {
    const p = mapProduct(await this.market.getProduct(id));
    this.products.set(p.id, p);
    return p;
  }

  async refreshOrder(id) {
    const o = mapOrder(await this.market.getOrder(id));
    this.orders.set(o.id, o);
    return o;
  }

  async refreshSeller(address) {
    const s = mapSeller(address, await this.market.sellers(address));
    this.sellers.set(address.toLowerCase(), s);
    return s;
  }

  /** Chi trả off-ramp cho các đơn đã đủ số block xác nhận. */
  async processPayouts(latest) {
    const remaining = [];
    for (const job of this.pendingPayouts) {
      if (latest - job.block + 1 < this.confirmations) {
        remaining.push(job);
        continue;
      }
      const seller = this.sellers.get(job.seller.toLowerCase());
      try {
        const payout = await this.settlement.requestPayout({
          orderId: job.orderId,
          seller: job.seller,
          sellerName: seller?.name,
          payoutCurrency: seller?.payoutCurrency || "USD",
          tokenAmount: job.amount,
          txHash: job.txHash,
        });
        const order = this.orders.get(job.orderId);
        if (order) order.payoutId = payout.payoutId;
        const entry = { type: "OfframpPayout", block: latest, txHash: job.txHash, timestamp: Math.floor(Date.now() / 1000), orderId: job.orderId, data: payout };
        this.timelines.get(job.orderId)?.push(entry);
        this.activity.unshift(entry);
        await this.notifier.notify("OfframpPayout", payout);
      } catch (err) {
        console.error("[offramp]", err.message);
        remaining.push(job); // thử lại vòng sau
      }
    }
    this.pendingPayouts = remaining;
  }

  // ---------------- Truy vấn ----------------

  listProducts({ seller, includeInactive = false } = {}) {
    return [...this.products.values()]
      .filter((p) => includeInactive || p.active)
      .filter((p) => !seller || p.seller.toLowerCase() === seller.toLowerCase())
      .map((p) => ({ ...p, sellerInfo: this.sellers.get(p.seller.toLowerCase()) || null }));
  }

  listOrders({ buyer, seller, status } = {}) {
    return [...this.orders.values()]
      .filter((o) => !buyer || o.buyer.toLowerCase() === buyer.toLowerCase())
      .filter((o) => !seller || o.seller.toLowerCase() === seller.toLowerCase())
      .filter((o) => !status || o.status === status)
      .sort((x, y) => y.id - x.id)
      .map((o) => this.decorateOrder(o));
  }

  decorateOrder(o) {
    const timeline = this.timelines.get(o.id) || [];
    const shipped = timeline.find((e) => e.type === "OrderShipped");
    const dispute = timeline.find((e) => e.type === "DisputeOpened");
    return {
      ...o,
      product: this.products.get(o.productId) || null,
      sellerInfo: this.sellers.get(o.seller.toLowerCase()) || null,
      tracking: shipped?.data?.tracking || null,
      disputeReason: dispute?.data?.reason || null,
      txHash: timeline[0]?.txHash || null,
      timeline,
    };
  }

  getOrder(id) {
    const o = this.orders.get(Number(id));
    return o ? this.decorateOrder(o) : null;
  }

  listSellers() {
    return [...this.sellers.values()];
  }
}

module.exports = { Indexer };
