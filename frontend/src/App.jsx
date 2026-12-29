import { useEffect, useMemo, useState } from "react";
import { useApp } from "./lib/AppContext";
import Header from "./components/Header";
import Toasts from "./components/Toasts";
import Shop from "./pages/Shop";
import Orders from "./pages/Orders";
import Seller from "./pages/Seller";
import Oracle from "./pages/Oracle";
import Admin from "./pages/Admin";
import Auth from "./pages/Auth";
import Cart from "./pages/Cart";

export default function App() {
  const { config, configError, user, authLoading, logout } = useApp();
  const [tab, setTab] = useState(localStorage.getItem("tab") || "shop");

  const tabs = useMemo(() => {
    if (!user) {
      return [
        { id: "shop", label: "🛍️ Cửa hàng" },
        { id: "oracle", label: "📈 Tỉ giá Oracle" },
      ];
    }
    if (user.role === "admin") {
      return [
        { id: "admin", label: "🛡️ Quản trị" },
        { id: "oracle", label: "📈 Tỉ giá Oracle" },
        { id: "shop", label: "🛍️ Cửa hàng" },
      ];
    }
    if (user.role === "seller") {
      return [
        { id: "shop", label: "🛍️ Cửa hàng" },
        { id: "seller", label: "🏪 Kênh người bán" },
        { id: "orders", label: "📦 Đơn mua" },
        { id: "oracle", label: "📈 Tỉ giá Oracle" },
      ];
    }
    // buyer
    return [
      { id: "shop", label: "🛍️ Cửa hàng" },
      { id: "orders", label: "📦 Đơn mua" },
      { id: "oracle", label: "📈 Tỉ giá Oracle" },
      { id: "upgrade-seller", label: "🏪 Mở cửa hàng" },
    ];
  }, [user]);

  const go = (t) => {
    setTab(t);
    if (t !== "login" && t !== "register") {
      localStorage.setItem("tab", t);
    }
  };

  // Nếu tab hiện tại không thuộc quyền của vai trò hiện tại thì đưa về tab mặc định
  useEffect(() => {
    if (authLoading) return;
    if (tab === "login" || tab === "register") {
      if (user) go(user.role === "admin" ? "admin" : user.role === "seller" ? "seller" : "shop");
      return;
    }
    if (tab === "cart") {
      if (user?.role === "admin") go("admin");
      return;
    }
    const allowed = tabs.some((t) => t.id === tab);
    if (!allowed) {
      go(tabs[0]?.id || "shop");
    }
  }, [tabs, tab, user, authLoading]);

  const handleAuthSuccess = (loggedInUser) => {
    if (loggedInUser?.role === "admin") go("admin");
    else if (loggedInUser?.role === "seller") go("seller");
    else go("shop");
  };

  const handleLogout = () => {
    logout();
    go("shop");
  };

  return (
    <>
      <Header tabs={tabs} tab={tab} onTab={go} onLogout={handleLogout} />
      <main className="container">
        {!config ? (
          <div className="card empty">
            <h2>Đang kết nối backend...</h2>
            {configError && (
              <>
                <p className="error">{configError}</p>
                <ol className="hint">
                  <li>
                    Terminal 1: <code>npx hardhat node</code>
                  </li>
                  <li>
                    Terminal 2: <code>npx hardhat run scripts/deploy.js --network localhost</code>
                  </li>
                  <li>
                    Terminal 3: <code>npm run backend</code>
                  </li>
                </ol>
              </>
            )}
          </div>
        ) : (
          <>
            {(tab === "login" || tab === "register") && (
              <Auth
                initialMode={tab}
                onSuccess={handleAuthSuccess}
                onSwitchMode={(m) => go(m)}
              />
            )}
            {tab === "shop" && (
              <Shop
                onGoCart={() => go("cart")}
              />
            )}
            {tab === "cart" && user?.role !== "admin" && (
              <Cart
                onGoShop={() => go("shop")}
                onGoOrders={() => go("orders")}
                onRequireLogin={() => go("login")}
              />
            )}
            {tab === "orders" && user && <Orders />}
            {tab === "seller" && user?.role === "seller" && <Seller />}
            {tab === "upgrade-seller" && user?.role === "buyer" && (
              <Seller upgradeMode onUpgraded={() => go("seller")} />
            )}
            {tab === "oracle" && <Oracle />}
            {tab === "admin" && user?.role === "admin" && <Admin />}
          </>
        )}
      </main>
      <footer className="footer">
        GlobalMart · Đồ án Blockchain – Hệ thống thanh toán xuyên biên giới với Stablecoin · Solidity + Chainlink Price Feeds
      </footer>
      <Toasts />
    </>
  );
}
