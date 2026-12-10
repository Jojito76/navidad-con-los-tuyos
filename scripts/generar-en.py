# Genera en/index.html (versión para EE. UU.) a partir de index.html.
# Uso: python3 scripts/generar-en.py
# Si cambias textos de la versión española y este script falla en un "assert",
# es que uno de los textos que traduce ya no existe: ajusta la línea correspondiente.
import re, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
h = (RAIZ / "index.html").read_text(encoding="utf-8")


def R(viejo, nuevo, todas=False):
    global h
    n = h.count(viejo)
    assert n >= 1, f"No encontrado: {viejo[:80]!r}"
    assert todas or n == 1, f"Aparece {n} veces: {viejo[:80]!r}"
    h = h.replace(viejo, nuevo)


def bloque(inicio, fin, nuevo):
    """Sustituye desde 'inicio' hasta 'fin' (incluido) por 'nuevo'."""
    global h
    i = h.index(inicio)
    j = h.index(fin, i) + len(fin)
    h = h[:i] + nuevo + h[j:]


SITE = "https://navidad-con-los-tuyos.netlify.app"

# ---------- Cabecera, idioma, SEO ----------
bloque('<!-- seo-es -->', '<!-- /seo-es -->', '')
R('<html lang="es">', '<html lang="en">')
R('<title>Navidad con los tuyos · Recuerdos con IA</title>',
  '<title>Christmas Photo with Santa & Your Pet · AI Holiday Memories</title>')
R('<meta name="description" content="Da vida a tus fotos antiguas y crea tu foto navideña con tu mascota. Recreaciones con IA, hechas con cariño.">',
  '<meta name="description" content="Get your photo with Santa Claus, a Christmas photo with your pet, bring old family photos to life and write a free letter to Santa. AI holiday memories, made with love.">\n'
  f'<link rel="canonical" href="{SITE}/en/">\n'
  f'<link rel="alternate" hreflang="en-us" href="{SITE}/en/">\n'
  f'<link rel="alternate" hreflang="es" href="{SITE}/">')

# Estética navideña americana: rojo, blanco, verde abeto y cuadro "buffalo plaid"
R('</style>', '''  /* ---- US edition ---- */
  :root{ --noche:#14261c; --noche2:#1d3527; --granate:#b3202a; --granate2:#c8333b; --oro:#d6b15e; }
  header:before{content:"";display:block;height:12px;max-width:260px;margin:0 auto 24px;border-radius:6px;
    background-color:#b3202a;background-image:linear-gradient(90deg,rgba(0,0,0,.45) 50%,transparent 50%),linear-gradient(rgba(0,0,0,.45) 50%,transparent 50%);
    background-size:16px 16px;box-shadow:0 2px 10px rgba(0,0,0,.3)}
  .idioma{display:inline-block;margin-top:14px;font-size:13px;color:var(--oro);text-decoration:none;border:1px solid rgba(214,177,94,.45);border-radius:99px;padding:4px 12px}
</style>''')

bloque('<header>', '</header>', '''<header>
    <div class="sello">✦ AI Holiday Memories ✦</div>
    <h1>Christmas with<br><em>Your Loved Ones</em></h1>
    <p>Your photo with Santa Claus, a cozy Christmas photo with your pet, old family photos that move again, and a free letter to Santa for the kids.</p>
    <a class="idioma" href="/" hreflang="es" lang="es">🇪🇸 Versión en español</a>
  </header>''')

