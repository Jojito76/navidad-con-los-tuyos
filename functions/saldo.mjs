// Dice cuántas fotos y vídeos le quedan a esta persona (gratis de hoy + comprados).
import { getStore } from "@netlify/blobs";
const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });

// ---------- Créditos: gratis por día + comprados con Stripe ----------
// (este bloque es igual en crear.mjs, estado.mjs y saldo.mjs)
const LIMITE_FOTOS = parseInt(process.env.LIMITE_FOTOS_DIA || "1", 10);
const LIMITE_VIDEOS = parseInt(process.env.LIMITE_VIDEOS_DIA || "0", 10);
const PRODUCTOS = { foto: { fotos: 1, videos: 0 }, video: { fotos: 1, videos: 1 }, pack: { fotos: 3, videos: 3 } };
const almacen = () => getStore({ name: "creditos", consistency: "strong" });
const hoy = () => new Date().toISOString().slice(0, 10);
const ipDe = (req, context) => context?.ip || req.headers.get("x-nf-client-connection-ip") || "desconocida";
const esDuenoDe = (req) => !!process.env.CLAVE_DUENO && req.headers.get("x-clave") === process.env.CLAVE_DUENO;
const leerTickets = (req) =>
  (req.headers.get("x-tickets") || "").split(",").map((s) => s.trim())
    .filter((t) => /^cs_(test|live)_[A-Za-z0-9]+$/.test(t)).slice(0, 10);

// Devuelve los créditos de un pago (la primera vez lo comprueba con Stripe)
async function leerTicket(store, id) {
  const guardado = await store.get(`ticket_${id}`, { type: "json" });
  if (guardado) return guardado;
  if (!process.env.STRIPE_SECRET_KEY) return null;
  const r = await fetch(`https://api.stripe.com/v1/checkout/sessions/${id}`, {
    headers: { Authorization: `Bearer ${process.env.STRIPE_SECRET_KEY}` }
  });
  const s = await r.json().catch(() => ({}));
  if (!r.ok || s.payment_status !== "paid") return null;
  const p = PRODUCTOS[s.metadata?.producto];
  if (!p) return null;
  const nuevo = { fotos: p.fotos, videos: p.videos, producto: s.metadata.producto };
  await store.setJSON(`ticket_${id}`, nuevo);
  return nuevo;
}

export default async (req, context) => {
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);
  if (esDuenoDe(req)) return json({ dueno: true, fotos: 999, videos: 999 });
  try {
    const store = almacen();
    let fotos = 0, videos = 0;
    for (const id of leerTickets(req)) {
      const t = await leerTicket(store, id);
      if (t) { fotos += t.fotos; videos += t.videos; }
    }
    const d = (await store.get(`dia_${hoy()}_${ipDe(req, context)}`, { type: "json" })) || { fotos: 0, videos: 0 };
    const gratis = { fotos: Math.max(0, LIMITE_FOTOS - d.fotos), videos: Math.max(0, LIMITE_VIDEOS - d.videos) };
    return json({ fotos: fotos + gratis.fotos, videos: videos + gratis.videos, pagados: { fotos, videos }, gratis });
  } catch (e) {
    console.error("saldo:", e.message);
    return json({ fotos: 1, videos: 1, sinControl: true });
  }
};
