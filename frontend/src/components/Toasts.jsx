import { useApp } from "../lib/AppContext";

export default function Toasts() {
  const { toasts } = useApp();
  return (
    <div className="toasts">
      {toasts.map((t) => (
        <div key={t.id} className={`toast ${t.type}`}>
          <div>{t.text}</div>
          {t.txHash && <div className="mono small">tx: {t.txHash.slice(0, 18)}…</div>}
        </div>
      ))}
    </div>
  );
}
