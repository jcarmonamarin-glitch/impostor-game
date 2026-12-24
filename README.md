# El juego del impostor

Juego de fiesta para 3 a 20 personas con un solo móvil. Todos conocen la palabra secreta menos los impostores: dad pistas por turnos, debatid, votad y descubridlos.

El juego principal está en `index.html` y no necesita servidor ni base de datos. Publicado con GitHub Pages también se puede instalar como PWA y seguir jugando sin conexión tras la primera visita.

## Publicarlo con GitHub Pages

En el repositorio: Settings > Pages > Deploy from a branch > `main` y `/ (root)` > Save.

Para que la instalación y el modo sin conexión funcionen, deben publicarse junto a `index.html`:

- `manifest.webmanifest`
- `sw.js`
- `icons/icon.svg`

El `index.html` suelto sigue funcionando sin esos archivos; simplemente no se registrará el service worker.

## Desarrollo

La fuente editable está en `src/`:

- `src/src.html`: interfaz, estilos y lógica del juego.
- `src/words.json`: categorías, palabras secretas y pistas.
- `src/fonts/`: tipografías Dela Gothic One y Figtree (SIL Open Font License), que se incrustan en el HTML final.

Tras cambiar `src/src.html` o `src/words.json`, regenera el archivo publicable:

```bash
python3 src/build.py
```

El build valida `words.json`: cada categoría debe tener parejas `[palabra, pista]` con textos no vacíos, la pista no puede ser igual que la palabra y una palabra no puede repetirse dentro de la misma categoría. Sí puede aparecer en categorías distintas, como «Tiburón» en Animales y en Cine y series.

## Pruebas

```bash
python3 -m unittest discover -s tests -v
```

Ejecuta estas pruebas antes de subir cambios. También conviene comprobar la sintaxis JavaScript y regenerar `index.html` para verificar que coincide con las fuentes.

## Cambiar las palabras

Edita `src/words.json` con este formato:

```json
{ "Comida": [["Paella", "Domingo"], ["Sushi", "Precisión"]] }
```

El primer texto es la palabra secreta y el segundo, la pista que ve el impostor. También se pueden añadir palabras desde el propio juego, en los ajustes de la partida; se guardan solo en ese móvil.

Al arrancar, el juego intenta descargar el `src/words.json` publicado en GitHub Pages y, si es válido, lo usa en lugar del banco embebido en `index.html`, guardando una copia en el móvil como caché. Sin conexión se juega con la última copia descargada o, si nunca se descargó ninguna, con las palabras embebidas. Así, actualizar las palabras en el repositorio llega también a la APK sin tener que reinstalarla; solo los cambios de código del juego exigen una APK nueva.

## Marcador

Los puntos se conservan entre rondas en el mismo móvil. Se pueden reiniciar desde la pantalla de resultado o desde la lista de jugadores, sin borrar nombres, personajes ni ajustes.
