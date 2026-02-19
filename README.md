# Atrapa los Objetivos (PyGame)

Juego arcade 2D hecho con Python + Pygame donde controlas a un personaje y debes atrapar objetivos en movimiento para sumar puntos mientras evitas enemigos que te penalizan. La partida dura un tiempo limitado y la dificultad se ajusta de forma progresiva.

---

# Descripción del juego

- Controlas un jugador en una ventana.
- En pantalla aparecen:
  - Objetivos (balones): al tocarlos sumas +1 punto y el objetivo se recoloca.
  - Enemigos (fantasmas): si chocas con uno pierdes -2 puntos (sin bajar de 0) y el enemigo se recoloca.
- La partida dura 45 segundos. Al terminar, se muestra la pantalla de Game Over con la puntuación final.

---

#  Mecánicas y dificultad

El juego incrementa la dificultad gradualmente:

- Inicia con:
  - **3 objetivos**
  - **1 enemigo**
- Máximos:
  - **6 objetivos**
  - **3 enemigos**
- Se agregan entidades según tu puntuación:
  - Cada **8 puntos** se agrega **1 objetivo** (si no se alcanzó el máximo).
  - Cada **12 puntos** se agrega **1 enemigo** (si no se alcanzó el máximo).
- Además, la **velocidad de objetivos y enemigos aumenta suavemente** conforme suben los puntos (con límites para evitar que sea caótico).

---

# Controles

- Movimiento: **Flechas** o **WASD**
- **Enter**: iniciar partida / jugar otra vez
- **H**: ver ayuda (“Cómo jugar”)
- **P**: pausar / continuar (durante la partida)
- **Esc**:
  - En juego: volver al menú
  - En menú: salir
  - En ayuda/pausa: regresar (menú o juego según pantalla)

---

# Recursos (imágenes)

El juego intenta cargar imágenes desde la carpeta `imagenes/`:

- `imagenes/fondo.png`
- `imagenes/jugador.png`
- `imagenes/objetivo.png`
- `imagenes/enemigo.png`

**Si algún archivo no existe o falla**, el juego **no se cae**: usa un **placeholder** (un rectángulo de color) y muestra un aviso en consola.

---

# Estructura del código (resumen)

- **Configuración general**: tamaño de pantalla, FPS, colores, duración, tamaños.
- **Utilidades**:
  - `dibujar_texto()` para mostrar textos en pantalla.
  - `limitar_a_pantalla()` para mantener entidades dentro del área visible.
  - `cargar_imagen()` con fallback a placeholder.
- **Entidades**:
  - Jugador: `pygame.Rect` centrado.
  - Objetivos/Enemigos: diccionarios con `rect`, `vx`, `vy` (movimiento con rebote).
- **Movimiento y colisiones**:
  - Rebote contra bordes.
  - Colisión jugador-objetivo: suma puntos, recoloca y ajusta dificultad.
  - Colisión jugador-enemigo: penaliza con cooldown para evitar “multi-golpes” instantáneos.
- **Estados del juego**:
  - `menu`, `juego`, `pausa`, `ayuda`, `game_over`
- **Loop principal**:
  - Manejo de eventos de teclado
  - Actualización por delta time (dt)
  - Dibujado según estado

---

# Requisitos

- Python 3.9+ (recomendado)
- Pygame

Instalación de Pygame:

```bash
pip install pygame