# ---------- Menú: solo lo que tiene sentido en EE. UU. (el resto sigue oculto para no romper el código) ----------
bloque('<nav class="menu" role="tablist">', '</nav>', '''<nav class="menu" role="tablist">
    <button class="opcion destacada" role="tab" aria-selected="true" data-panel="personajes">
      <span class="ico">🎅</span><div><b>Photo with Santa</b><small>You, the kids or the whole family with Santa Claus, with your own greeting</small></div>
    </button>
    <button class="opcion destacada" role="tab" aria-selected="false" data-panel="carta">
      <span class="ico">✉️</span><div><b>Letter to Santa <span class="nuevo">Free</span></b><small>Kids dictate it, it writes itself on vintage paper and goes to the North Pole mailbox</small></div>
    </button>
    <button class="opcion" role="tab" aria-selected="false" data-panel="mascota">
      <span class="ico">🐾</span><b>Photo with your pet</b><small>A Christmas scene together</small>
    </button>
    <button class="opcion" role="tab" aria-selected="false" data-panel="antigua">
      <span class="ico">🕯️</span><b>Bring an old photo to life</b><small>Restore it and add gentle movement</small>
    </button>
    <button class="opcion" role="tab" aria-selected="false" data-panel="antesyahora" style="display:none"></button>
    <button class="opcion" role="tab" aria-selected="false" data-panel="reunion" style="display:none"></button>
    <button class="opcion" role="tab" aria-selected="false" data-panel="tradiciones" style="display:none"></button>
  </nav>''')

R('<section class="panel" id="panel-antesyahora">', '<section class="panel" id="panel-antesyahora" hidden>')

# ---------- Panel: Santa ----------
bloque('<!-- PERSONAJES -->', '</section>', '''<!-- PERSONAJES -->
    <section class="panel" id="panel-personajes">
      <h2>Your photo with Santa</h2>
      <p class="intro">Upload a photo of yourself, the kids or the whole family and you'll appear with Santa Claus. With your own greeting written on it and, if you like, gentle movement.</p>

      <div class="fotos">
        <label class="zona una" data-zona="personajes">
          <input type="file" accept="image/*">
          <div class="ico">👨‍👩‍👧</div><b>Tap to upload your photo</b><span>Facing the camera, in good light</span>
        </label>
      </div>

      <div class="grupo">
        <label class="tit">Where do you meet Santa?</label>
        <div class="chips" id="pj-personaje">
          <button class="chip" data-v="papanoel" data-felicitacion="Merry Christmas!" aria-pressed="true">🎄 By the tree</button>
          <button class="chip" data-v="santa_trineo" data-felicitacion="Merry Christmas!" aria-pressed="false">🛷 Sleigh &amp; reindeer</button>
          <button class="chip" data-v="santa_taller" data-felicitacion="Happy Holidays!" aria-pressed="false">🧝 Santa's workshop</button>
        </div>
      </div>
      <div class="grupo">
        <label class="tit">Style</label>
        <div class="chips" id="pj-estilo">
          <button class="chip" data-v="real" aria-pressed="true">📸 Real photo</button>
          <button class="chip" data-v="dibujo3d" aria-pressed="false">✨ 3D animated movie look</button>
        </div>
      </div>

      <div class="dos-campos" style="margin-top:16px">
        <label class="campo"><span>Greeting</span><input id="pj-felicitacion" maxlength="30" value="Merry Christmas!"></label>
        <label class="campo"><span>Signed <small style="font-weight:400">(optional)</small></span><input id="pj-firma" maxlength="30" placeholder="The Johnson Family"></label>
      </div>

      <div class="grupo">
        <label class="tit">Faces</label>
        <div class="chips rostro">
          <button class="chip" data-v="fiel" aria-pressed="true">🙂 True to life</button>
          <button class="chip" data-v="favorecedor" aria-pressed="false">✨ Flattering</button>
        </div>
      </div>

      <div class="consentimiento">
        <label class="check" style="margin:0"><input type="checkbox" class="acepto">
          <span>I have the right to use this photo (it's mine, my family's, or I have permission) and I understand the result is an <b>AI recreation</b>.</span></label>
      </div>

      <button class="boton" id="btn-personajes" disabled>🎁 Create our photo</button>
      <p class="coste">1 free photo per day; after that, $1.99 · takes about 20 seconds. Bring it to life: $2.99.</p>
    </section>''')

