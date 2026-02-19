import pygame, random, sys

# --------------------------- Configuración ---------------------------
ANCHO, ALTO, FPS = 900, 540, 60
COLOR_FONDO=(22,24,28); COLOR_TEXTO=(235,235,235); COLOR_TEXTO_SUAVE=(170,170,170)
DURACION_PARTIDA_SEG=45
TAM_JUGADOR=54; TAM_OBJETIVO=44; TAM_ENEMIGO=40

# --------------------------- Dificultad ---------------------------
OBJETIVOS_INICIALES=3; ENEMIGOS_INICIALES=1
MAX_OBJETIVOS=6; MAX_ENEMIGOS=3
CADA_N_PUNTOS_NUEVO_OBJETIVO=8; CADA_N_PUNTOS_NUEVO_ENEMIGO=12

# --------------------------- Rutas ---------------------------
RUTA_FONDO="imagenes/fondo.png"
RUTA_JUGADOR="imagenes/jugador.png"
RUTA_OBJETIVO="imagenes/objetivo.png"
RUTA_ENEMIGO="imagenes/enemigo.png"

# --------------------------- Utilidades ---------------------------
def dibujar_texto(p, f, t, x, y, color=COLOR_TEXTO, centrado=False):
    img=f.render(t, True, color); r=img.get_rect()
    (setattr(r, "center", (x,y)) if centrado else setattr(r, "topleft", (x,y)))
    p.blit(img, r)


def limitar_a_pantalla(r):
    r.left=max(0, r.left); r.top=max(0, r.top); r.right=min(ANCHO, r.right); r.bottom=min(ALTO, r.bottom)

def cargar_imagen(ruta, tam, alpha=True, color_fallback=(255,0,255), etiqueta=""):
    try:
        img=(pygame.image.load(ruta).convert_alpha() if alpha else pygame.image.load(ruta).convert())
        return pygame.transform.smoothscale(img, tam)
    except Exception as e:
        print(f"[Aviso] No se pudo cargar {etiqueta} -> '{ruta}'. Placeholder activado. Detalle: {e}")
        ph=pygame.Surface(tam, pygame.SRCALPHA); ph.fill(color_fallback); return ph

