// Crea el pago en Stripe y devuelve la dirección a la que mandar al cliente.
// Necesita STRIPE_SECRET_KEY (sk_test_... para pruebas, sk_live_... para cobrar de verdad).
const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });

const PRODUCTOS = {
  foto: { nombre: "1 foto con IA en alta calidad", centimos: 100 },
  video: { nombre: "1 vídeo con IA (con letras, música y su foto incluida)", centimos: 200 },
  pack: { nombre: "Pack de 3 vídeos con IA (con sus fotos incluidas)", centimos: 500 }
};
// Versión en inglés (/en/): mismos productos y créditos, en dólares
const PRODUCTOS_USD = {
  foto: { nombre: "1 AI photo in high quality", centimos: 199 },
  video: { nombre: "1 AI video (with text, music and its photo included)", centimos: 299 },
  pack: { nombre: "Pack of 3 AI videos (photos included)", centimos: 699 }
};

export default async (req) => {
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);
  if (!process.env.STRIPE_SECRET_KEY) return json({ error: "Los pagos todavía no están activados." }, 500);

  let body;
  try { body = await req.json(); } catch { return json({ error: "Petición no válida." }, 400); }
  const usd = body.moneda === "usd";
  const p = (usd ? PRODUCTOS_USD : PRODUCTOS)[body.producto];
  if (!p) return json({ error: "Producto no válido." }, 400);

  const web = process.env.URL || new URL(req.url).origin;
  const f = new URLSearchParams({
    mode: "payment",
    locale: usd ? "en" : "es",
    success_url: `${web}${usd ? "/en/" : "/"}?pago={CHECKOUT_SESSION_ID}`,
    cancel_url: `${web}${usd ? "/en/" : "/"}?pago=cancelado`,
    "line_items[0][quantity]": "1",
    "line_items[0][price_data][currency]": usd ? "usd" : "eur",
    "line_items[0][price_data][unit_amount]": String(p.centimos),
    "line_items[0][price_data][product_data][name]": p.nombre,
    "metadata[producto]": body.producto,
    "payment_intent_data[description]": `${usd ? "Christmas with Your Loved Ones" : "Navidad con los tuyos"}: ${p.nombre}`
  });
  const r = await fetch("https://api.stripe.com/v1/checkout/sessions", {
    method: "POST",
    headers: { Authorization: `Bearer ${process.env.STRIPE_SECRET_KEY}`, "Content-Type": "application/x-www-form-urlencoded" },
    body: f
  });
  const s = await r.json().catch(() => ({}));
  if (!r.ok || !s.url) {
    console.error("Stripe", r.status, JSON.stringify(s).slice(0, 400));
    return json({ error: "No se ha podido abrir el pago. Inténtalo en un momento." }, 502);
  }
  return json({ url: s.url });
};
