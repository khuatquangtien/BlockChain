# Hệ thống thanh toán xuyên biên giới với Stablecoin (GlobalMart)

Đồ án môn Blockchain, đề tài 62: **Xây dựng hệ thống thanh toán xuyên biên giới với Stablecoin** — tích hợp trong một **sàn thương mại điện tử xuyên biên giới** hoàn chỉnh.

Người bán ở các quốc gia khác nhau (Việt Nam, Nhật Bản, Pháp…) niêm yết giá theo nội tệ (VND, JPY, EUR…). Khi khách hàng quốc tế mua hàng, smart contract đọc tỷ giá trực tiếp từ **Chainlink Price Feeds** (`AggregatorV3Interface`) để tính số stablecoin (USDC) phải trả, khóa tiền trong **Escrow** (hoặc giải ngân **thanh toán tức thời** cho hàng số) và backend tự động thực hiện off-ramp giả lập về tiền tệ của người bán.

## Kiến trúc hệ thống

| Thành phần | Triển khai tại | Chức năng chính |
|---|---|---|
| **Oracle tỷ giá** | [PriceConverter.sol](contracts/PriceConverter.sol) | Đọc Chainlink Price Feeds (`latestRoundData`, kiểm tra `StalePrice`/`InvalidPrice`), quy đổi đa tiền tệ `CUR ↔ USD ↔ USDC` on-chain |
| **Cổng thanh toán & Escrow** | [Marketplace.sol](contracts/Marketplace.sol) | Đăng ký người bán, niêm yết đa tiền tệ, báo giá `quote`, thanh toán `checkout` chống trượt giá, Escrow, thanh toán tức thời (hàng số), hoàn tiền, khiếu nại & admin phân xử |
| **Mock Local / Fallback** | [MockV3Aggregator.sol](contracts/mocks/MockV3Aggregator.sol), [MockERC20.sol](contracts/mocks/MockERC20.sol) | Giả lập Price Feed (cho môi trường local hoặc cặp chưa có feed như VND/USD) và stablecoin mUSDC |
| **Backend Indexer & Off-ramp** | [backend/src/indexer.js](backend/src/indexer.js), [backend/src/settlement.js](backend/src/settlement.js), [backend/src/server.js](backend/src/server.js) | Lắng nghe sự kiện `Marketplace`, cung cấp REST API `/api/*`, gọi off-ramp giả lập theo tỷ giá từ `PriceConverter` và gửi webhook |
| **Frontend React** | `frontend/src/` | Cửa hàng đa tiền tệ, theo dõi đơn hàng/Escrow, kênh người bán, bảng theo dõi & giả lập Oracle, bảng quản trị & phân xử |

Luồng xử lý một đơn hàng:
1. Người bán đăng ký cửa hàng (chọn tiền tệ nhận off-ramp) và niêm yết sản phẩm theo nội tệ (`VND`, `JPY`, `EUR`, `USD`, `GBP`).
2. Khách xem sản phẩm được quy đổi tham khảo sang tiền tệ của mình; khi bấm mua, frontend gọi `quote()` trên `Marketplace` để lấy báo giá chính xác từ Chainlink Oracle.
3. Khách cấp quyền `approve` USDC và gọi `checkout(productId, quantity, maxTokenAmount)` (có bảo vệ chống trượt giá).
   - **Hàng số (`instant = true`)**: thanh toán tức thời ngay cho người bán (trừ phí sàn).
   - **Hàng vật lý (`instant = false`)**: tiền khóa trong hợp đồng Escrow → người bán `markShipped` → khách `confirmDelivery` (hoặc người bán `claimPayment` sau hạn xác nhận; hoặc khách `cancelOrder` nếu quá hạn giao; hoặc `openDispute` để admin `resolveDispute`).
4. Khi đơn hoàn tất (`OrderCompleted` / `DisputeResolved`), `Indexer` ở backend chờ đủ số block xác nhận rồi gọi `MockOfframpProvider` quy đổi USDC sang tiền tệ người bán và ghi nhận chi trả.

## Cấu trúc thư mục

```text
contracts/
  interfaces/AggregatorV3Interface.sol   Interface chuẩn Chainlink Price Feed
  PriceConverter.sol                     Quy đổi đa tiền tệ qua Chainlink Price Feeds
  Marketplace.sol                        Sàn TMĐT, cổng thanh toán, Escrow, phân xử
  mocks/
    MockERC20.sol                        Stablecoin giả lập (mUSDC, 6 decimals)
    MockV3Aggregator.sol                 Price Feed giả lập cho local / VND
scripts/
  deploy.js                              Triển khai contract & tạo dữ liệu mẫu local
test/
  Marketplace.test.js                    Kiểm thử PriceConverter & Marketplace (Hardhat)
  BackendIndexer.test.js                 Kiểm thử tích hợp Indexer & Off-ramp
backend/
  src/                                   Config, contracts, indexer, settlement, notifier, server
  test/backend.test.js                   Unit test backend (node:test)
frontend/
  src/                                   Ứng dụng React + Vite + Ethers v6
```

