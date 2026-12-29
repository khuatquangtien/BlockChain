import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { ethers } from "ethers";
import { api } from "./api";
import { buildRateTable, errMsg } from "./format";

const Ctx = createContext(null);
export const useApp = () => useContext(Ctx);

export function AppProvider({ children }) {
  const [config, setConfig] = useState(null);
  const [configError, setConfigError] = useState(null);
  const [rates, setRates] = useState(null);
  const [tick, setTick] = useState(0);

  // Phiên đăng nhập
  const [user, setUser] = useState(null);
  const [authToken, setAuthToken] = useState(() => localStorage.getItem("authToken"));
  const [authLoading, setAuthLoading] = useState(() => !!localStorage.getItem("authToken"));

  // Ví ký giao dịch (gắn theo user đăng nhập hoặc MetaMask)
  const [signer, setSigner] = useState(null);
  const [address, setAddress] = useState(null);
  const [walletMode, setWalletMode] = useState(null); // "local" | "metamask"
  const [currency, setCurrency] = useState(localStorage.getItem("currency") || "USD");
  const [balance, setBalance] = useState(null);
  const [toasts, setToasts] = useState([]);
  const [cart, setCart] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem("globalmart_cart") || "[]");
      return Array.isArray(saved) ? saved : [];
    } catch {
      return [];
    }
  });

  const refresh = useCallback(() => setTick((t) => t + 1), []);

  const toast = useCallback((type, text, txHash) => {
    const id = Math.random().toString(36).slice(2);
    setToasts((t) => [...t, { id, type, text, txHash }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), type === "error" ? 8000 : 5000);
  }, []);

  // Tải cấu hình (địa chỉ contract, ABI) từ backend; thử lại cho tới khi backend sẵn sàng.
  useEffect(() => {
    let stop = false;
    const load = async () => {
      try {
        const c = await api("/config");
        if (stop) return;
        setConfig((old) => (old && old.addresses.marketplace === c.addresses.marketplace ? old : c));
        setConfigError(null);
      } catch (e) {
        if (!stop) setConfigError(e.message);
      }
    };
    load();
    const id = setInterval(load, 5000);
    return () => {
      stop = true;
      clearInterval(id);
    };
  }, []);

  useEffect(() => {
    const id = setInterval(refresh, 3000);
    return () => clearInterval(id);
  }, [refresh]);

  useEffect(() => {
    if (!config) return;
    api("/rates").then(setRates).catch(() => {});
  }, [config, tick]);

  const readProvider = useMemo(
    () => (config ? new ethers.JsonRpcProvider(config.rpcUrl, config.chainId, { staticNetwork: true }) : null),
    [config]
  );

  // Khôi phục phiên đăng nhập từ token lưu trong localStorage
  useEffect(() => {
    if (!config) return;
    const saved = localStorage.getItem("authToken");
    if (!saved) {
      setAuthLoading(false);
      return;
    }
    let cancel = false;
    api("/auth/me")
      .then((res) => {
        if (cancel) return;
        setUser(res.user);
        setAuthToken(saved);
        if (res.user?.currency) setCurrency(res.user.currency);
      })
      .catch(() => {
        if (cancel) return;
        localStorage.removeItem("authToken");
        setAuthToken(null);
        setUser(null);
      })
      .finally(() => {
        if (!cancel) setAuthLoading(false);
      });
    return () => {
      cancel = true;
    };
  }, [config]);

  const connectMetaMask = useCallback(async () => {
    if (!config) throw new Error("Chưa kết nối tới cấu hình mạng.");
    if (!window.ethereum) throw new Error("Không tìm thấy MetaMask. Hãy cài tiện ích MetaMask trên trình duyệt.");
    const hexId = "0x" + config.chainId.toString(16);
    try {
      await window.ethereum.request({ method: "wallet_switchEthereumChain", params: [{ chainId: hexId }] });
    } catch (e) {
      if (e.code === 4902 && config.isLocal) {
        await window.ethereum.request({
          method: "wallet_addEthereumChain",
          params: [{ chainId: hexId, chainName: "Hardhat Local", rpcUrls: [config.rpcUrl], nativeCurrency: { name: "ETH", symbol: "ETH", decimals: 18 } }],
        });
      } else throw e;
    }
    const provider = new ethers.BrowserProvider(window.ethereum);
    const s = await provider.getSigner();
    const addr = await s.getAddress();
    setSigner(s);
    setAddress(addr);
    setWalletMode("metamask");
    return addr;
  }, [config]);

  // Gắn signer tự động theo tài khoản đang đăng nhập
  useEffect(() => {
    if (!readProvider) return;
    if (!user) {
      setSigner(null);
      setAddress(null);
      setWalletMode(null);
      return;
    }
    if (user.walletType === "local" && user.walletPrivateKey) {
      const wallet = new ethers.Wallet(user.walletPrivateKey, readProvider);
      setSigner(new ethers.NonceManager(wallet));
      setAddress(wallet.address);
      setWalletMode("local");
    } else if (user.walletType === "metamask") {
      setAddress(user.walletAddress);
      setWalletMode("metamask");
      connectMetaMask().catch(() => {
        setSigner(null);
      });
    }
  }, [user, readProvider, connectMetaMask]);

  const contracts = useMemo(() => {
    if (!config) return null;
    const runner = signer || readProvider;
    const a = config.addresses;
    return {
      market: new ethers.Contract(a.marketplace, config.abis.marketplace, runner),
      converter: new ethers.Contract(a.converter, config.abis.converter, runner),
      token: new ethers.Contract(a.stablecoin, config.abis.token, runner),
      feed: (addr) => new ethers.Contract(addr, config.abis.feed, runner),
    };
  }, [config, signer, readProvider]);

  useEffect(() => {
    if (!contracts || !address) return setBalance(null);
    contracts.token.balanceOf(address).then(setBalance).catch(() => setBalance(null));
  }, [contracts, address, tick]);

  useEffect(() => localStorage.setItem("currency", currency), [currency]);
  useEffect(() => localStorage.setItem("globalmart_cart", JSON.stringify(cart)), [cart]);

  // ---------- Giỏ hàng ----------
  const addToCart = useCallback(
    (product, qty = 1) => {
      if (!product || product.stock <= 0) return;
      setCart((prev) => {
        const idx = prev.findIndex((i) => i.productId === product.id);
        if (idx >= 0) {
          const next = [...prev];
          const newQty = Math.min(product.stock, next[idx].qty + qty);
          next[idx] = { ...next[idx], qty: newQty };
          return next;
        }
        return [...prev, { productId: product.id, qty: Math.min(product.stock, qty) }];
      });
      toast("success", `Đã thêm "${product.title}" vào giỏ hàng.`);
    },
    [toast]
  );

  const updateCartQty = useCallback((productId, qty, maxStock = 9999) => {
    setCart((prev) => {
      if (qty <= 0) return prev.filter((i) => i.productId !== productId);
      return prev.map((i) =>
        i.productId === productId ? { ...i, qty: Math.max(1, Math.min(maxStock, qty)) } : i
      );
    });
  }, []);

  const removeFromCart = useCallback((productId) => {
    setCart((prev) => prev.filter((i) => i.productId !== productId));
  }, []);

  const clearCart = useCallback(() => setCart([]), []);

  const cartCount = useMemo(() => cart.reduce((sum, i) => sum + (i.qty || 0), 0), [cart]);

  // ---------- Auth actions ----------
  const applyAuth = useCallback((res) => {
    localStorage.setItem("authToken", res.token);
    setAuthToken(res.token);
    setUser(res.user);
    if (res.user?.currency) setCurrency(res.user.currency);
    refresh();
  }, [refresh]);

  const login = useCallback(
    async (email, password) => {
      const res = await api("/auth/login", { method: "POST", body: { email, password } });
      applyAuth(res);
      toast("success", `Chào mừng ${res.user.name} đã quay trở lại!`);
      return res.user;
    },
    [applyAuth, toast]
  );

  const register = useCallback(
    async (payload) => {
      const res = await api("/auth/register", { method: "POST", body: payload });
      applyAuth(res);
      toast("success", `Đăng ký tài khoản thành công! Xin chào ${res.user.name}.`);
      return res.user;
    },
    [applyAuth, toast]
  );

  const upgradeToSeller = useCallback(
    async ({ shopName, country, payoutCurrency }) => {
      const res = await api("/auth/upgrade-seller", {
        method: "POST",
        body: { shopName, country, payoutCurrency },
      });
      applyAuth(res);
      toast("success", "Chúc mừng! Tài khoản của bạn đã được nâng cấp lên Người bán.");
      return res.user;
    },
    [applyAuth, toast]
  );

  const logout = useCallback(() => {
    localStorage.removeItem("authToken");
    setAuthToken(null);
    setUser(null);
    setSigner(null);
    setAddress(null);
    setWalletMode(null);
    setBalance(null);
    toast("info", "Đã đăng xuất khỏi tài khoản.");
  }, [toast]);

  // ---------- Giao dịch ----------
  const sendTx = useCallback(
    async (label, fn) => {
      if (!signer) {
        toast("error", "Hãy đăng nhập hoặc kết nối ví MetaMask để thực hiện giao dịch.");
        return null;
      }
      try {
        toast("info", `${label}: đang gửi giao dịch...`);
        const tx = await fn();
        const receipt = await tx.wait();
        toast("success", `${label}: thành công (block #${receipt.blockNumber})`, receipt.hash);
        setTimeout(refresh, 300);
        setTimeout(refresh, 2500);
        return receipt;
      } catch (e) {
        console.error(e);
        toast("error", `${label}: ${errMsg(e)}`);
        signer.reset?.();
        return null;
      }
    },
    [signer, toast, refresh]
  );

  const rateTable = useMemo(() => buildRateTable(rates), [rates]);
  const currencyDecimals = useMemo(() => Object.fromEntries((config?.currencies || []).map((c) => [c.code, c.decimals])), [config]);
  const isAdmin = user?.role === "admin";
  const isSeller = user?.role === "seller";
  const isBuyer = user?.role === "buyer";

  const value = {
    config, configError, rates, rateTable, currencyDecimals, tick, refresh,
    user, authToken, authLoading, login, register, upgradeToSeller, logout,
    signer, address, walletMode, connectMetaMask,
    contracts, readProvider, balance, currency, setCurrency,
    isAdmin, isSeller, isBuyer,
    cart, cartCount, addToCart, updateCartQty, removeFromCart, clearCart,
    toasts, toast, sendTx,
  };
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
