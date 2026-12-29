import { useEffect, useRef, useState, useCallback } from "react";

export async function api(path, options = {}) {
  const token = localStorage.getItem("authToken");
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  let body = options.body;
  if (body && typeof body === "object" && !(body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(body);
  }
  const res = await fetch(`/api${path}`, { ...options, headers, body });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

/** Gọi API và tự làm mới khi `tick` thay đổi (tick tăng định kỳ và sau mỗi giao dịch). */
export function useApi(path, tick) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const pathRef = useRef(path);
  pathRef.current = path;

  const load = useCallback(async () => {
    if (!path) return;
    try {
      const d = await api(path);
      if (pathRef.current === path) {
        setData(d);
        setError(null);
      }
    } catch (e) {
      setError(e.message);
    }
  }, [path]);

  useEffect(() => {
    load();
  }, [load, tick]);

  return { data, error, reload: load };
}
