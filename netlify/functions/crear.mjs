// Envía un trabajo a fal.ai (cola) y devuelve las URLs para consultar el estado.
// Necesita la variable de entorno FAL_KEY en Netlify.
import { getStore } from "@netlify/blobs";

const MODELO_IMAGEN = "fal-ai/nano-banana-2/edit";
const MODELO_VIDEO = "fal-ai/kling-video/v2.6/pro/image-to-video";

const MAX_BYTES_IMAGEN = 4 * 1024 * 1024; // 4 MB por foto (ya llegan comprimidas)

const ESCENAS = {
  arbol: "sitting together on a cozy sofa next to a beautifully decorated Christmas tree with warm fairy lights",
  nieve: "walking together along a snowy village street at dusk, with Christmas lights in the shop windows",
  chimenea: "relaxing together in front of a crackling fireplace with Christmas stockings hung on the mantel",
  jerseys: "posing for a cheerful holiday portrait wearing matching knitted Christmas sweaters (the pet wears a small matching knitted sweater)",
  reyes: "in a warm Spanish living room on the morning of Three Kings Day (Reyes), surrounded by wrapped presents and a roscón de Reyes on the table"
};

// Cómo tratar las caras: fiel (por defecto) o favorecedor
const ROSTROS = {
  fiel: "Faces must look real and honest: keep natural wrinkles, skin texture, expressions and every feature exactly as in the photos. Do not beautify.",
  favorecedor: "Use flattering portrait lighting and gently refined skin, while keeping every person's real features, age and identity clearly recognizable."
};
const rostroDe = (r) => " " + (ROSTROS[r] || ROSTROS.fiel);

// "La foto que nunca nos hicimos": todos juntos en el salón de casa
const ESCENAS_REUNION = {
  sofa: "gathered together around the sofa, sitting and standing close, posing for a family photo",
  mesa: "sitting together around the table sharing a family meal, smiling and chatting",
  brindis: "raising their glasses together in a Christmas Eve toast, with some warm Christmas decoration added to the room"
};
const PROMPT_REUNION = (n, escena) =>
  `Create one single photorealistic photograph of a family gathering that takes place in the room shown in the FIRST image. ` +
  `Keep that exact room: same furniture, walls, floor, decoration, windows and light. ` +
  `Place in it, together, all the people shown in the other ${n} images (one person per image), ${escena}. ` +
  `Each of those ${n} people must appear exactly once, keeping their own face, features, hair, body type, age and identity exactly as in their photo. ` +
  `Do not add any other people. If a photo is old or black and white, show that person in natural colour matching the rest of the scene. ` +
  `Natural poses, close to each other like a loving family, consistent lighting, scale and perspective, as if it were a real photo taken that day. No text, no watermark.`;

const PROMPT_MASCOTA = (escena) =>
  `Create one single photorealistic Christmas photograph featuring the person from the first image and the pet from the second image, ${escena}. ` +
  `Keep the person's face, features, age and identity exactly as in the first image. ` +
  `Keep the pet's species, breed, markings and colours exactly as in the second image. ` +
  `Warm, cozy, natural lighting, like a real family photo. No text, no watermark.`;

const PROMPT_RESTAURAR = (colorear) =>
  `Restore this old photograph: remove scratches, dust, creases, stains and fading, and gently improve sharpness and contrast. ` +
  `Keep every face, expression, identity, pose, clothing and the composition exactly the same. Do not add or remove people or objects. ` +
  `It must still look like an authentic photograph.` +
  (colorear ? ` Colorize it with natural, realistic, period-appropriate colours.` : "");

const PROMPT_ANIMAR = {
  antigua:
    "Bring this photograph gently to life with subtle, natural, respectful movement: soft breathing, a natural blink, a slight warm smile and a small, gentle head movement. " +
    "Keep each person's face, identity, clothing and the photo's style exactly as in the original. Static camera. " +
    "The people do not talk and do not open their mouths to speak. Do not add new people or objects.",
  mascota:
    "Bring this Christmas photo gently to life: the person smiles warmly and softly strokes the pet, the pet moves naturally (looks around, wags its tail or ears). " +
    "Festive lights twinkle softly. Slow, slight camera push-in. Keep the identity of the person and the pet exactly as in the image. Nobody talks.",
  reunion:
    "Bring this family photo gently to life: everyone smiles warmly, some look at each other, small natural movements, a soft laugh, warm light. " +
    "Static camera with a very slight push-in. Keep every person's identity exactly as in the image. Nobody talks.",
  navidad:
    "Bring this Christmas photo gently to life: the people smile with joy and look at each other, the Christmas character(s) wave and greet them warmly, " +
    "festive lights twinkle softly, maybe a few snowflakes or sparkles. Slow, slight camera push-in. Keep everyone's identity exactly as in the image. Nobody talks."
};

