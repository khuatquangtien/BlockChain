const fs = require("fs");
const path = require("path");
const { ethers } = require("ethers");

/** Đọc ABI từ thư mục artifacts do Hardhat sinh ra khi compile. */
function loadAbi(root, file, name) {
  const p = path.join(root, "artifacts", "contracts", file, `${name}.json`);
  if (!fs.existsSync(p)) throw new Error(`Không thấy ABI ${p}. Hãy chạy "npx hardhat compile".`);
  return JSON.parse(fs.readFileSync(p, "utf8")).abi;
}

function loadDeployment(file) {
  if (!fs.existsSync(file)) {
    throw new Error(`Không thấy ${file}. Hãy chạy "npx hardhat run scripts/deploy.js --network localhost" trước.`);
  }
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

/** Tạo các đối tượng contract (chỉ đọc) từ file deployment. */
function connect(config) {
  const deployment = loadDeployment(config.deploymentFile);
  const abis = {
    marketplace: loadAbi(config.root, "Marketplace.sol", "Marketplace"),
    converter: loadAbi(config.root, "PriceConverter.sol", "PriceConverter"),
    token: loadAbi(config.root, "mocks/MockERC20.sol", "MockERC20"),
    feed: loadAbi(config.root, "mocks/MockV3Aggregator.sol", "MockV3Aggregator"),
  };
  const provider = new ethers.JsonRpcProvider(config.rpcUrl, undefined, { staticNetwork: true });
  return {
    deployment,
    abis,
    provider,
    market: new ethers.Contract(deployment.marketplace, abis.marketplace, provider),
    converter: new ethers.Contract(deployment.converter, abis.converter, provider),
    token: new ethers.Contract(deployment.stablecoin, abis.token, provider),
    feed: (address) => new ethers.Contract(address, abis.feed, provider),
  };
}

module.exports = { connect, loadAbi, loadDeployment };
