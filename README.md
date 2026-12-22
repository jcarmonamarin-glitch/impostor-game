# El juego del impostor

Juego de fiesta para 3 a 20 personas con un solo móvil. Todo está en `index.html`: no necesita servidor, base de datos ni conexión.

## Publicarlo con GitHub Pages

En el repositorio: Settings > Pages > Deploy from a branch > `main` y `/ (root)` > Save.

## Cambiar las palabras

En `index.html`, busca `id="words"`. Es un JSON con este formato:

```json
{ "Comida": [["Paella", "Domingo"], ["Sushi", "Precisión"]] }
```

El primer texto es la palabra secreta y el segundo, la pista que ve el impostor. También se pueden añadir palabras desde el propio juego, en los ajustes de la partida.

Tipografías: Dela Gothic One y Figtree (SIL Open Font License).

`src/` contiene las piezas por separado. Tras cambiar `src/src.html` o `src/words.json`, ejecuta `python3 src/build.py` para regenerar `index.html`.