# ---------- Panel: carta a Santa ----------
bloque('<!-- CARTA A LOS REYES -->', '</section>', '''<!-- CARTA A SANTA -->
    <section class="panel" id="panel-carta" hidden>
      <h2>Letter to Santa</h2>
      <p class="intro">The kids dictate, you hold the phone, and the letter writes itself on old-fashioned paper. Then it's off to the North Pole mailbox… with a PDF copy to keep at home. Free.</p>

      <div class="dos-campos">
        <label class="campo"><span>Child's name</span><input id="ca-nombre" maxlength="30" placeholder="Emma"></label>
        <label class="campo"><span>Age <small style="font-weight:400">(optional)</small></span><input id="ca-edad" type="number" inputmode="numeric" min="1" max="17" placeholder="7"></label>
      </div>

      <div class="grupo">
        <label class="tit">What would they like to tell Santa?</label>
        <button class="boton dictar" id="ca-dictar">🎙️ Tap and dictate</button>
        <textarea class="texto" id="ca-texto" placeholder="I've been really good this year. For Christmas I would love…"></textarea>
        <p class="consejo">💡 Say "comma", "period" or "new paragraph" to organize the letter. If something comes out wrong, just fix it here by typing.</p>
      </div>

      <button class="boton" id="ca-ver" disabled>✉️ See our letter</button>

      <div id="ca-borrador" hidden>
        <p class="paso" style="margin-top:18px">Here's how it looks (draft)</p>
        <img class="carta-img" id="ca-img" alt="Letter to Santa">
        <div class="acciones">
          <button class="boton" id="ca-enviar">📮 Send it to Santa</button>
          <button class="boton sec" id="ca-pdf">💾 Save PDF</button>
        </div>
        <p class="coste">🔒 The letter never leaves your phone: this site doesn't store it and nobody sees it.</p>
      </div>

      <div class="historia">
        <h3>📜 A little history</h3>
        <div class="dato"><b>The poem that shaped Santa</b><p>"A Visit from St. Nicholas" ("'Twas the night before Christmas"), first published in 1823, gave Santa his sleigh, his eight reindeer and his trip down the chimney.</p></div>
        <div class="dato"><b>The red suit came from a magazine</b><p>Cartoonist Thomas Nast drew Santa for Harper's Weekly for decades starting in the 1860s, and helped fix the jolly, bearded Santa who lives at the North Pole.</p></div>
        <div class="dato"><b>Santa gets a lot of mail</b><p>The U.S. Postal Service has helped answer letters to Santa for over a hundred years through its Operation Santa program, so families in need get a reply and a gift.</p></div>
        <div class="dato"><b>Santa has a postal code</b><p>In Canada, letters addressed to Santa at the North Pole use the postal code H0H 0H0 — "ho ho ho".</p></div>
      </div>
    </section>''')

# ---------- Panel: foto antigua ----------
bloque('<!-- FOTO ANTIGUA -->', '</section>', '''<!-- FOTO ANTIGUA -->
    <section class="panel" id="panel-antigua" hidden>
      <h2>Bring an old photo to life</h2>
      <p class="intro">Upload a family photo, your grandparents, that Christmas back in the 70s… We add soft, natural movement: a blink, a smile. No voices, no words.</p>

      <div class="fotos">
        <label class="zona una" data-zona="antigua">
          <input type="file" accept="image/*">
          <div class="ico">🖼️</div><b>Tap to upload the photo</b><span>Works best when faces are clearly visible</span>
        </label>
      </div>

      <div class="grupo">
        <label class="check"><input type="checkbox" id="restaurar" checked>
          <span>Restore before animating<small>Removes scratches and stains. Recommended for old photos.</small></span></label>
        <label class="check"><input type="checkbox" id="colorear">
          <span>Add color<small>Only if the photo is black and white.</small></span></label>
      </div>

      <div class="consentimiento">
        <label class="check" style="margin:0"><input type="checkbox" class="acepto">
          <span>I have the right to use this photo (it's mine, my family's, or I have permission) and I understand the result is an <b>AI recreation</b>.</span></label>
      </div>

      <button class="boton" id="btn-antigua" disabled>✨ Bring it to life</button>
      <p class="coste">Video: $2.99 (restoration included) · takes 1 to 3 minutes.</p>
    </section>''')

