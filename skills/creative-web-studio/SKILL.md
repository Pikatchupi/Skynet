---
name: creative-web-studio
description: "Use when asked for a creative page: design through publish."
---

# SKYNET Creative Web Studio (WEB01)

> Copia de referencia en el repositorio. La versión activa es la skill Hermes
> `creative-web-studio` del perfil (gestión con skill_manage; cambios aquí deben
> replicarse allí y viceversa).

Servicio de páginas web estáticas creativas. El usuario aporta una fotografía
y una instrucción en lenguaje natural; el resultado se diseña, construye,
valida visualmente y se publica en `https://web.pika.com.es/<slug>/`.

## Mapa del servicio

- Servidor: CT278 `skynet-web` (192.168.0.167), Debian 13, nginx, raíz `/srv/www`.
- Galería: `https://web.pika.com.es/` (HTML/CSS/JS + catálogo `sites.json`, sin backend).
- Páginas: `https://web.pika.com.es/<slug>/` — un directorio por página, mismo contenedor.
- NPM: proxy host id=19 `web.pika.com.es` → 192.168.0.167:80, certificado wildcard `*.pika.com.es`.
- Publicación: alias SSH `skynet-web` (usuario henry, host key fijada) y script
  `~/skynet-repo/clean-install/containers/web/publish-page.sh` ejecutado desde CT274.
  No requiere sudo en el servidor.
- Catálogo: `/srv/www/sites.json` — `{version, updated, sites:[{slug,name,description,url,created,updated,capture}]}`.
- Capturas: `/srv/www/captures/<slug>.png`.
- Verificación interna: `curl --resolve web.pika.com.es:443:192.168.0.198 https://web.pika.com.es/<ruta>`.
- Render visual en CT274: chromium headless CLI sobre copia local (loopback) o la IP
  interna. `browser_exec` y `donsetch_screenshot` bloquean direcciones privadas por
  diseño; no los uses para este fin ni intentes saltarte el bloqueo.

## Dirección creativa (antiplantilla)

- Cada página lleva una identidad visual propia derivada de la foto, el producto,
  el personaje y la petición: paleta, tipografías, composición y animación.
- Inventa cuando aporte: identidad comercial, nombre, eslogan, catálogo ficticio
  (variedades, precios, descripciones), textos comerciales originales con humor
  cuando proceda.
- Nunca partas del layout de la página anterior. Varía hero (asimétrico,
  editorial, diagonal, full-bleed, partido...), parejas tipográficas, temperatura
  de color y estilo de movimiento (CSS puro, respeta `prefers-reduced-motion`).
- Evita: patrones genéricos tipo Bootstrap, gradientes de stock, emoji como
  diseño, lorem ipsum.
- Si la marca es ficticia o de broma, que se lea así (nota en el pie o tono);
  no suplantes marcas reales.

## Fotografía aportada e imágenes de catálogo (obligatorio)

- Si el usuario adjunta una fotografía, usa **ese archivo real** como imagen protagonista de la página, visible en el hero o sección principal. Localiza el adjunto desde la sesión actual, verifica que se puede abrir y copia una versión optimizada a `assets/`. No la sustituyas por una persona parecida, una ilustración, una descripción de visión, una imagen generada ni una foto de otra sesión. No alteres identidad ni rasgos; recorte, encuadre y compresión son suficientes. Si el adjunto no es accesible, informa y solicita que lo reenvíe; no publiques una sustitución silenciosa.
- Para los productos ficticios, **busca fotografías reales complementarias en Internet** con las herramientas de búsqueda de imágenes disponibles. Prioriza bancos con licencia reutilizable (p. ej. Wikimedia Commons, Pexels o Unsplash), verifica condiciones de uso y conserva las atribuciones necesarias. Selecciona una foto pertinente y distinta por producto, coherente con la estética. No uses la foto del protagonista como sustituto de fotos de catálogo ni inventes URLs.
- Descarga las imágenes seleccionadas a `assets/` y verifica que se abren y corresponden al producto; no hagas hotlink ni uses URLs aleatorias, placeholders o iconos como sustituto. Optimiza a WebP/JPEG, conserva proporción y usa rutas relativas. No subas la foto del usuario a buscadores ni bancos de imágenes. Si no encuentras imágenes reutilizables tras una búsqueda razonable, comunica qué falta y pide permiso antes de publicar una alternativa.
- Agrupa las búsquedas y descargas; evita repetir análisis de visión sobre la misma foto. En el render final verifica que se ve la fotografía adjunta correcta y que cada producto muestra su imagen real. Comprueba también de forma determinista los archivos y rutas; no publiques con imágenes rotas o ausentes. Publica únicamente los medios necesarios, sin metadatos personales innecesarios.

