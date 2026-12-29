const { ethers } = require("ethers");

const ORDER_STATUS = ["None", "Paid", "Shipped", "Completed", "Refunded", "Disputed", "Resolved"];

const b32ToStr = (v) => {
  try {
    return ethers.decodeBytes32String(v);
  } catch {
    return v;
  }
};

/** Chuyển BigInt sang chuỗi để trả JSON. */
function jsonSafe(value) {
  return JSON.parse(JSON.stringify(value, (_, v) => (typeof v === "bigint" ? v.toString() : v)));
}

function mapProduct(p) {
  return {
    id: Number(p.id),
    seller: p.seller,
    title: p.title,
    description: p.description,
    imageUrl: p.imageUrl,
    price: p.price.toString(),
    currency: b32ToStr(p.currency),
    stock: Number(p.stock),
    instant: p.instant,
    active: p.active,
  };
}

function mapOrder(o) {
  return {
    id: Number(o.id),
    productId: Number(o.productId),
    buyer: o.buyer,
    seller: o.seller,
    quantity: Number(o.quantity),
    fiatAmount: o.fiatAmount.toString(),
    currency: b32ToStr(o.currency),
    tokenAmount: o.tokenAmount.toString(),
    fee: o.fee.toString(),
    usdRate: o.usdRate.toString(),
    usdRateDecimals: Number(o.usdRateDecimals),
    createdAt: Number(o.createdAt),
    shippedAt: Number(o.shippedAt),
    status: ORDER_STATUS[Number(o.status)],
  };
}

function mapSeller(address, s) {
  return {
    address,
    name: s.name,
    country: s.country,
    payoutCurrency: b32ToStr(s.payoutCurrency),
    registered: s.registered,
    active: s.active,
    totalRevenue: s.totalRevenue.toString(),
    completedOrders: Number(s.completedOrders),
  };
}

module.exports = { ORDER_STATUS, b32ToStr, jsonSafe, mapProduct, mapOrder, mapSeller };