// Personajes tradicionales (sin derechos de autor)
const PERSONAJES = {
  reyes: {
    quien: "the Three Wise Men of the Spanish tradition (Los Reyes Magos): Melchor, an elderly king with a long white beard; Gaspar, a king with a brown beard; and Baltasar, a Black king with a dark beard; all three wearing rich velvet and gold royal robes, capes and crowns, carrying gifts",
    donde: "in a majestic royal hall lit with warm golden light, with wrapped presents and an Epiphany-night atmosphere"
  },
  papanoel: {
    quien: "Santa Claus (Papá Noel), a jolly man with a big white beard, red suit with white fur trim, black belt and boots",
    donde: "in a cozy living room next to a beautifully decorated Christmas tree and a crackling fireplace"
  },
  santa_trineo: {
    quien: "Santa Claus, a jolly man with a big white beard, red suit with white fur trim, black belt and boots, next to his red wooden sleigh full of wrapped presents and his reindeer with harnesses and bells",
    donde: "outdoors on a snowy Christmas Eve night under a starry sky, with soft warm lantern light"
  },
  santa_taller: {
    quien: "Santa Claus, a jolly man with a big white beard, red suit with white fur trim, black belt and boots, together with a couple of cheerful Christmas elves in green and red outfits",
    donde: "inside Santa's cozy North Pole toy workshop, with wooden workbenches, shelves of handmade toys, wrapped presents and warm Christmas lights"
  },
  cartero: {
    quien: "the Royal Page (Cartero Real) of the Spanish Christmas tradition, a friendly young royal messenger in an elegant medieval-style velvet costume with a feathered hat",
    donde: "next to an ornate golden royal mailbox for children's letters, in a festive Spanish town square at night with Christmas lights"
  },
  olentzero: {
    quien: "Olentzero, the kind charcoal-maker of the Basque Christmas tradition: a chubby, bearded rustic man with a black Basque beret (txapela), traditional Basque farmer clothes, a pipe and a sack of gifts",
    donde: "in a snowy Basque mountain village with a stone farmhouse and warm Christmas lights"
  }
};
// Tradiciones populares poco conocidas (sección "Tradiciones que no deben perderse")
const TRADICIONES = {
  apalpador: {
    quien: "O Apalpador, the giant charcoal-maker of Galician Christmas folklore: a big, sturdy, kind man with a long red beard, dressed as a humble mountain peasant in rough wool clothes, carrying a sack of chestnuts",
    donde: "inside a stone house in the Galician mountains of O Courel on a snowy Christmas Eve, by a warm hearth, with a basket of roasted chestnuts"
  },
  olentzero: {
    quien: "Olentzero, the kind Basque charcoal-maker (a chubby bearded rustic man with a black Basque beret, traditional farmer clothes, a pipe and a sack of gifts), together with Mari Domingi, a woman in traditional Basque peasant dress with skirt, blouse and headscarf",
    donde: "in a Basque mountain village at night, next to a stone farmhouse with warm lights and a little snow"
  },
  tio: {
    quien: "a Tió de Nadal from Catalan tradition: a friendly wooden log with a smiling painted face, a red Catalan barretina cap and a small blanket over its back, standing on two little stick legs",
    donde: "in a cozy Catalan home at Christmas, with children's wooden sticks nearby and turrones and small gifts peeking out from under the blanket"
  },
  nassos: {
    quien: "L'Home dels Nassos, the Catalan New Year's Eve folk character: a cheerful man with one big, funny nose, wearing a festive old-fashioned outfit and holding a large golden key (the key that opens the new year)",
    donde: "in a narrow old street of Barcelona's Gothic Quarter on New Year's Eve, with festive lights"
  },
  zangarron: {
    quien: "El Zangarrón of Sanzoles (Zamora, Spain), a winter masquerade character wearing a colourful patchwork costume, a leather mask, a big crest of colourful ribbons on the head, cowbells at the waist and a stick in the hand",
    donde: "in the street of a small Castilian village of stone houses on a winter day after Christmas, with a festive atmosphere"
  },
  carochos: {
    quien: "Los Carochos, the two devil characters of the New Year's winter masquerade of Riofrío de Aliste (Zamora, Spain), wearing rustic traditional devil masks and dark costumes, appearing amid a cloud of smoke",
    donde: "in the street of a small stone village of the Aliste region on a cold New Year's Day, with villagers celebrating"
  },
  vijanera: {
    quien: "the zarramacos of La Vijanera (Silió, Cantabria): winter masquerade characters dressed in sheepskins, with tall pointed hats decorated with ribbons and big cowbells hanging from their waists, faces without paint",
    donde: "in a green Cantabrian mountain village on the first Sunday of January, with a festive crowd"
  },
  esteru: {
    quien: "El Esteru, the Cantabrian Christmas woodcutter: a big, kind, bearded man with a beret and a pipe, carrying an axe and a walking stick, with his donkey loaded with wooden toys",
    donde: "in a Cantabrian forest clearing in winter, with a little snow and warm light"
  }
};

