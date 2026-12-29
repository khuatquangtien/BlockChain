const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");

const ROOT = path.join(__dirname, "..");
const HARDHAT_CLI = path.join(ROOT, "node_modules", "hardhat", "internal", "cli", "cli.js");
const BACKEND_ENTRY = path.join(ROOT, "backend", "src", "index.js");
const VITE_CLI = path.join(ROOT, "frontend", "node_modules", "vite", "bin", "vite.js");
const RPC_URL = process.env.RPC_URL || "http://127.0.0.1:8545";

function assertExists(filePath, hint) {
  if (!fs.existsSync(filePath)) {
    throw new Error(`Không tìm thấy ${filePath}. ${hint}`);
  }
}

function pipePrefixed(stream, prefix, target) {
  let buffer = "";
  stream.on("data", (chunk) => {
    buffer += chunk.toString();
    const lines = buffer.split(/\r?\n/);
    buffer = lines.pop() ?? "";
    for (const line of lines) {
      if (line.length > 0) target.write(`${prefix} ${line}\n`);
    }
  });
  stream.on("end", () => {
    if (buffer.length > 0) target.write(`${prefix} ${buffer}\n`);
  });
}

function spawnNode(label, args, cwd = ROOT) {
  const child = spawn(process.execPath, args, {
    cwd,
    env: process.env,
    stdio: ["ignore", "pipe", "pipe"],
  });
  pipePrefixed(child.stdout, `[${label}]`, process.stdout);
  pipePrefixed(child.stderr, `[${label}]`, process.stderr);
  return child;
}

function runNode(label, args, cwd = ROOT) {
  return new Promise((resolve, reject) => {
    const child = spawnNode(label, args, cwd);
    child.on("error", reject);
    child.on("exit", (code) => {
      if (code === 0) resolve();
      else reject(new Error(`[${label}] thoát với mã lỗi ${code}`));
    });
  });
}

async function waitForRpc(url, chainProc, timeoutMs = 30000) {
  const deadline = Date.now() + timeoutMs;
  let chainExited = false;
  chainProc.once("exit", () => {
    chainExited = true;
  });

  while (Date.now() < deadline) {
    if (chainExited) {
      throw new Error("Hardhat node dừng trước khi sẵn sàng (có thể cổng 8545 đang được dùng).");
    }
    try {
      const res = await fetch(url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "eth_chainId", params: [] }),
      });
      if (res.ok) return;
    } catch {
      // node chưa lắng nghe
    }
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error(`Quá thời gian chờ RPC ${url} sau ${timeoutMs / 1000}s`);
}

async function main() {
  assertExists(HARDHAT_CLI, "Hãy chạy `npm install` ở thư mục gốc.");
  assertExists(BACKEND_ENTRY, "Kiểm tra lại thư mục backend.");
  assertExists(VITE_CLI, "Hãy chạy `npm --prefix frontend install`.");

  const children = [];
  let shuttingDown = false;

  const shutdown = (exitCode = 0) => {
    if (shuttingDown) return;
    shuttingDown = true;
    for (const child of children) {
      if (!child.killed && child.exitCode === null) {
        child.kill();
      }
    }
    setTimeout(() => process.exit(exitCode), 200);
  };

  process.on("SIGINT", () => {
    console.log("\nĐang dừng toàn bộ dịch vụ...");
    shutdown(0);
  });
  process.on("SIGTERM", () => shutdown(0));

  const watchService = (label, child) => {
    children.push(child);
    child.on("error", (err) => {
      if (!shuttingDown) {
        console.error(`[${label}] lỗi khởi chạy:`, err.message);
        shutdown(1);
      }
    });
    child.on("exit", (code, signal) => {
      if (!shuttingDown) {
        console.error(`[${label}] đã dừng bất ngờ (code=${code}, signal=${signal}). Đang tắt hệ thống...`);
        shutdown(code || 1);
      }
    });
    return child;
  };

  console.log("1/3 Khởi động Hardhat node local...");
  const chain = watchService("chain", spawnNode("chain", [HARDHAT_CLI, "node"]));
  await waitForRpc(RPC_URL, chain);

  console.log("2/3 Triển khai smart contract và tạo dữ liệu mẫu...");
  await runNode("deploy", [HARDHAT_CLI, "run", "scripts/deploy.js", "--network", "localhost"]);

  console.log("3/3 Khởi động Backend API và Frontend Vite...");
  watchService("backend", spawnNode("backend", [BACKEND_ENTRY]));
  watchService("frontend", spawnNode("frontend", [VITE_CLI], path.join(ROOT, "frontend")));

  console.log("");
  console.log("====================================================");
  console.log("  GlobalMart đã sẵn sàng!");
  console.log("  Frontend:    http://localhost:5173");
  console.log("  Backend API: http://localhost:3000/api");
  console.log("  Nhấn Ctrl+C để dừng toàn bộ.");
  console.log("====================================================");
  console.log("");
}

main().catch((err) => {
  console.error("Lỗi khởi động:", err.message);
  process.exit(1);
});