# ---------- Panel: mascota ----------
bloque('<!-- MASCOTA -->', '</section>', '''<!-- MASCOTA -->
    <section class="panel" id="panel-mascota" hidden>
      <h2>Christmas photo with your pet</h2>
      <p class="intro">Upload a photo of yourself and one of your pet, pick a scene and we'll put you together in a Christmas photo. Then, if you like, bring it to life.</p>

      <div class="fotos dos">
        <label class="zona" data-zona="persona">
          <input type="file" accept="image/*">
          <div class="ico">🙂</div><b>You</b><span>Facing the camera, good light</span>
        </label>
        <label class="zona" data-zona="mascota">
          <input type="file" accept="image/*">
          <div class="ico">🐶</div><b>Your pet</b><span>Whole body visible</span>
        </label>
      </div>

      <div class="grupo">
        <label class="tit">Pick a scene</label>
        <div class="chips" id="escenas">
          <button class="chip" data-escena="arbol" aria-pressed="true">🎄 By the tree</button>
          <button class="chip" data-escena="chimenea" aria-pressed="false">🔥 By the fireplace</button>
          <button class="chip" data-escena="nieve" aria-pressed="false">❄️ Snowy walk</button>
          <button class="chip" data-escena="jerseys" aria-pressed="false">🧶 Matching sweaters</button>
        </div>
      </div>

      <div class="grupo">
        <label class="tit">Faces</label>
        <div class="chips rostro">
          <button class="chip" data-v="fiel" aria-pressed="true">🙂 True to life</button>
          <button class="chip" data-v="favorecedor" aria-pressed="false">✨ Flattering</button>
        </div>
      </div>

      <div class="consentimiento">
        <label class="check" style="margin:0"><input type="checkbox" class="acepto">
          <span>I have the right to use these photos (they're mine or I have permission) and I understand the result is an <b>AI recreation</b>.</span></label>
      </div>

      <button class="boton" id="btn-mascota" disabled>🎁 Create our photo</button>
      <p class="coste">1 free photo per day; after that, $1.99 · takes about 20 seconds.</p>
    </section>''')

# ---------- Ventana de pago ----------
bloque('<div class="velo" id="pago"', '</div>\n  </div>', '''<div class="velo" id="pago" hidden role="dialog" aria-modal="true" aria-labelledby="pago-tit">
    <div class="ventana">
      <button class="cerrar" data-cerrar aria-label="Close">✕</button>
      <h3 id="pago-tit">A little nudge 🎁</h3>
      <p id="pago-motivo"></p>
      <div class="planes">
        <label class="plan"><input type="radio" name="plan" value="foto"><span class="p-precio">$1.99</span><span class="p-nombre">1 photo</span><span class="p-desc">High quality, with your greeting</span></label>
        <label class="plan"><input type="radio" name="plan" value="video"><span class="p-precio">$2.99</span><span class="p-nombre">1 video</span><span class="p-desc">With text, music and its photo included</span></label>
        <label class="plan"><input type="radio" name="plan" value="pack"><span class="etq">For the whole family</span><span class="p-precio">$6.99</span><span class="p-nombre">3 videos</span><span class="p-desc">Photos included · save $1.98</span></label>
      </div>
      <label class="check"><input type="checkbox" id="pago-acepto"><span>Create it right away. I understand that, as digital content, it can't be returned once it starts being created. <small>If the AI fails, your credit is refunded automatically.</small></span></label>
      <button class="boton" id="pago-ir" disabled>Pay by card</button>
      <p class="coste">Secure payment with Stripe. This site never sees or stores your card. Whatever you uploaded will be waiting for you when you come back.</p>
    </div>
  </div>''')