const ESTILOS = {
  real: "Photorealistic, like a real professional Christmas photograph, natural warm lighting.",
  dibujo3d: "Rendered as a high-quality stylized 3D animated movie scene (generic modern 3D animation look, soft cinematic lighting). Everyone, including the people from the photo, is shown in this same 3D style while staying clearly recognizable."
};
const PROMPT_PERSONAJES = (p, estilo) =>
  `Create one single Christmas image featuring the people from the photo together with ${p.quien}, ${p.donde}. ` +
  `The people from the photo are next to the character(s), happy and close, as if they really met. ` +
  `Keep every person from the photo: same number of people, and each face, features, age and identity recognizable exactly as in the photo. ` +
  `${estilo} No text, no watermark.`;

const PROMPT_ANTES_AHORA =
  "A smooth, continuous and emotional transformation from the first frame to the last frame: the same couple gradually and naturally ages, " +
  "as if the years gently pass from their wedding day to the present day. The surroundings and clothing softly transition as well. " +
  "Warm, tender light, gentle subtle movement, they keep a soft smile. Keep both people's identities consistent throughout the whole video. " +
  "Nobody talks. No text, no extra people.";

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });

function imagenValida(s) {
  if (typeof s !== "string") return false;
  if (s.startsWith("data:image/")) return s.length * 0.75 <= MAX_BYTES_IMAGEN;
  // Resultados previos generados por fal (para animar una foto ya creada)
  try {
    const u = new URL(s);
    return (
      u.protocol === "https:" &&
      (u.hostname.endsWith(".fal.media") ||
        u.hostname === "fal.media" ||
        (u.hostname === "storage.googleapis.com" && u.pathname.startsWith("/falserverless/")))
    );
  } catch {
    return false;
  }
}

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

// Gasta un crédito: primero de lo pagado, luego de lo gratis del día. null = hay que pagar
async function cobrar(store, req, ip, clase) {
  for (const id of leerTickets(req)) {
    const t = await leerTicket(store, id);
    if (t && t[clase] > 0) {
      t[clase] -= 1;
      await store.setJSON(`ticket_${id}`, t);
      return { tipo: "ticket", id };
    }
  }
  const k = `dia_${hoy()}_${ip}`;
  const d = (await store.get(k, { type: "json" })) || { fotos: 0, videos: 0 };
  if (d[clase] < (clase === "videos" ? LIMITE_VIDEOS : LIMITE_FOTOS)) {
    d[clase] += 1;
    await store.setJSON(k, d);
    return { tipo: "gratis", k };
  }
  return null;
}

async function devolver(store, cargo, clase) {
  const k = cargo.tipo === "ticket" ? `ticket_${cargo.id}` : cargo.tipo === "gratis" ? cargo.k : null;
  if (!k) return;
  const d = await store.get(k, { type: "json" });
  if (!d) return;
  d[clase] = cargo.tipo === "ticket" ? d[clase] + 1 : Math.max(0, d[clase] - 1);
  await store.setJSON(k, d);
}