## Yêu cầu & Cài đặt

- **Node.js 20.6 trở lên** (dự án dùng `process.loadEnvFile` và `node --test`).

Cài thư viện ở thư mục gốc và `frontend`:

```bash
npm install
npm --prefix frontend install
```

## Chạy kiểm thử (Tests)

```bash
npm test
```

Lệnh trên chạy cả hai bộ test:
- `npx hardhat test` (16 test cases: `PriceConverter`, `Marketplace`, `BackendIndexer`)
- `node --test backend/test/backend.test.js` (3 unit tests backend)

## Chạy demo nhanh bằng 1 lệnh

```bash
npm run dev
```
(Hoặc `npm start`.) Lệnh này tự động chạy lần lượt: bật Hardhat node → deploy contract & tạo dữ liệu mẫu → khởi động Backend API (`http://localhost:3000/api`) và Frontend Vite (`http://localhost:5173`). Nhấn `Ctrl+C` để dừng toàn bộ.

Mở trình duyệt tại `http://localhost:5173`.
- Ở góc trên bên phải có thể chuyển nhanh giữa các **tài khoản demo** (`Khách hàng Mỹ #4`, `Khách hàng Đức #5`, `Người bán Việt Nam #2`, `Người bán Nhật Bản #3`, `Người bán Pháp #6`, `Admin sàn #0`, hoặc `MetaMask`).
- Tab **Tỉ giá Oracle** cho phép mô phỏng biến động tỷ giá hoặc USDC depeg trực tiếp trên `MockV3Aggregator`.
- Tab **Đơn mua** có nút tua nhanh thời gian local (`+8 ngày`, `+15 ngày`) để thử tính năng hủy đơn quá hạn hoặc thu tiền tự động.

<details>
<summary>Hoặc chạy thủ công từng thành phần (4 terminal)</summary>

**Terminal 1** — Bật node blockchain local:
```bash
npm run node
```

**Terminal 2** — Triển khai contract và tạo dữ liệu mẫu (3 cửa hàng VN/JP/FR, 9 sản phẩm, 4 đơn mẫu):
```bash
npm run deploy:local
```
Lệnh này tự động ghi địa chỉ contract và vai trò mẫu vào `deployments/localhost.json`.

**Terminal 3** — Chạy Backend API & Indexer (cổng `3000`):
```bash
npm run backend
```

**Terminal 4** — Chạy Frontend React (cổng `5173`):
```bash
npm run frontend
```

> Hoặc để chạy bằng 1 cổng duy nhất (`http://localhost:3000`), chạy `npm run build` trong thư mục gốc rồi chạy `npm run backend` — backend sẽ tự phục vụ `frontend/dist`.
</details>

## Triển khai lên Testnet (Sepolia)

1. Sao chép `.env.example` thành `.env`, điền `SEPOLIA_RPC_URL`, `DEPLOYER_PRIVATE_KEY`, và các địa chỉ Chainlink Feed thật (ví dụ `FEED_USDC_USD=0xA2F78ab2355fe2f984D808B5CeE7FD0A93D5270E`). Những cặp chưa có feed thật trên Sepolia (như `VND/USD`) sẽ tự động dùng `MockV3Aggregator`.
2. Chạy `npx hardhat run scripts/deploy.js --network sepolia`.
3. Đặt `DEPLOYMENT_NETWORK=sepolia` và `RPC_URL=<SEPOLIA_RPC_URL>` trong `.env` rồi khởi động backend/frontend.

## Lưu ý & Giới hạn

- **Truffle vs Hardhat**: Đề bài ghi Truffle, dự án triển khai bằng Hardhat (vì Truffle đã ngừng bảo trì từ 2023), nhưng toàn bộ smart contract Solidity giữ nguyên kiến trúc chuẩn và có thể biên dịch lại bằng Truffle nếu giảng viên yêu cầu.
- **Chainlink VND/USD**: Chainlink hiện chưa có feed `VND/USD` công khai trên testnet, nên hệ thống dùng `MockV3Aggregator` đúng chuẩn `AggregatorV3Interface` cho VND và sẵn sàng gắn địa chỉ feed thật cho bất kỳ tiền tệ nào.
- **Lưu trữ & Off-ramp**: Backend `Indexer` dựng lại trạng thái từ log sự kiện blockchain khi khởi động và dùng `MockOfframpProvider` để mô phỏng chuyển khoản ngân hàng.