# ---------- Buzón del Polo Norte ----------
R('<div class="s-lacre">👑</div>', '<div class="s-lacre">🎅</div>')
R('<div class="b-corona">👑</div>', '<div class="b-corona">⭐</div>')
R('<div class="b-texto">CARTAS A<br>SUS MAJESTADES<br>DE ORIENTE</div>', '<div class="b-texto">LETTERS TO<br>SANTA CLAUS<br>NORTH POLE</div>')
R('aria-label="Enviando la carta"', 'aria-label="Sending the letter"')
R('<h3>✨ ¡Carta entregada!</h3>', '<h3>✨ Letter delivered!</h3>')
R('<p id="b-msg">Sus Majestades ya la tienen. Ahora, a portarse bien hasta el 6 de enero.</p>', '<p id="b-msg">Santa has it now. Time to be extra good until Christmas Eve!</p>')
R('<button class="boton" id="b-pdf">💾 Guardar copia</button><button class="boton sec" id="b-cerrar">Cerrar</button>',
  '<button class="boton" id="b-pdf">💾 Save a copy</button><button class="boton sec" id="b-cerrar">Close</button>')
R('<p class="coste">Para los papás: la carta no sale de vuestro móvil. Guardad la copia para leer la lista con calma 😉</p>',
  '<p class="coste">For the grown-ups: the letter never leaves your phone. Save the copy so you can read the wish list later 😉</p>')
R('<h3>Aviso legal y condiciones</h3>', '<h3>Legal notice &amp; terms</h3>')
R('aria-label="Cerrar">✕</button>\n      <h3>Legal', 'aria-label="Close">✕</button>\n      <h3>Legal')

# ---------- Pie ----------
bloque('<footer>', '</footer>', '''<footer>
    <p><b>Your photos are not stored on this site.</b> They're sent to the AI service only to create the result.</p>
    <p>Don't upload photos of celebrities or of other people without their permission. Everything created here is an AI recreation and is labeled as such.</p>
    <p><a href="#" id="abrir-legal">Legal notice, prices &amp; privacy</a> · <a href="/" hreflang="es">Versión en español</a></p>
    <p>Made with love in Spain ✦ 2026</p>
  </footer>''')

# ================= JavaScript =================
R('personaje: "reyes",', 'personaje: "papanoel",')

# Errores del servidor (vienen en español): los traducimos
R('''  if (!r.ok) throw new Error(d.error || "Algo ha fallado. Inténtalo de nuevo.");''',
  '''  if (!r.ok) throw new Error(enIngles(d.error));''')
R('''const MENSAJES = {''', '''const ERRORES_EN = {
  "Ya has usado tu foto gratis de hoy.": "You've already used today's free photo.",
  "Falta la foto o es demasiado grande.": "The photo is missing or too large.",
  "Faltan las fotos o son demasiado grandes.": "The photos are missing or too large.",
  "El servicio de IA no ha aceptado la petición. Prueba con otra foto.": "The AI service didn't accept this request. Please try another photo.",
  "No se ha podido generar. Prueba con otra foto.": "We couldn't create it. Please try another photo.",
  "La IA no ha devuelto resultado. Prueba con otra foto.": "The AI didn't return a result. Please try another photo.",
  "Los pagos todavía no están activados.": "Payments aren't enabled yet.",
  "No se ha podido abrir el pago. Inténtalo en un momento.": "We couldn't open checkout. Please try again in a moment."
};
function enIngles(t) { return (t && ERRORES_EN[t]) || "Something went wrong. Please try again."; }
const MENSAJES = {''')
R('''if (e.estado === "error") throw new Error(e.error);''', '''if (e.estado === "error") throw new Error(enIngles(e.error));''')
R('''const e = new Error(d.error); e.pagar = true;''', '''const e = new Error(enIngles(d.error)); e.pagar = true;''')

R('restaurar: ["Quitando el polvo de los años…", "Arreglando arañazos…", "Devolviendo el brillo…"],',
  'restaurar: ["Dusting off the years…", "Fixing the scratches…", "Bringing back the shine…"],')
R('video: ["Despertando el recuerdo…", "Encendiendo las velas…", "Dando el primer parpadeo…", "Ya casi, con calma…", "Los buenos recuerdos no se hacen con prisa…"],',
  'video: ["Waking up the memory…", "Lighting the candles…", "The very first blink…", "Almost there…", "Good memories take their time…"],')