# --------------------------- Entidades ---------------------------
def crear_jugador(): return pygame.Rect(ANCHO//2-TAM_JUGADOR//2, ALTO//2-TAM_JUGADOR//2, TAM_JUGADOR, TAM_JUGADOR)

def _crear_movil(tam, vmin, vmax):
    r=pygame.Rect(random.randint(0, ANCHO-tam), random.randint(0, ALTO-tam), tam, tam)
    return {"rect": r, "vx": random.choice([-1,1])*random.uniform(vmin, vmax), "vy": random.choice([-1,1])*random.uniform(vmin, vmax)}

def crear_objetivo(): return _crear_movil(TAM_OBJETIVO, 2.0, 2.8)
def crear_enemigo():  return _crear_movil(TAM_ENEMIGO, 1.6, 2.4)

def recolocar(e):
    r=e["rect"]; r.x=random.randint(0, ANCHO-r.width); r.y=random.randint(0, ALTO-r.height)
    if "_px" in e: e["_px"]=float(r.x)
    if "_py" in e: e["_py"]=float(r.y)

# --------------------------- Movimiento/colisiones ---------------------------
def mover_jugador(j, k, v):
    j.x += (k[pygame.K_RIGHT] or k[pygame.K_d])*v - (k[pygame.K_LEFT] or k[pygame.K_a])*v
    j.y += (k[pygame.K_DOWN]  or k[pygame.K_s])*v - (k[pygame.K_UP]   or k[pygame.K_w])*v
    limitar_a_pantalla(j)

def mover_entidades(lst):
    for e in lst:
        e.setdefault("_px", float(e["rect"].x)); e.setdefault("_py", float(e["rect"].y))
        e["_px"]+=e["vx"]; e["_py"]+=e["vy"]
        r=e["rect"]; r.x=int(e["_px"]); r.y=int(e["_py"])
        if r.left<=0 or r.right>=ANCHO: e["vx"]*=-1
        if r.top<=0  or r.bottom>=ALTO: e["vy"]*=-1
        limitar_a_pantalla(r); e["_px"]=float(r.x); e["_py"]=float(r.y)

def colisiona_con_alguno(j, lst):
    for e in lst:
        if j.colliderect(e["rect"]): return e
    return None

def acercar(a, b, paso): return min(a+paso, b) if a<b else max(a-paso, b)

def ajustar_dificultad(obj, ene, pts):
    vo=min(2.6+pts*0.05, 4.2); ve=min(2.1+pts*0.03, 3.4)
    for o in obj:
        sx=1 if o["vx"]>=0 else -1; sy=1 if o["vy"]>=0 else -1
        o["vx"]=sx*acercar(abs(o["vx"]), vo, 0.08); o["vy"]=sy*acercar(abs(o["vy"]), vo, 0.08)
    for en in ene:
        sx=1 if en["vx"]>=0 else -1; sy=1 if en["vy"]>=0 else -1
        en["vx"]=sx*acercar(abs(en["vx"]), ve, 0.06); en["vy"]=sy*acercar(abs(en["vy"]), ve, 0.06)

def reiniciar_partida():
    return (crear_jugador(),
            [crear_objetivo() for _ in range(OBJETIVOS_INICIALES)],
            [crear_enemigo()  for _ in range(ENEMIGOS_INICIALES)],
            0, DURACION_PARTIDA_SEG)

# --------------------------- Estados ---------------------------
ESTADO_MENU="menu"; ESTADO_JUEGO="juego"; ESTADO_PAUSA="pausa"; ESTADO_AYUDA="ayuda"; ESTADO_GAME_OVER="game_over"

# --------------------------- Dibujo pantallas ---------------------------
def _overlay(p, a): o=pygame.Surface((ANCHO,ALTO), pygame.SRCALPHA); o.fill((0,0,0,a)); p.blit(o,(0,0))

def dibujar_menu(p, fondo, ft, fn, fp):
    p.blit(fondo,(0,0)); _overlay(p,160)
    dibujar_texto(p, ft, "ATRAPA LOS OBJETIVOS", ANCHO//2, 120, centrado=True)
    for t,y in [("Enter  -  Jugar",250),("H      -  Cómo jugar",290),("Esc    -  Salir",330)]:
        dibujar_texto(p, fn, t, ANCHO//2, y, centrado=True)
    dibujar_texto(p, fp, "Atrapa objetivos y evita enemigos. P para pausar.", ANCHO//2, 470, COLOR_TEXTO_SUAVE, True)

def dibujar_ayuda(p, fondo, ft, fn, fp):
    p.blit(fondo,(0,0)); _overlay(p,170)
    dibujar_texto(p, ft, "CÓMO JUGAR", ANCHO//2, 110, centrado=True)
    lineas=[
        "• Muévete con Flechas o WASD.","• Atrapa los OBJETIVOS para sumar puntos.",
        "• Evita los ENEMIGOS (si chocas pierdes puntos).","• La dificultad sube poco a poco (no debería volverse caótica).",
        "","Controles:","  P   -  Pausa durante la partida","  Esc -  Volver al menú / salir",
    ]
    y=200
    for li in lineas: dibujar_texto(p, fn, li, 110, y); y+=34
    dibujar_texto(p, fp, "Pulsa Esc para volver.", ANCHO//2, 500, COLOR_TEXTO_SUAVE, True)

def dibujar_juego(p, fondo, ij, io, ie, fn, fp, j, obj, ene, pts, tr):
    p.blit(fondo,(0,0))
    dibujar_texto(p, fn, f"Puntos: {pts}", 16, 14)
    dibujar_texto(p, fn, f"Tiempo: {max(0,int(tr))}s", 16, 48)
    hud=fp.render("P: Pausa  |  Esc: Menú", True, COLOR_TEXTO_SUAVE); p.blit(hud, (ANCHO-hud.get_width()-16, 20))
    p.blit(ij, j)
    for o in obj: p.blit(io, o["rect"])
    for e in ene: p.blit(ie, e["rect"])

def dibujar_pausa(p, ft, fn):
    _overlay(p,170)
    dibujar_texto(p, ft, "PAUSA", ANCHO//2, ALTO//2-60, centrado=True)
    dibujar_texto(p, fn, "Pulsa P para continuar", ANCHO//2, ALTO//2+10, centrado=True)
    dibujar_texto(p, fn, "Esc para volver al menú", ANCHO//2, ALTO//2+50, centrado=True)

def dibujar_game_over(p, fondo, ft, fn, fp, pts):
    p.blit(fondo,(0,0)); _overlay(p,170)
    dibujar_texto(p, ft, "FIN DE LA PARTIDA", ANCHO//2, 140, centrado=True)
    dibujar_texto(p, fn, f"Tu puntuación: {pts}", ANCHO//2, 250, centrado=True)
    for t,y in [("Enter  -  Jugar otra vez",330),("Esc    -  Volver al menú",370)]:
        dibujar_texto(p, fn, t, ANCHO//2, y, centrado=True)
    dibujar_texto(p, fp, "Consejo: ve a por los objetivos que rebotan hacia ti.", ANCHO//2, 480, COLOR_TEXTO_SUAVE, True)

# --------------------------- Main ---------------------------
def main():
    pygame.init(); pygame.display.set_caption("Atrapa Objetivos (PyGame)")
    pantalla=pygame.display.set_mode((ANCHO,ALTO)); reloj=pygame.time.Clock()
    f_titulo=pygame.font.SysFont("arial",54,bold=True); f_normal=pygame.font.SysFont("arial",28); f_peq=pygame.font.SysFont("arial",18)

    fondo=cargar_imagen(RUTA_FONDO,(ANCHO,ALTO),alpha=False,color_fallback=COLOR_FONDO,etiqueta="FONDO")
    img_jugador=cargar_imagen(RUTA_JUGADOR,(TAM_JUGADOR,TAM_JUGADOR),True,(80,200,120),"JUGADOR")
    img_objetivo=cargar_imagen(RUTA_OBJETIVO,(TAM_OBJETIVO,TAM_OBJETIVO),True,(0,220,0),"OBJETIVO")
    img_enemigo=cargar_imagen(RUTA_ENEMIGO,(TAM_ENEMIGO,TAM_ENEMIGO),True,(220,0,0),"ENEMIGO")

    estado=ESTADO_MENU
    jugador, objetivos, enemigos, puntos, tiempo_restante = reiniciar_partida()
    reloj_partida=0.0; cooldown_golpe=0.0

    while True:
        dt=reloj.tick(FPS)/1000.0; cooldown_golpe=max(0.0, cooldown_golpe-dt)
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN:
                k=ev.key
                if estado==ESTADO_MENU:
                    if k==pygame.K_RETURN: jugador,objetivos,enemigos,puntos,tiempo_restante=reiniciar_partida(); reloj_partida=0.0; cooldown_golpe=0.0; estado=ESTADO_JUEGO
                    elif k==pygame.K_h: estado=ESTADO_AYUDA
                    elif k==pygame.K_ESCAPE: pygame.quit(); sys.exit()
                elif estado==ESTADO_AYUDA and k==pygame.K_ESCAPE: estado=ESTADO_MENU
                elif estado==ESTADO_JUEGO:
                    if k==pygame.K_ESCAPE: estado=ESTADO_MENU
                    elif k==pygame.K_p: estado=ESTADO_PAUSA
                elif estado==ESTADO_PAUSA:
                    if k==pygame.K_p: estado=ESTADO_JUEGO
                    elif k==pygame.K_ESCAPE: estado=ESTADO_MENU
                elif estado==ESTADO_GAME_OVER:
                    if k==pygame.K_RETURN: jugador,objetivos,enemigos,puntos,tiempo_restante=reiniciar_partida(); reloj_partida=0.0; cooldown_golpe=0.0; estado=ESTADO_JUEGO
                    elif k==pygame.K_ESCAPE: estado=ESTADO_MENU

        if estado==ESTADO_JUEGO:
            teclas=pygame.key.get_pressed()
            mover_jugador(jugador, teclas, 6)
            mover_entidades(objetivos); mover_entidades(enemigos)

            o=colisiona_con_alguno(jugador, objetivos)
            if o:
                puntos+=1; recolocar(o)
                if puntos%CADA_N_PUNTOS_NUEVO_OBJETIVO==0 and len(objetivos)<MAX_OBJETIVOS: objetivos.append(crear_objetivo())
                if puntos%CADA_N_PUNTOS_NUEVO_ENEMIGO==0 and len(enemigos)<MAX_ENEMIGOS: enemigos.append(crear_enemigo())
                ajustar_dificultad(objetivos, enemigos, puntos)

            e=colisiona_con_alguno(jugador, enemigos)
            if e and cooldown_golpe<=0.0:
                puntos=max(0, puntos-2); recolocar(e); cooldown_golpe=0.7; ajustar_dificultad(objetivos, enemigos, puntos)

            reloj_partida+=dt; tiempo_restante=DURACION_PARTIDA_SEG-reloj_partida
            if tiempo_restante<=0: estado=ESTADO_GAME_OVER

        if estado==ESTADO_MENU: dibujar_menu(pantalla, fondo, f_titulo, f_normal, f_peq)
        elif estado==ESTADO_AYUDA: dibujar_ayuda(pantalla, fondo, f_titulo, f_normal, f_peq)
        elif estado==ESTADO_JUEGO: dibujar_juego(pantalla, fondo, img_jugador, img_objetivo, img_enemigo, f_normal, f_peq, jugador, objetivos, enemigos, puntos, tiempo_restante)
        elif estado==ESTADO_PAUSA:
            dibujar_juego(pantalla, fondo, img_jugador, img_objetivo, img_enemigo, f_normal, f_peq, jugador, objetivos, enemigos, puntos, tiempo_restante)
            dibujar_pausa(pantalla, f_titulo, f_normal)
        elif estado==ESTADO_GAME_OVER: dibujar_game_over(pantalla, fondo, f_titulo, f_normal, f_peq, puntos)

        pygame.display.flip()

if __name__=="__main__": main()
