# Navidad con los tuyos

Web con dos funciones de IA:

- **Anima una foto antigua**: restaura la foto (opcional, también puede colorearla) y le da 5 segundos de movimiento suave, sin voz.
- **Foto con tu mascota**: junta a la persona y a su mascota en una escena navideña y, si quieren, la anima.

## Archivos

| Archivo | Qué hace |
|---|---|
| `index.html` | Toda la web (diseño y lógica en un solo archivo) |
| `netlify/functions/crear.mjs` | Envía el trabajo a fal.ai y aplica el límite diario por persona |
| `netlify/functions/estado.mjs` | Consulta si el trabajo ha terminado y devuelve el resultado |
| `netlify.toml` / `package.json` | Configuración para Netlify |

## Cómo publicarla

**Importante:** esta web usa funciones de servidor, así que **no sirve arrastrarla a Netlify Drop**. Tiene que ir por GitHub (o con Netlify CLI).

1. Crea una cuenta en **fal.ai**, recarga saldo (es prepago, así que nunca gastarás más de lo que metas) y copia tu clave en *Dashboard → Keys*.
2. Sube esta carpeta a un repositorio nuevo de GitHub.
3. En Netlify: *Add new site → Import from Git* y elige el repositorio. No hace falta tocar nada de la compilación.
4. En *Site configuration → Environment variables* añade:
   - `FAL_KEY` = tu clave de fal.ai (obligatoria)
   - `LIMITE_FOTOS_DIA` = 5 (opcional, fotos por persona y día)
   - `LIMITE_VIDEOS_DIA` = 2 (opcional, vídeos por persona y día)
5. Vuelve a desplegar (*Deploys → Trigger deploy*) para que coja la clave.

## Costes aproximados (fal.ai, diciembre 2026)

- Foto con mascota o restauración (Nano Banana 2): unos **0,08 $** por imagen.
- Vídeo de 5 s sin sonido (Kling 2.6 Pro): unos **0,35 $** por vídeo.
- Una foto antigua restaurada y animada sale por unos **0,43 $**.

Los límites diarios se cuentan por IP con Netlify Blobs, que va incluido en Netlify sin configurar nada.

## Cambiar de modelo

Arriba del todo de `crear.mjs` están `MODELO_IMAGEN` y `MODELO_VIDEO`. Si cambias el de vídeo, revisa en la ficha del modelo en fal.ai cómo se llama el campo de la imagen (en Kling 2.6 es `start_image_url`).

## Próximos pasos previstos

Las opciones "Tú de joven" y "Con quien echas de menos" aparecen en el menú como *Próximamente*.

## Versión en inglés (EE. UU.) — `/en/`
- `en/index.html` se **genera** a partir de `index.html` con `python3 scripts/generar-en.py`.
  No lo edites a mano: cambia la versión española y vuelve a ejecutar el script.
- Incluye solo: foto con Santa (3 escenas), carta a Santa (gratis), foto con mascota y foto antigua animada.
- Precios en dólares ($1.99 / $2.99 / $6.99), definidos en `netlify/functions/pagar.mjs` (`PRODUCTOS_USD`).
  Usan los mismos créditos que la versión española.