R('personajes: ["Avisando a Sus Majestades…", "Cepillando las barbas…", "Envolviendo los regalos…", "Buscando el mejor sitio para la foto…"],',
  'personajes: ["Calling the North Pole…", "Brushing Santa\'s beard…", "Wrapping the presents…", "Finding the best spot for the photo…"],')
R('mascota: ["Colgando las luces del árbol…", "Peinando a tu mascota…", "Buscando la mejor luz…", "Sonriendo para la foto…"]',
  'mascota: ["Hanging the tree lights…", "Brushing your pet…", "Finding the best light…", "Say cheese…"]')
R('"Está tardando demasiado. Inténtalo de nuevo en un rato."', '"This is taking too long. Please try again in a little while."')
R('alert("No hemos podido leer esa imagen. Prueba con otra (JPG o PNG).");', 'alert("We couldn\'t read that image. Please try another one (JPG or PNG).");')

R('Recreación con IA', 'AI recreation', todas=True)
R('<button class="boton sec" id="descargar">⬇️ Descargar</button>', '<button class="boton sec" id="descargar">⬇️ Download</button>')
R('<button class="boton sec" id="compartir">📤 Compartir</button>', '<button class="boton sec" id="compartir">📤 Share</button>')
R('"Mira lo que he hecho ✨ (recreación con IA)"', '"Look what I made ✨ (AI recreation) — navidad-con-los-tuyos.netlify.app/en/"')
R('title: "Navidad con los tuyos", text: texto', 'title: "Christmas with Your Loved Ones", text: texto')
R('"Vuelve a esta pestaña para terminar el vídeo…"', '"Come back to this tab to finish the video…"')
R('"Montando el vídeo…"', '"Putting the video together…"')
R('"No se pudo montar el vídeo (mantén la pestaña a la vista)"', '"Couldn\'t put the video together (keep this tab open and visible)"')
R('Preparando el vídeo para compartir…', 'Getting the video ready to share…')
R('"No se pudo cargar el vídeo"', '"Couldn\'t load the video"')
R('"Este navegador no permite montar el vídeo"', '"This browser can\'t put the video together"')

# Saldo y pago
R('"<span>👑 Modo dueño: sin límites</span>"', '"<span>👑 Owner mode: unlimited</span>"')
R('''`<span>Te quedan <b>${s.fotos}</b> foto${s.fotos === 1 ? "" : "s"} y <b>${s.videos}</b> vídeo${s.videos === 1 ? "" : "s"}</span><button class="enlace" id="comprar-mas">Comprar más</button>`''',
  '''`<span>You have <b>${s.fotos}</b> photo${s.fotos === 1 ? "" : "s"} and <b>${s.videos}</b> video${s.videos === 1 ? "" : "s"} left</span><button class="enlace" id="comprar-mas">Buy more</button>`''')
R('"Los vídeos cuestan 2 €: lo justo para pagar la IA que los hace. Con la foto que necesiten incluida."',
  '"Videos are $2.99 — just enough to pay for the AI that makes them. The photo they need is included."')
R('"Ya has usado tu foto gratis de hoy. Por 1 € puedes seguir creando ahora mismo."',
  '"You\'ve used today\'s free photo. For $1.99 you can keep creating right now."')
R('"Elige lo que necesites:"', '"Choose what you need:"')
R('{ foto: "1 €", video: "2 €", pack: "5 €" }', '{ foto: "$1.99", video: "$2.99", pack: "$6.99" }')
R('`Pagar ${precio} con tarjeta`', '`Pay ${precio} by card`')
R('b.textContent = "Abriendo el pago…";', 'b.textContent = "Opening checkout…";')
R('await api("pagar", { producto: $(\'input[name="plan"]:checked\').value })',
  'await api("pagar", { producto: $(\'input[name="plan"]:checked\').value, moneda: "usd" })')

