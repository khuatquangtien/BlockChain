require("@nomicfoundation/hardhat-toolbox");

// Nạp .env (nếu có) để lấy cấu hình mạng testnet. Không bắt buộc khi chạy local.
try {
  process.loadEnvFile?.(".env");
} catch {
  /* không có .env */
}

const networks = {
  localhost: { url: "http://127.0.0.1:8545" },
};

// Mạng testnet (tùy chọn): điền SEPOLIA_RPC_URL và DEPLOYER_PRIVATE_KEY trong .env
if (process.env.SEPOLIA_RPC_URL && process.env.DEPLOYER_PRIVATE_KEY) {
  networks.sepolia = {
    url: process.env.SEPOLIA_RPC_URL,
    accounts: [process.env.DEPLOYER_PRIVATE_KEY],
    chainId: 11155111,
  };
}

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
  solidity: {
    version: "0.8.24",
    settings: {
      optimizer: { enabled: true, runs: 200 },
      viaIR: true,
    },
  },
  networks,
  paths: {
    sources: "./contracts",
    tests: "./test",
  },
};