## Flujo de trabajo

1. **Entrada**: petición + fotografía adjunta real (si existe). Aplicar el bloque obligatorio de imágenes; sin adjunto, pedir una o continuar con composición ilustrativa, declarando el supuesto.
2. **Concepto**: nombre, eslogan, 3–6 artículos de catálogo, paleta (3–5 colores),
   2 tipografías (stack de sistema o embebidas), estructura (hero, catálogo,
   historia, CTA, pie) y animación firma.
3. **Construcción**: descargar y verificar primero las fotos de catálogo y preparar la foto original. Directorio con `index.html` + `assets/`. Imágenes locales
   (webp/jpeg, ≤300 KB cada una), rutas relativas (la página vive en `/<slug>/`),
   sin dependencias externas en tiempo de ejecución. Responsive mobile-first,
   HTML semántico, contraste accesible.
4. **Validación visual obligatoria**: render local con chromium headless
   (escritorio 1440x900 y móvil 390x844) → `vision_analyze` → corregir defectos
   (solapes, texto cortado, imágenes rotas, contraste ilegible) antes de publicar.
   Repetir hasta que esté limpio.
5. **Captura**: render final de la página → `captures/<slug>.png` (1280x800).
6. **Publicación**:
   ```
   ~/skynet-repo/clean-install/containers/web/publish-page.sh publish <slug> <dir> \
     --name "..." --description "..." --capture <png>
   ```
   Slug `[a-z0-9-]` único; el script rechaza sobrescribir. Hace rsync, corrige
   ownership, fusiona el catálogo (valida JSON) y verifica HTTP 200 vía NPM.
7. **Comprobación en galería**: `ssh skynet-web cat /srv/www/sites.json` → la
   entrada existe; render de la galería → tarjeta con nombre, descripción,
   captura y fecha visible.
8. **Entrega**: reporta `https://web.pika.com.es/<slug>/`, nombre, descripción,
   ruta de captura y fecha de catálogo. La resolución pública depende del DNS
   público (lo gestiona el usuario); la verificación interna es válida en todo caso.

## Mantenimiento

- **Modificar**: reconstruir en local. El script rechaza el slug existente: pide
  autorización explícita, respalda moviendo el directorio actual a
  `~/.web01-trash` en el servidor y vuelve a publicar el mismo slug (el catálogo
  se actualiza por slug).
- **Retirar**: `publish-page.sh remove <slug>` — mueve a `~/.web01-trash`
  (recuperable) y actualiza el catálogo.
- No edites `/srv/www` a mano fuera del script; si hay emergencia, documentalo.

## Reversión ante fallo

Si la publicación falla a mitad: inspecciona el estado remoto
(`ssh skynet-web ls /srv/www/<slug>`), retira el directorio incompleto con
`remove`, corrige y reintenta. Nunca dejes el catálogo apuntando a una página
en 404: si la verificación falla, retira la entrada y reporta.

## Límites

- Solo estático: sin backend, BBDD, CMS ni formularios con servidor; enlaces
  `mailto:` o servicios de formulario externos solo si el usuario lo pide y
  aporta el endpoint.
- CT278 tiene 4 GB de disco: comprime medios; avisa si una página supera ~50 MB.
- Un único contenedor, Proxy Host y registro DNS: nunca crees infraestructura
  adicional por página.