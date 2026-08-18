# 🃏 Calculador de Probabilidades de Mus (8 Reyes y 8 Ases - 2v2)

Un potente analizador y simulador en Python para calcular las probabilidades de victoria en el **Mus español** por parejas (2 vs 2), adaptado a la variante de **8 Reyes y 8 Ases**, con **orden de juego tradicional** y **cálculo estricto del impacto de la posición en la mesa** (Mano, P2, P3 y Postre).

---

## 📌 Características Principales

1. **Variante 8 Reyes y 8 Ases (40 cartas)**:
   - **Reyes (8)**: 4 Reyes (12) + 4 Treses (3) $\rightarrow$ Jerarquía 8, Valor 10.
   - **Caballos (4)**: 4 Caballos (11) $\rightarrow$ Jerarquía 7, Valor 10.
   - **Sotas (4)**: 4 Sotas (10) $\rightarrow$ Jerarquía 6, Valor 10.
   - **Sietes (4)**: 4 Sietes $\rightarrow$ Jerarquía 5, Valor 7.
   - **Seises (4)**: 4 Seises $\rightarrow$ Jerarquía 4, Valor 6.
   - **Cincos (4)**: 4 Cincos $\rightarrow$ Jerarquía 3, Valor 5.
   - **Cuatros (4)**: 4 Cuatros $\rightarrow$ Jerarquía 2, Valor 4.
   - **Ases (8)**: 4 Ases (1) + 4 Doses (2) $\rightarrow$ Jerarquía 1, Valor 1.

2. **Orden de Juego Tradicional (Sin la Real)**:
   - **Juego** ($\ge 31$): `31 > 32 > 40 > 37 > 36 > 35 > 34 > 33`.
   - **Punto** ($\le 30$): `30 > 29 > 28 > ... > 4`.

3. **Tabla Precalculada Instantánea (0.001 ms)**:
   - Contiene la matriz exacta de las **330 manos posibles** del Mus en las 4 posiciones.
   - Respuesta inmediata en el móvil sin retrasos ni consumo de batería.

4. **Asistente Estratégico de Mus & Descartes (Post-Mus)**:
   - **Semáforo de Mus**: Recomienda con justificación táctica si debes **🛑 Cortar Mus** o **🟢 Pedir Mus** según la fuerza de tu mano y tu posición.
   - **Descarte Óptimo**: Analiza matemáticamente los 16 descartes posibles y te indica qué cartas conservar y de cuáles desprenderte.
   - **Expectativa Post-Mus**: Calcula la probabilidad exacta de ligar **31 al Juego, Dúplex, Medias y Juego** al robar de las cartas restantes.

5. **Desempate por Posición en Mesa**:
   - Resuelve empates otorgando la victoria al jugador más cercano a la **Mano** en sentido horario.
   - Comparativa de sensibilidad de posición (Mano vs Postre) para cualquier mano.

6. **Entrada Flexible de Cartas**:
   - Admite letras: `R R C A`, `r, r, c, a`
   - Admite números de baraja: `12 3 11 1` o `R 3 C 2`
   - Admite nombres: `rey rey caballo as`

---

## 📱 App Móvil PWA (Progressive Web App)

La aplicación incluye una versión **Mobile-First PWA** con diseño táctil prémium (tapete verde oscuro, acentos dorados y efectos de cristal) para usar en tu smartphone (iPhone o Android).

### 🚀 Cómo abrirla en tu móvil:
1. Ejecuta en tu ordenador:
   ```bash
   python serve_pwa.py
   ```
2. La terminal te mostrará tu dirección IP local (ejemplo: `http://192.168.1.50:8000`).
3. Abre esa dirección en el navegador de tu móvil (**Safari** en iPhone o **Chrome** en Android) conectado a la misma red WiFi.
4. **Instálala como App:**
   - **En iPhone (Safari):** Toca el botón *Compartir* (cuadrado con flecha hacia arriba) y selecciona **"Añadir a pantalla de inicio"**.
   - **En Android (Chrome):** Toca el menú de 3 puntos y pulsa **"Instalar aplicación"** o **"Añadir a pantalla de inicio"**.

¡Listo! Tendrás un icono en tu móvil que se abre a pantalla completa y funciona **100% offline**.

---

## 💻 CLI Interactivo en Terminal (Python)

Si prefieres usar la versión por consola en tu ordenador:

```bash
python mus_cli.py
```


### Ejecución de Pruebas Unitarias
```bash
python -m unittest discover tests
```

---

## 📖 Menú del Programa

```
MENÚ PRINCIPAL:
  1. Analizar una mano específica (2 vs 2 por parejas)
  2. Comparar impacto de la posición (Mano vs Postre)
  3. Repartir mano aleatoria
  4. Ver estadísticas globales de la baraja (91.390 manos)
  5. Salir
```

---

## 💡 Ejemplo de Salida

### Resumen de Mano y Probabilidades 2v2:
```
=================================================================
  RESUMEN DE TU MANO  [ MANO ]
=================================================================
 +------+ +------+ +------+ +------+
 |R     | |R     | |C     | |A     |
 | 10pts| | 10pts| | 10pts| |  1pts|
 +------+ +------+ +------+ +------+

Cartas:   R (Rey) - R (Rey) - C (Caballo) - A (As)
Posición: Mano (P1) (Tu compañero es Compañero (P3))
Pares:    Pares de Reyes
Juego:    Juego de 31 (Suma total: 31 pts)
-----------------------------------------------------------------

  PROBABILIDADES DE VICTORIA (MESA 2 vs 2 - 50,000 simulaciones)
=================================================================

1. GRANDE:
   Victoria Pareja:   94.83%  [#######################-]

2. CHICA:
   Victoria Pareja:   36.60%  [#########---------------]

3. PARES: (Pares de Reyes)
   Victoria Pareja:   86.37%  [#####################---]  (sobre el 100% de manos)
   ↳ Si se juegan pares en mesa: 86.37% de ganar
   ↳ Nadie lleva pares en la mesa:  0.00% de las veces

4. JUEGO / PUNTO: (Juego de 31)
   Victoria Total:   100.00%  [########################]
   ↳ Victoria si hay Juego: 100.00%  (En el 100.0% de las manos se juega al Juego)

=================================================================

  COMPARATIVA DE POSICIÓN EN LA MESA (IMPACTO DE LA MANO / DESEMPATES)
========================================================================
Lance            | Mano (P1)    | Pos 2 (P2)   | Pos 3 (P3)   | Postre (P4) 
------------------------------------------------------------------------
Grande           |  94.75%     |  94.09%     |  94.06%     |  93.76%
Chica            |  35.80%     |  36.29%     |  36.68%     |  36.03%
Pares            |  86.20%     |  78.28%     |  78.89%     |  71.08%
Juego / Punto    | 100.00%     |  92.45%     |  92.72%     |  85.77%
========================================================================
💡 Nota: Ser Mano aporta un +0.99% en Grande y +14.23% en Juego respecto a ser Postre.
========================================================================
```
