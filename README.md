# Fogata en foso · visor V1 y V2

El visor (`index.html`) tiene pestañas arriba para cambiar de versión. Abre en la V2; `?v=v1` abre la V1.

- **V2 · 12-dic-2026** (vigente): la fogata de la V1 igual (foso, terreno, relleno, banca, espaldar, escalera, ducto enterrado) con el fogón nuevo: doble lámina (inox 3 mm Ø585, HR 2 mm Ø635, borde +35, boca Ø54), remate de 1/4", parrilla en varilla 3/4", malla, tramo vertical del tubo de aire en el centro, estructura de la mesa en tubo 1" (anillos Ø77 y Ø102 ext del rolador) y mesa aprobada el 12/12 (plano Suesca fogata mesa V2): 36 listones de teca a cada 10°, cuña de 5° por lado en la punta interior, R35–R55, a +55,9. Malla en rojo. Piezas nuevas generadas con `v2/gen_v2.py` y unidas a la V1 con `v2/build.py`. Sin IFC todavía.
- **V1 · 25-oct-2026** (superada): lo que sigue abajo.

## V1 · Fogata en foso

Modelo 3D de la fogata en foso: banca perimetral en listones de teca sobre marcos de tubo cuadrado de 4 cm, espaldar inclinado 15° en la mitad alta, fogón de ladrillo refractario y tolete con aire primario desde la parte baja del terreno, cámara de doble combustión, intercambiador para las piernas y mesa tipo barra circular en listones de teca en cuña, apoyada sobre la corona del fogón.

- `index.html`: visor 3D. Funciona solo, sin servidor ni librerías externas.
- `fogata_foso.ifc`: modelo IFC4 con 313 piezas, materiales y propiedades (medida de corte y notas en `Pset_PiezaFogata`). Se abre en Revit (Insertar › Vincular IFC) o en cualquier visor IFC.

Visor publicado: https://handeress.github.io/Fogata/ (Settings › Pages › rama `main`, carpeta `/ (root)`).

## Datos de obra

- Foso Ø 3,15 m. Profundidad de la excavación: 95 cm en el punto alto (azul) y 40 cm en el bajo (rojo), con terreno en pendiente constante.
- Fondo apisonado + 5 cm de grava suelta (piso terminado = nivel 0).
- Muro en tolete en soga, inclinado 15° (igual al espaldar), desde la viga hasta el terreno, con hueco de 1,00 m libre para la escalera.
- Viga en concreto ciclópeo 25 × 35 cm bajo el muro, con pase para el ducto de aire.
- Relleno perimetral (berma) contra el viento, en todo el contorno menos la entrada: pie interior a 40 cm del borde del foso, cresta 40 cm sobre el terreno y 40 de ancho, taludes 1:2. ≈ 8,9 m³ compactado.
- Ducto de aire primario 10 cm bajo la grava; sale de la viga y baja al 6 % por debajo del relleno hasta la toma, 25 cm por fuera del pie del relleno en el lado bajo (boca a −15 cm, 26 cm por debajo de la parrilla).

## Supuestos del modelo

- Ejes: origen en el centro del foso a nivel de piso terminado; la entrada queda hacia −Y.
- Mesa circular Ø 102 (R31–R51), 36 listones en cuña de 10° con 1 cm de luz; travesaños apoyados sobre la corona, cubierta a +47.
- El riel superior del espaldar vuela hasta 18 cm sobre el muro hacia el fondo (pendiente de definir el anclaje).
- Teca del borde interior de la mesa a 5 cm de la boca y 5 cm sobre la corona: se va a quemar.
- Terreno, viga, grava y escalera son referencia. Los extremos del relleno en la entrada rematan en talud 1:2 desde un corte radial (1,24 al pie interior).
