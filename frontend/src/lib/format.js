import { ethers } from "ethers";

export const ORDER_STATUS_VI = {
  Paid: "Đã thanh toán (escrow)",
  Shipped: "Đang giao",
  Completed: "Hoàn tất",
  Refunded: "Đã hoàn tiền",
  Disputed: "Đang khiếu nại",
  Resolved: "Đã phân xử",
};

export const COUNTRY = {
  VN: { name: "Việt Nam", flag: "🇻🇳" },
  JP: { name: "Nhật Bản", flag: "🇯🇵" },
  FR: { name: "Pháp", flag: "🇫🇷" },
  US: { name: "Hoa Kỳ", flag: "🇺🇸" },
  DE: { name: "Đức", flag: "🇩🇪" },
  GB: { name: "Anh", flag: "🇬🇧" },
  KR: { name: "Hàn Quốc", flag: "🇰🇷" },
  SG: { name: "Singapore", flag: "🇸🇬" },
};

export const countryLabel = (code) => (COUNTRY[code] ? `${COUNTRY[code].flag} ${COUNTRY[code].name}` : code || "");

const LOCALE = { VND: "vi-VN", JPY: "ja-JP", EUR: "de-DE", GBP: "en-GB", USD: "en-US" };

/** Định dạng số tiền fiat. `minor` là số nguyên theo decimals của tiền tệ (ví dụ 1999 USD = 19,99). */
export function fmtFiat(minor, currency, decimals) {
  const major = Number(ethers.formatUnits(BigInt(minor ?? 0), decimals ?? 0));
  return fmtMajor(major, currency);
}

export function fmtMajor(major, currency) {
  try {
    return new Intl.NumberFormat(LOCALE[currency] || "en-US", {
      style: "currency",
      currency,
      maximumFractionDigits: currency === "VND" || currency === "JPY" ? 0 : 2,
    }).format(major);
  } catch {
    return `${major.toLocaleString()} ${currency}`;
  }
}

export function fmtToken(amount, decimals = 6, digits = 2) {
  const n = Number(ethers.formatUnits(BigInt(amount ?? 0), decimals));
  return `${n.toLocaleString("en-US", { minimumFractionDigits: digits, maximumFractionDigits: digits })} USDC`;
}

export const short = (addr) => (addr ? `${addr.slice(0, 6)}…${addr.slice(-4)}` : "");

export const fmtTime = (ts) => (ts ? new Date(ts * 1000).toLocaleString("vi-VN") : "—");

export function fmtDuration(sec) {
  sec = Math.max(0, Math.floor(sec));
  const d = Math.floor(sec / 86400);
  const h = Math.floor((sec % 86400) / 3600);
  const m = Math.floor((sec % 3600) / 60);
  if (d) return `${d} ngày ${h} giờ`;
  if (h) return `${h} giờ ${m} phút`;
  return `${m} phút`;
}

/** Bảng tỉ giá: code -> { usd: số USD cho 1 đơn vị, decimals } */
export function buildRateTable(ratesResp) {
  const table = {};
  for (const r of ratesResp?.rates || []) {
    table[r.code] = {
      usd: Number(r.price) / 10 ** r.feedDecimals,
      decimals: r.decimals,
      raw: r,
    };
  }
  return table;
}

/** Quy đổi gần đúng (chỉ để hiển thị). Số tiền thật luôn do contract tính khi thanh toán. */
export function convertMinor(minor, from, to, table) {
  const f = table[from];
  const t = table[to];
  if (!f || !t) return null;
  const major = Number(minor) / 10 ** f.decimals;
  return (major * f.usd) / t.usd;
}

const REVERT_VI = {
  "MP: SLIPPAGE": "Tỉ giá vừa thay đổi vượt mức cho phép. Vui lòng báo giá lại.",
  "MP: OUT_OF_STOCK": "Không đủ hàng trong kho.",
  "MP: SELF_PURCHASE": "Bạn không thể mua sản phẩm của chính mình.",
  "MP: TOO_EARLY": "Chưa đến hạn để thực hiện thao tác này.",
  "MP: BAD_STATUS": "Trạng thái đơn hàng không cho phép thao tác này.",
  "MP: NOT_ACTIVE_SELLER": "Tài khoản chưa đăng ký bán hàng hoặc đã bị khóa.",
  "MP: ALREADY_SELLER": "Tài khoản đã đăng ký bán hàng.",
  "MP: SELLER_INACTIVE": "Người bán đang bị tạm khóa.",
  "MP: PRODUCT_UNAVAILABLE": "Sản phẩm đã ngừng bán.",
  "MP: UNSUPPORTED_CURRENCY": "Tiền tệ chưa được hỗ trợ (chưa có Price Feed).",
  StalePrice: "Dữ liệu tỉ giá Chainlink đã quá cũ, tạm dừng thanh toán để an toàn.",
  InvalidPrice: "Tỉ giá Chainlink không hợp lệ.",
  EnforcedPause: "Sàn đang tạm dừng giao dịch.",
  OwnableUnauthorizedAccount: "Chỉ admin mới được thực hiện thao tác này.",
  "ERC20InsufficientBalance": "Số dư USDC không đủ.",
};

export function errMsg(err) {
  const raw = err?.reason || err?.revert?.name || err?.info?.error?.message || err?.shortMessage || err?.message || String(err);
  for (const [k, v] of Object.entries(REVERT_VI)) if (raw.includes(k)) return v;
  if (err?.code === "ACTION_REJECTED") return "Bạn đã từ chối giao dịch trên ví.";
  return raw;
}
