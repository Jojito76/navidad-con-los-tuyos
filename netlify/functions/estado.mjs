// Consulta el estado de un trabajo en la cola de fal.ai y, si ha terminado, devuelve la URL del resultado.
// Si la IA falla, devuelve el crédito gastado.
import { getStore } from "@netlify/blobs";

async function reembolsar(status_url) {
  try {
    const id = (status_url.match(/\/requests\/([^/]+)/) || [])[1];
    if (!id) return;
    const store = getStore({ name: "creditos", consistency: "strong" });
    const t = await store.get(`trabajo_${id}`, { type: "json" });
    if (!t) return;
    await store.delete(`trabajo_${id}`); // solo una vez
    const { cargo, clase } = t;
    const k = cargo.tipo === "ticket" ? `ticket_${cargo.id}` : cargo.tipo === "gratis" ? cargo.k : null;
    if (!k) return;
    const d = await store.get(k, { type: "json" });
    if (!d) return;
    d[clase] = cargo.tipo === "ticket" ? d[clase] + 1 : Math.max(0, d[clase] - 1);
    await store.setJSON(k, d);
  } catch (e) {
    console.error("No se pudo devolver el crédito:", e.message);
  }
}
const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });

const esUrlCola = (s) => typeof s === "string" && s.startsWith("https://queue.fal.run/");

export default async (req) => {
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);
  if (!process.env.FAL_KEY) return json({ error: "Falta configurar la clave FAL_KEY en Netlify." }, 500);

  let body;
  try {
    body = await req.json();
  } catch {
    return json({ error: "Petición no válida." }, 400);
  }
  const { status_url, response_url } = body;
  // Solo reenviamos la clave a la cola de fal, nunca a otra dirección
  if (!esUrlCola(status_url) || !esUrlCola(response_url)) return json({ error: "Petición no válida." }, 400);

  const auth = { Authorization: `Key ${process.env.FAL_KEY}` };
  const s = await fetch(status_url, { headers: auth });
  const est = await s.json().catch(() => ({}));

  if (est.status === "IN_QUEUE" || est.status === "IN_PROGRESS") {
    return json({ estado: "procesando", posicion: est.queue_position ?? null });
  }
  if (est.status !== "COMPLETED") {
    await reembolsar(status_url);
    return json({ estado: "error", error: "No se ha podido generar. Prueba con otra foto." });
  }

  const r = await fetch(response_url, { headers: auth });
  const res = await r.json().catch(() => ({}));
  if (!r.ok) {
    await reembolsar(status_url);
    console.error("fal resultado", r.status, JSON.stringify(res).slice(0, 500));
    const filtro = JSON.stringify(res).toLowerCase().includes("safety") || JSON.stringify(res).toLowerCase().includes("content");
    return json({
      estado: "error",
      error: filtro
        ? "La IA ha rechazado esta foto por sus normas de seguridad. Prueba con otra."
        : "No se ha podido generar. Prueba con otra foto."
    });
  }

  const url = res?.video?.url || res?.images?.[0]?.url;
  if (!url) await reembolsar(status_url);
  if (!url) return json({ estado: "error", error: "La IA no ha devuelto resultado. Prueba con otra foto." });
  const urls = (res?.images || []).map((i) => i.url).filter(Boolean);
  return json({ estado: "listo", url, urls, tipo: res?.video?.url ? "video" : "imagen" });
};
