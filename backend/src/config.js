const fs = require("fs");
const path = require("path");

const ROOT = path.join(__dirname, "..", "..");

/** Nạp file .env ở thư mục gốc (nếu có). Biến đã có trong môi trường được giữ nguyên. */
function loadDotEnv(file = path.join(ROOT, ".env")) {
  if (!fs.existsSync(file)) return;
  for (const line of fs.readFileSync(file, "utf8").split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$/);
    if (!m || line.trim().startsWith("#")) continue;
    const value = m[2].replace(/^["']|["']$/g, "");
    if (process.env[m[1]] === undefined) process.env[m[1]] = value;
  }
}

/**
 * Cấu hình backend. Backend KHÔNG cần private key: mọi giao dịch do người dùng tự ký trên ví.
 * Địa chỉ contract được đọc tự động từ deployments/<network>.json sau khi chạy scripts/deploy.js.
 */
function loadConfig(env = process.env) {
  const network = env.DEPLOYMENT_NETWORK || "localhost";
  return {
    root: ROOT,
    network,
    deploymentFile: env.DEPLOYMENT_FILE || path.join(ROOT, "deployments", `${network}.json`),
    rpcUrl: env.RPC_URL || "http://127.0.0.1:8545",
    port: Number(env.PORT || 3000),
    confirmations: Number(env.CONFIRMATIONS || 1),
    pollIntervalMs: Number(env.POLL_INTERVAL_MS || 2000),
    webhookUrl: env.WEBHOOK_URL || null,
  };
}

module.exports = { loadConfig, loadDotEnv, ROOT };