# Aviso legal en inglés
i = h.index('$("#legal-texto").innerHTML = `')
j = h.index('`;', i) + 2
h = h[:i] + '''$("#legal-texto").innerHTML = `
    <h4>Owner</h4>
    <p>${TITULAR.nombre} · Spanish tax ID (NIF) ${TITULAR.nif}<br>${TITULAR.domicilio}, Spain<br><a href="mailto:${TITULAR.email}">${TITULAR.email}</a></p>
    <h4>What we offer and prices</h4>
    <ul><li>1 free photo per person per day.</li><li>1 photo: $1.99 · 1 video (photo included): $2.99 · Pack of 3 videos: $6.99. Prices in US dollars; your bank may apply its own currency conversion fees.</li>
    <li>Credits are saved in this browser and don't expire while the site is active.</li></ul>
    <h4>Digital content and refunds</h4>
    <p>Photos and videos are created on the spot. By paying, you agree that the content can't be returned once it starts being created. If the AI fails or rejects the photo, your credit is refunded automatically. For any problem, email ${TITULAR.email}.</p>
    <h4>Rules of use</h4>
    <p>Only upload photos of yourself, your family or people who have given you permission. No photos of celebrities and no offensive content. Everything created here is an AI recreation and is labeled as such.</p>
    <h4>Privacy</h4>
    <p>This site doesn't store your photos. They're sent to our AI provider (fal.ai) only to create the result. Payments are handled by Stripe: this site never sees or stores your card. Your IP address is recorded temporarily to apply the daily free limit. For any privacy request, email ${TITULAR.email}.</p>`;''' + h[j:]

# Flujos
R('✨ Darle movimiento · 2 €', '✨ Bring it to life · $2.99', todas=True)
R('<span>Con música de caja de música</span>', '<span>With music-box music</span>', todas=True)
R('Vídeo de unos 8 segundos con tu felicitación · tarda 1–3 minutos', 'About an 8-second video with your greeting · takes 1–3 minutes')
R('Vídeo de 5 segundos · tarda 1–3 minutos', '5-second video · takes 1–3 minutes')
R('"Dándole movimiento (1–3 min)"', '"Bringing it to life (1–3 min)"', todas=True)
R('"Paso 2 de 2 · Dándole movimiento (1–3 min)"', '"Step 2 of 2 · Bringing it to life (1–3 min)"')
R('"Paso 1 de 2 · Restaurando la foto"', '"Step 1 of 2 · Restoring the photo"')
R('🖼️ Ver la foto</button>', '🖼️ See the photo</button>', todas=True)
R('🖼️ Ver también la foto restaurada', '🖼️ Also see the restored photo')

# Carta a Santa
R('const MESES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];',
  'const MESES = ["January","February","March","April","May","June","July","August","September","October","November","December"];')
R('''function interpretar(t) {
  return t.replace(/\\s*punto y aparte\\s*/gi, ".\\n").replace(/\\s*nueva l[ií]nea\\s*/gi, "\\n")
    .replace(/\\s*punto y seguido\\s*/gi, ". ").replace(/\\s*\\bpunto\\b\\s*/gi, ". ")
    .replace(/\\s*\\bcoma\\b\\s*/gi, ", ").replace(/\\s*(signo de )?exclamaci[oó]n\\s*/gi, "! ")
    .replace(/\\s*(signo de )?interrogaci[oó]n\\s*/gi, "? ");
}''', '''function interpretar(t) {
  return t.replace(/\\s*new paragraph\\s*/gi, ".\\n").replace(/\\s*new line\\s*/gi, "\\n")
    .replace(/\\s*\\b(period|full stop)\\b\\s*/gi, ". ")
    .replace(/\\s*\\bcomma\\b\\s*/gi, ", ").replace(/\\s*exclamation (point|mark)\\s*/gi, "! ")
    .replace(/\\s*question mark\\s*/gi, "? ");
}''')
R('b.textContent = escuchando ? "⏹️ Escuchando… pulsa para parar" : "🎙️ Pulsa y dicta";',
  'b.textContent = escuchando ? "⏹️ Listening… tap to stop" : "🎙️ Tap and dictate";')