export default async (req, context) => {
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);
  if (!process.env.FAL_KEY) return json({ error: "Falta configurar la clave FAL_KEY en Netlify." }, 500);

  let body;
  try {
    body = await req.json();
  } catch {
    return json({ error: "Petición no válida." }, 400);
  }

  const { tipo } = body;
  let modelo, input, clase;

  if (tipo === "mascota") {
    const { persona, mascota, escena } = body;
    if (!imagenValida(persona) || !imagenValida(mascota)) return json({ error: "Faltan las fotos o son demasiado grandes." }, 400);
    if (!ESCENAS[escena]) return json({ error: "Escena no válida." }, 400);
    modelo = MODELO_IMAGEN;
    clase = "fotos";
    input = { prompt: PROMPT_MASCOTA(ESCENAS[escena]) + rostroDe(body.rostro), image_urls: [persona, mascota], aspect_ratio: "4:5", output_format: "jpeg", safety_tolerance: "2", num_images: 1 };
  } else if (tipo === "personajes") {
    const { foto, personaje, estilo } = body;
    if (!imagenValida(foto)) return json({ error: "Falta la foto o es demasiado grande." }, 400);
    if (!PERSONAJES[personaje] || !ESTILOS[estilo]) return json({ error: "Opción no válida." }, 400);
    modelo = MODELO_IMAGEN;
    clase = "fotos";
    input = { prompt: PROMPT_PERSONAJES(PERSONAJES[personaje], ESTILOS[estilo]) + rostroDe(body.rostro), image_urls: [foto], aspect_ratio: "4:5", output_format: "jpeg", safety_tolerance: "2", num_images: 1 };
  } else if (tipo === "tradicion") {
    const { foto, tradicion, estilo } = body;
    if (!imagenValida(foto)) return json({ error: "Falta la foto o es demasiado grande." }, 400);
    if (!TRADICIONES[tradicion] || !ESTILOS[estilo]) return json({ error: "Opción no válida." }, 400);
    modelo = MODELO_IMAGEN;
    clase = "fotos";
    input = { prompt: PROMPT_PERSONAJES(TRADICIONES[tradicion], ESTILOS[estilo]) + rostroDe(body.rostro), image_urls: [foto], aspect_ratio: "4:5", output_format: "jpeg", safety_tolerance: "2", num_images: 1 };
  } else if (tipo === "reunion") {
    const { salon, personas, escena } = body;
    if (!imagenValida(salon)) return json({ error: "Falta la foto del salón o es demasiado grande." }, 400);
    if (!Array.isArray(personas) || personas.length < 2 || personas.length > 5 || !personas.every(imagenValida))
      return json({ error: "Hacen falta entre 2 y 5 fotos de personas." }, 400);
    if (!ESCENAS_REUNION[escena]) return json({ error: "Escena no válida." }, 400);
    modelo = MODELO_IMAGEN;
    clase = "fotos"; // 1 crédito de foto = 2 versiones
    input = { prompt: PROMPT_REUNION(personas.length, ESCENAS_REUNION[escena]) + rostroDe(body.rostro), image_urls: [salon, ...personas], aspect_ratio: "4:3", output_format: "jpeg", safety_tolerance: "2", num_images: 2 };
  } else if (tipo === "restaurar") {
    const { foto, colorear } = body;
    if (!imagenValida(foto)) return json({ error: "Falta la foto o es demasiado grande." }, 400);
    modelo = MODELO_IMAGEN;
    clase = "fotos";
    input = { prompt: PROMPT_RESTAURAR(!!colorear), image_urls: [foto], aspect_ratio: "auto", output_format: "jpeg", safety_tolerance: "2", num_images: 1 };
  } else if (tipo === "animar") {
    const { foto, origen } = body;
    if (!imagenValida(foto)) return json({ error: "Falta la foto o es demasiado grande." }, 400);
    modelo = MODELO_VIDEO;
    clase = "videos";
    input = {
      prompt: PROMPT_ANIMAR[["mascota", "navidad", "reunion"].includes(origen) ? origen : "antigua"],
      start_image_url: foto,
      duration: "5",
      generate_audio: false,
      negative_prompt: "talking, speaking, lip sync, distorted face, extra people, blur, low quality"
    };
  } else if (tipo === "antesyahora") {
    const { antes, ahora } = body;
    if (!imagenValida(antes) || !imagenValida(ahora)) return json({ error: "Faltan las fotos o son demasiado grandes." }, 400);
    modelo = MODELO_VIDEO;
    clase = "videos";
    input = {
      prompt: PROMPT_ANTES_AHORA,
      start_image_url: antes,
      end_image_url: ahora,
      duration: "5",
      generate_audio: false,
      negative_prompt: "talking, speaking, distorted face, identity change, extra people, text, blur, low quality"
    };
  } else {
    return json({ error: "Tipo no válido." }, 400);
  }

  const ip = ipDe(req, context);
  let store = null, cargo = { tipo: "dueno" };
  if (!esDuenoDe(req)) {
    try {
      store = almacen();
      cargo = await cobrar(store, req, ip, clase);
    } catch (e) {
      // Si el almacén falla no bloqueamos a nadie (el saldo prepago de fal pone el tope real)
      console.error("Créditos no comprobados:", e.message);
      cargo = { tipo: "sin-control" };
      store = null;
    }
    if (!cargo) {
      return json({
        pagar: true, clase,
        error: clase === "videos" ? "Los vídeos son de pago (2 €)." : "Ya has usado tu foto gratis de hoy."
      }, 402);
    }
  }

  const r = await fetch(`https://queue.fal.run/${modelo}`, {
    method: "POST",
    headers: { Authorization: `Key ${process.env.FAL_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify(input)
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok || !data.status_url) {
    console.error("fal error", r.status, JSON.stringify(data).slice(0, 500));
    if (store) await devolver(store, cargo, clase).catch(() => {});
    return json({ error: "El servicio de IA no ha aceptado la petición. Prueba con otra foto." }, 502);
  }
  // Apuntamos el trabajo para devolver el crédito si la IA falla después
  if (store && data.request_id) await store.setJSON(`trabajo_${data.request_id}`, { cargo, clase }).catch(() => {});
  return json({ status_url: data.status_url, response_url: data.response_url });
};