R('alert("Este navegador no permite dictar desde la web. Toca el cuadro de texto y usa el micrófono del teclado del móvil: funciona igual.");',
  'alert("This browser doesn\'t allow dictation from a website. Tap the text box and use the microphone on your phone\'s keyboard — it works just as well.");')
R('rec.lang = "es-ES";', 'rec.lang = "en-US";')
R('alert("Hace falta dar permiso al micrófono para dictar. También podéis usar el micrófono del teclado del móvil.");',
  'alert("Please allow microphone access to dictate. You can also use the microphone on your phone\'s keyboard.");')
R('x.font = "86px serif"; x.fillText("👑", W / 2, 175);', 'x.font = "86px serif"; x.fillText("🎄", W / 2, 175);')
R('x.fillText(carta.para === "tres" ? "Queridos Reyes Magos:" : `Querido Rey ${carta.para}:`, margen, 300);',
  'x.fillText("Dear Santa,", margen, 300);')
R('x.fillText("Con mucho cariño,", W - margen, H - 300);', 'x.fillText("Love,", W - margen, H - 300);')
R('x.fillText(`(${edad} años)`, W - margen, H - 172);', 'x.fillText(`(age ${edad})`, W - margen, H - 172);')
R('x.fillText(`${hoy.getDate()} de ${MESES[hoy.getMonth()]} de ${hoy.getFullYear()}`, margen, H - 225);',
  'x.fillText(`${MESES[hoy.getMonth()]} ${hoy.getDate()}, ${hoy.getFullYear()}`, margen, H - 225);')
R('x.fillText("(sigue…)", W - margen, H - 150);', 'x.fillText("(continued…)", W - margen, H - 150);')
R('`navidad-con-los-tuyos.netlify.app · ${i + 1}/${hojas.length}` : "navidad-con-los-tuyos.netlify.app"',
  '`navidad-con-los-tuyos.netlify.app/en · ${i + 1}/${hojas.length}` : "navidad-con-los-tuyos.netlify.app/en"')
R('b.textContent = "Escribiendo con buena letra…";', 'b.textContent = "Writing it out neatly…";')
R('alert("No se ha podido preparar la carta. Inténtalo de nuevo.");', 'alert("We couldn\'t prepare the letter. Please try again.");')
R('b.textContent = "✉️ Ver nuestra carta";', 'b.textContent = "✉️ See our letter";')
R('''($("#ca-nombre").value.trim() || "peque")''', '''($("#ca-nombre").value.trim() || "kid")''')
R('return `carta-a-los-reyes-${n}.${ext}`;', 'return `letter-to-santa-${n}.${ext}`;')
R('''$("#b-msg").textContent = `${carta.para === "tres" ? "Sus Majestades ya la tienen" : `El Rey ${carta.para} ya la tiene`}. ${nombre ? nombre + ", ahora" : "Ahora"}, a portarse bien hasta el 6 de enero.`;''',
  '''$("#b-msg").textContent = `Santa has it now. ${nombre ? nombre + ", time" : "Time"} to be extra good until Christmas Eve!`;''')

# Vuelta del pago
R('''const msg = `✅ <b>¡Pago recibido, gracias!</b> ${s && !s.sinControl ? `Tienes ${s.fotos} foto${s.fotos === 1 ? "" : "s"} y ${s.videos} vídeo${s.videos === 1 ? "" : "s"}.` : ""} ${d?.extra ? "Ya puedes darle a <b>Darle movimiento</b>." : "Ya puedes darle a crear."}`;''',
  '''const msg = `✅ <b>Payment received, thank you!</b> ${s && !s.sinControl ? `You have ${s.fotos} photo${s.fotos === 1 ? "" : "s"} and ${s.videos} video${s.videos === 1 ? "" : "s"}.` : ""} ${d?.extra ? "You can now tap <b>Bring it to life</b>." : "You can start creating now."}`;''')
R('aviso("Has cancelado el pago. No se te ha cobrado nada y tus fotos siguen aquí.", "ok");',
  'aviso("You canceled the payment. You haven\'t been charged and your photos are still here.", "ok");')

out = RAIZ / "en" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(h, encoding="utf-8")
print("OK ->", out)
