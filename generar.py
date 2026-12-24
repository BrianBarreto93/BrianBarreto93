"""Dibuja los SVG animados de la portada. Edita los textos aquí y ejecuta: python generar.py"""
import base64
import math
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NOCHE, PANEL, AZUL, CIAN, CLARO, AMBAR = "#00173F", "#0A2A66", "#4E7FD6", "#00E0F0", "#C9DCFF", "#FFB224"


def fuente(nombre):
    datos = base64.b64encode((RAIZ / "fuentes" / f"{nombre}.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:{nombre};src:url(data:font/woff2;base64,{datos}) format('woff2')}}"


FUENTES = fuente("titulo") + fuente("texto")


def guardar(archivo, ancho, alto, titulo, cuerpo, animacion, fondo=NOCHE, margen=0, tope=150_000):
    """El dibujo base es el estado final; `animacion` solo corre si el visitante acepta movimiento."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto + margen}" width="{ancho}" height="{alto + margen}" role="img">'
        f"<title>{escape(titulo)}</title><style>{FUENTES}"
        "text{font-family:texto,'Segoe UI',Arial,sans-serif;fill:#fff}"
        ".t{font-family:titulo,'Arial Black',Arial,sans-serif}"
        ".caja{transform-box:fill-box}"
        f"@media (prefers-reduced-motion:no-preference){{{animacion}}}</style>"
        f'<clipPath id="marco"><rect width="{ancho}" height="{alto}" rx="16"/></clipPath>'
        f'<g clip-path="url(#marco)"><rect width="{ancho}" height="{alto}" fill="{fondo}"/>{cuerpo}</g></svg>'
    )
    ET.fromstring(svg)
    assert "<script" not in svg and "href=\"http" not in svg and "url(http" not in svg, archivo
    assert len(svg.encode()) < tope, f"{archivo} pesa demasiado"
    (RAIZ / "assets" / archivo).write_text(svg, encoding="utf-8")
    print(f"{archivo}: {len(svg.encode()) // 1024} KB")


def texto(x, y, contenido, tam, color="#fff", clase="", ancla="start"):
    return f'<text x="{x}" y="{y}" font-size="{tam}" style="fill:{color}" class="{clase}" text-anchor="{ancla}">{escape(contenido)}</text>'


def camino(puntos):
    return "M" + "L".join(f"{x:.0f} {y:.1f}" for x, y in puntos)


# ---------------------------------------------------------------- portada
def portada():
    largo, periodo, seg = 960, 240, 3  # la onda avanza un periodo cada `seg` segundos
    eje, amplitud = 412, 46
    compuertas = [(230, "Extraer"), (470, "Limpiar"), (710, "Validar"), (940, "Visualizar")]
    # (armónico de `largo`, amplitud, fase): enteros para que la cinta se repita sin costura
    ruido = [(23, 17, .4), (37, 15, 2.1), (59, 14, 4.0), (83, 13, 1.2), (109, 11, 5.1)]

    def onda(x, cuantos, fuerza):
        limpia = amplitud * math.sin(2 * math.pi * x / periodo)
        return eje - limpia - fuerza * sum(
            a * math.sin(2 * math.pi * k * x / largo + f) for k, a, f in ruido[:cuantos])

    zonas = [(0, 230, 5, 1.25, AZUL, 2.5), (230, 470, 4, .75, "#4AA0E0", 3),
             (470, 710, 2, .45, "#2AC4EA", 3.5), (710, 940, 0, 0, CIAN, 5)]
    senal = ""
    for i, (a, b, n, fuerza, color, grosor) in enumerate(zonas):
        d = camino([(x, onda(x, n, fuerza)) for x in range(a - largo, b + 1, 3 if n else 6)])
        senal += (f'<clipPath id="z{i}"><rect x="{a}" y="290" width="{b - a}" height="240"/></clipPath>'
                  f'<g clip-path="url(#z{i})"><path class="cinta" d="{d}" fill="none" stroke="{color}" '
                  f'stroke-width="{grosor}" stroke-linejoin="round"/></g>')

    puertas = "".join(
        f'<rect x="{x - 7}" y="322" width="14" height="180" rx="7" fill="{NOCHE}" stroke="{CIAN}" stroke-width="3"/>'
        f'<rect class="paso" style="animation-delay:{i * .75}s" x="{x - 3}" y="328" width="6" height="168" rx="3" fill="{CIAN}"/>'
        + texto(x, 544, nombre, 28, CLARO, ancla="middle") for i, (x, nombre) in enumerate(compuertas))

    barras = ""
    for i in range(7):
        x = 968 + i * 29
        fase = 2 * math.pi * x / periodo
        retraso = -((math.pi / 2 - fase) / (2 * math.pi) % 1) * seg
        alto = .6 + .4 * math.sin(fase)
        barras += (f'<g class="caja barra" style="transform-origin:50% 100%;transform:scaleY({alto:.3f});animation-delay:{retraso:.3f}s">'
                   f'<rect x="{x}" y="342" width="20" height="150" fill="{CIAN}"/>'
                   f'<rect class="pico" style="animation-delay:{retraso:.3f}s" x="{x}" y="342" width="20" height="150" '
                   f'fill="{AMBAR}" opacity="{1 if alto > .97 else 0}"/></g>')

    nombre = ""
    for i, d in enumerate([-90, 140, -50, 200, -160, 70, -120, 180, -60, 110]):
        nombre += (f'<clipPath id="n{i}"><rect x="0" y="{38 + i * 15}" width="1200" height="15.5"/></clipPath>'
                   f'<g clip-path="url(#n{i})"><text class="t franja" style="--d:{d}px" x="54" y="150" font-size="130">Brian Barreto</text></g>')
    # tapa las costuras entre franjas cuando ya están en su sitio
    nombre += '<text class="t entero" x="54" y="150" font-size="130">Brian Barreto</text>'

    guardar("portada.svg", 1200, 576, "Brian Barreto, analista de datos: del ruido a la señal",
            nombre + texto(60, 214, "Analista de datos", 48, CIAN)
            + texto(60, 260, "Experiencia de cliente en Claro Colombia", 32, CLARO)
            + senal + barras + puertas,
            f"""
            .cinta{{animation:correr {seg * largo // periodo}s linear infinite}}
            @keyframes correr{{from{{transform:translateX(0)}}to{{transform:translateX({largo}px)}}}}
            .barra{{animation:medir {seg}s cubic-bezier(.37,0,.63,1) infinite}}
            @keyframes medir{{0%,100%{{transform:scaleY(1)}}50%{{transform:scaleY(.2)}}}}
            .pico{{animation:pico {seg}s linear infinite}}
            @keyframes pico{{0%,9%,91%,100%{{opacity:1}}10%,90%{{opacity:0}}}}
            .paso{{animation:paso 3s ease-in-out infinite}}
            @keyframes paso{{0%,60%,100%{{opacity:.25}}20%{{opacity:1}}}}
            .entero{{animation:entero 1.8s step-end both}}@keyframes entero{{from{{opacity:0}}to{{opacity:1}}}}
            .franja{{animation:sintonizar 1.8s cubic-bezier(.2,.8,.2,1) both}}
            @keyframes sintonizar{{0%{{transform:translateX(var(--d));opacity:.2}}35%{{transform:translateX(calc(var(--d)*-.45));opacity:.7}}
            65%{{transform:translateX(calc(var(--d)*.15));opacity:1}}100%{{transform:none}}}}""".replace("\n", ""))


# ---------------------------------------------------------------- tarjetas de proyectos
def tarjeta(archivo, titulo, lineas, stack, dibujo, animacion):
    cuerpo = f'<rect width="800" height="250" fill="{PANEL}" opacity=".55"/>{dibujo}'
    cuerpo += texto(40, 312, titulo, 38, clase="t")
    cuerpo += "".join(texto(40, 356 + i * 36, linea, 29, CLARO) for i, linea in enumerate(lineas))
    cuerpo += texto(40, 440, stack, 26, CIAN)
    guardar(f"proyecto-{archivo}.svg", 800, 470, titulo, cuerpo, animacion, margen=16)


def nps():
    dibujo = ""
    for i, (nombre, valor) in enumerate([("App", 72), ("WhatsApp", 84), ("Tienda", 78), ("Bot", 66)]):
        x = 115 + i * 190
        arco = f'd="M{x - 70} 170A70 70 0 0 1 {x + 70} 170" fill="none" stroke-width="20"'
        dibujo += (f'<path {arco} stroke="{AZUL}" opacity=".35"/>'
                   f'<path class="arco" {arco} stroke="{CIAN}" pathLength="100" stroke-dasharray="100 200" '
                   f'style="stroke-dashoffset:{100 - valor};--o:{100 - valor};animation-delay:{i * .25}s"/>'
                   f'<path class="aguja" d="M{x} 170V118" stroke="#fff" stroke-width="6" stroke-linecap="round" '
                   f'style="transform-origin:{x}px 170px;transform:rotate({valor * 1.8 - 90}deg);--g:{valor * 1.8 - 90}deg;animation-delay:{i * .25}s"/>'
                   f'<circle cx="{x}" cy="170" r="9" fill="#fff"/>' + texto(x, 218, nombre, 28, CLARO, ancla="middle"))
    tarjeta("nps-digital", "NPS Digital",
            ["Cuatro encuestas digitales en un solo", "tablero, contrastadas contra Power BI."],
            "Python · Oracle · JavaScript", dibujo,
            ".arco{animation:arco 8s ease-in-out infinite both}.aguja{animation:aguja 8s ease-in-out infinite both}"
            "@keyframes arco{0%,100%{stroke-dashoffset:100}22%,88%{stroke-dashoffset:var(--o)}}"
            "@keyframes aguja{0%,100%{transform:rotate(-90deg)}22%,88%{transform:rotate(var(--g))}}")


def soporte():
    ys = [128, 112, 134, 118, 100, 122, 108, 130, 116, 205]
    pts = [(50 + i * 76, y) for i, y in enumerate(ys)]
    x, y = pts[-1]
    dibujo = (f'<rect x="0" y="78" width="800" height="78" fill="{AZUL}" opacity=".32"/>'
              f'<path class="serie" d="{camino(pts)}" fill="none" stroke="{CIAN}" stroke-width="7" stroke-linejoin="round" '
              'stroke-linecap="round" pathLength="100" stroke-dasharray="100 200"/>'
              + texto(40, 58, "Margen de error", 26, CLARO)
              + f'<circle class="onda" cx="{x}" cy="{y}" r="30" fill="none" stroke="{AMBAR}" stroke-width="5" opacity=".5"/>'
              f'<circle class="punto" cx="{x}" cy="{y}" r="15" fill="{AMBAR}"/>')
    tarjeta("soporte-fallas", "Soporte y fallas masivas",
            ["Alarmas que suenan solo si el cambio", "supera el margen de error al 95 %."],
            "Python · Oracle · Estadística", dibujo,
            ".serie{animation:serie 8s ease-in-out infinite}.punto,.onda{transform-box:fill-box;transform-origin:center}"
            ".punto{animation:punto 8s infinite}.onda{animation:onda 8s ease-out infinite}"
            "@keyframes serie{0%{stroke-dashoffset:100}45%,94%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}"
            "@keyframes punto{0%,43%{transform:scale(0)}48%{transform:scale(1.3)}52%,94%{transform:scale(1)}100%{transform:scale(0)}}"
            "@keyframes onda{0%,46%{transform:scale(.4);opacity:0}48%{opacity:1}60%{transform:scale(1.5);opacity:0}"
            "61%{transform:scale(.4);opacity:0}63%{opacity:1}75%{transform:scale(1.5);opacity:0}76%{transform:scale(.4);opacity:0}"
            "78%{opacity:1}90%,100%{transform:scale(1.5);opacity:0}}")


def factura():
    altos, falla = [80, 104, 92, 126, 112, 140, 122, 150, 134], 6
    dibujo, animacion = "", ""
    for i, h in enumerate(altos):
        x = 48 + i * 80
        dibujo += f'<rect x="{x}" y="{215 - h}" width="52" height="{h}" fill="none" stroke="{AZUL}" stroke-width="3" stroke-dasharray="8 7"/>'
        if i <= falla:
            dibujo += f'<rect class="b{i}" x="{x}" y="{215 - h}" width="52" height="{h}" fill="{AMBAR if i == falla else CIAN}" stroke="{AMBAR if i == falla else CIAN}" stroke-width="4"/>'
            pasa = 5 + i * 7
            animacion += (f".b{i}{{animation:b{i} 8s infinite}}@keyframes b{i}"
                          f"{{0%,{pasa}%{{opacity:0}}{pasa + 3}%,94%{{opacity:1}}100%{{opacity:0}}}}")
    fin = 48 + falla * 80 + 66
    dibujo += f'<path class="lector" d="M{fin} 28V228" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    tarjeta("factura-pago-cobro", "Factura, pago y cobro",
            ["Si un dato no pasa los controles, la", "corrida se detiene antes de publicar."],
            "Python · Oracle", dibujo,
            animacion + f".lector{{animation:lector 8s linear infinite}}@keyframes lector{{0%,3%{{transform:translateX(-{fin - 30}px)}}"
            "50%,94%{transform:none;opacity:1}100%{transform:none;opacity:0}}")


def indicadores():
    colores, dibujo, animacion = [CIAN, AZUL, "#fff"], "", ""
    tramos = [(0, 50), (50, 32), (82, 18)]
    for fila in range(4):
        for col in range(6):
            n = fila * 6 + col
            grupo = 0 if n < 12 else 1 if n < 20 else 2
            dibujo += (f'<rect x="{50 + col * 58}" y="{34 + fila * 47}" width="50" height="39" rx="3" fill="{PANEL}" stroke="{AZUL}" stroke-width="2"/>'
                       f'<rect class="g{grupo}" x="{50 + col * 58}" y="{34 + fila * 47}" width="50" height="39" rx="3" fill="{colores[grupo]}"/>')
    dibujo += f'<path d="M428 125H478M462 109L478 125L462 141" fill="none" stroke="{CLARO}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    for i, (inicio, valor) in enumerate(tramos):
        dibujo += (f'<circle class="a{i}" cx="630" cy="125" r="72" fill="none" stroke="{colores[i]}" stroke-width="34" pathLength="100" '
                   f'stroke-dasharray="{valor - 1.5} 100" transform="rotate({inicio * 3.6 - 90} 630 125)"/>')
        t = 6 + i * 14
        animacion += (f".g{i}{{animation:g{i} 8s infinite}}@keyframes g{i}{{0%,{t}%{{opacity:0}}{t + 7}%,94%{{opacity:1}}100%{{opacity:0}}}}"
                      f".a{i}{{animation:a{i} 8s ease-out infinite}}@keyframes a{i}{{0%,{t + 4}%{{stroke-dasharray:0 100;opacity:0}}{t + 5}%{{opacity:1}}"
                      f"{t + 16}%,94%{{stroke-dasharray:{valor - 1.5} 100;opacity:1}}100%{{stroke-dasharray:{valor - 1.5} 100;opacity:0}}}}")
    tarjeta("indicadores-cx", "Indicadores CX",
            ["Un Excel entra, un tablero web sale.", "Se actualiza con doble clic."],
            "Python · Excel", dibujo, animacion)


def suficiencia():
    dibujo, x, animacion = f'<rect x="50" y="92" width="700" height="70" fill="{AZUL}" opacity=".25"/>', 50, ""
    for i, (ancho, color) in enumerate([(180, CIAN), (150, "#2AB4EA"), (130, AZUL), (120, "#8FB4F5")]):
        dibujo += f'<rect class="s{i}" x="{x}" y="92" width="{ancho - 5}" height="70" fill="{color}" style="transform-origin:{x}px 0"/>'
        t = 4 + i * 9
        cae = {2: "56%{transform:none}62%,94%{transform:scaleX(0);opacity:1}", 3: "56%{transform:none}62%,94%{transform:translateX(-130px);opacity:1}"}.get(i, "94%{transform:none;opacity:1}")
        animacion += (f".s{i}{{animation:s{i} 9s ease-in-out infinite}}@keyframes s{i}{{0%,{t}%{{transform:scaleX(0);opacity:1}}"
                      f"{t + 9}%{{transform:none}}{cae}98%,100%{{transform:scaleX(0);opacity:0}}}}")
        x += ancho
    dibujo += (f'<path d="M600 70V184" stroke="{AMBAR}" stroke-width="7" stroke-linecap="round"/>' + texto(600, 54, "Meta", 30, AMBAR, ancla="middle")
               + f'<g class="si">{texto(50, 218, "Alcanza", 32, CIAN)}</g>'
               f'<g class="no" opacity="0">{texto(50, 218, "Una iniciativa se retrasa: no alcanza", 32, AMBAR)}</g>')
    tarjeta("suficiencia", "Calculadora de suficiencia",
            ["¿Las iniciativas alcanzan la meta?", "¿Y qué pasa si una se retrasa?"],
            "JavaScript · Excel · Simulación", dibujo,
            animacion + ".si{animation:si 9s infinite}.no{animation:no 9s infinite}"
            "@keyframes si{0%,38%{opacity:0}42%,56%{opacity:1}59%,100%{opacity:0}}@keyframes no{0%,60%{opacity:0}64%,94%{opacity:1}98%,100%{opacity:0}}")


def etl():
    filas = ""
    for c in range(4):
        for r in range(3):
            y, x = 74 + r * 44, -560 + c * 280 + r * 46
            filas += "".join(f'<rect x="{x + k * 50}" y="{y}" width="{w}" height="20" rx="3" fill="{color}"/>'
                             for k, (w, color) in enumerate([(42, CIAN), (42, AZUL), (72, CLARO)]))
    niveles = ""
    for i in range(3):
        y = 196 - i * 48
        niveles += (f'<g class="n" style="animation-delay:{i * .9}s"><path d="M570 {y - 40}V{y}A85 20 0 0 0 740 {y}V{y - 40}Z" fill="{[AZUL, "#2AB4EA", CIAN][i]}"/>'
                    f'<ellipse cx="655" cy="{y - 40}" rx="85" ry="20" fill="{["#7FA6EC", "#7AD3F3", "#A5F4FA"][i]}"/></g>')
    dibujo = (f'<clipPath id="tubo"><rect y="50" width="560" height="160"/></clipPath><g clip-path="url(#tubo)"><g class="filas">{filas}</g></g>{niveles}')
    tarjeta("etl-facturacion", "ETL de facturación",
            ["Carga a Oracle en lotes de 5.000 filas.", "Si se repite, no duplica nada."],
            "Python · pandas · Oracle", dibujo,
            ".filas{animation:filas 4s linear infinite}@keyframes filas{to{transform:translateX(280px)}}"
            ".n{animation:n 8s ease-out infinite both}@keyframes n{0%{transform:translateY(-26px);opacity:0}10%,80%{transform:none;opacity:1}92%,100%{transform:none;opacity:0}}")


# ---------------------------------------------------------------- apps (Entreno y Cuentas Claras usan capturas de apps/img)
def captura(nombre, x, y, ancho, alto, extra=""):
    datos = base64.b64encode((RAIZ / "apps" / "img" / f"{nombre}.webp").read_bytes()).decode()
    return (f'<image href="data:image/webp;base64,{datos}" x="{x}" y="{y}" width="{ancho}" height="{alto}" '
            f'preserveAspectRatio="xMidYMin slice" {extra}/>')


def pases(nombres, ancho, alto, seg=3.5):
    """Capturas que se relevan con un fundido; sin movimiento queda la primera."""
    total, n = seg * len(nombres), len(nombres)
    cuerpo = "".join(captura(nombre, 0, 0, ancho, alto, f'class="pase" style="animation-delay:{(i - n) * seg}s" opacity="{int(i == 0)}"')
                     for i, nombre in enumerate(nombres))
    p, f = 100 / n, 70 / total  # f: 0,7 s de fundido
    return cuerpo, (f".pase{{animation:pase {total}s linear infinite}}@keyframes pase{{0%{{opacity:0}}{f:.2f}%,{p:.2f}%{{opacity:1}}"
                    f"{p + f:.2f}%,100%{{opacity:0}}}}")


def app(archivo, ancho, alto, titulo, lineas, stack, dibujo, animacion):
    cuerpo = f'<rect width="{ancho}" height="{alto}" fill="{PANEL}"/>{dibujo}<rect y="{alto}" width="{ancho}" height="300" fill="{NOCHE}"/>'
    cuerpo += texto(40, alto + 58, titulo, 38, clase="t")
    cuerpo += "".join(texto(40, alto + 102 + i * 36, linea, 29, CLARO) for i, linea in enumerate(lineas))
    cuerpo += texto(40, alto + 114 + len(lineas) * 36, stack, 26, CIAN)
    guardar(f"app-{archivo}.svg", ancho, alto + 144 + len(lineas) * 36, titulo, cuerpo, animacion, margen=16, tope=700_000)


def onda_corta():
    """La aguja barre el dial; en la emisora la estática se vuelve voz."""
    limpia = [(x, 92 - 34 * math.sin(2 * math.pi * x / 130) * math.sin(math.pi * x / 800)) for x in range(0, 801, 4)]
    sucia = [(x, y + 20 * math.sin(x * 1.9) + 17 * math.sin(x * .83 + 1) + 11 * math.sin(x * 3.1 + 2)) for x, y in limpia]
    marcas = "".join(f'<path d="M{x} 218V{186 if i % 5 == 0 else 200}" stroke="{AZUL}" stroke-width="4" stroke-linecap="round"/>'
                     for i, x in enumerate(range(40, 761, 24)))
    dibujo = (f'<path class="sucia" d="{camino(sucia)}" fill="none" stroke="{AZUL}" stroke-width="4" stroke-linejoin="round" opacity="0"/>'
              f'<path class="limpia" d="{camino(limpia)}" fill="none" stroke="{CIAN}" stroke-width="7" stroke-linecap="round"/>{marcas}'
              f'<path class="dial" d="M520 166V230" stroke="{AMBAR}" stroke-width="8" stroke-linecap="round"/>')
    app("onda-corta", 800, 250, "Onda Corta", ["Aprende inglés con una radio que te", "contesta y una historia que cambia."],
        "Android · JavaScript · Capacitor", dibujo,
        ".dial{animation:dial 9s ease-in-out infinite}.sucia{animation:sucia 9s linear infinite}.limpia{animation:limpia 9s linear infinite}"
        "@keyframes dial{0%,100%{transform:translateX(-440px)}22%{transform:translateX(190px)}42%,86%{transform:none}}"
        "@keyframes sucia{0%,36%,100%{opacity:1}44%,86%{opacity:0}}@keyframes limpia{0%,36%,100%{opacity:0}44%,86%{opacity:1}}")


def camera_on():
    """Diafragma abierto: luces del fondo grandes y borrosas. Cerrado: puntos."""
    v = [(75 * math.cos(2 * math.pi * i / 7), 75 * math.sin(2 * math.pi * i / 7)) for i in range(7)]
    hojas = "".join(f'<path d="M{x:.1f} {y:.1f}L{x + 9 * (x - a):.0f} {y + 9 * (y - b):.0f}" stroke="{AZUL}" stroke-width="4" vector-effect="non-scaling-stroke"/>'
                    for (a, b), (x, y) in zip(v, v[1:] + v[:1]))
    luces = "".join(f'<circle class="luz caja" cx="{x}" cy="{y}" r="{r}" fill="{color}" opacity=".6"/>' for x, y, r, color in [
        (385, 80, 30, AMBAR), (440, 150, 24, CIAN), (470, 62, 22, CLARO), (640, 70, 32, CIAN), (700, 140, 28, AMBAR), (735, 60, 20, CLARO), (395, 195, 20, AZUL)])
    dibujo = (f'<clipPath id="lente"><circle cx="175" cy="125" r="96"/></clipPath><circle cx="175" cy="125" r="96" fill="{NOCHE}"/>'
              f'<g clip-path="url(#lente)"><g transform="translate(175 125)"><g class="iris"><path d="{camino(v)}Z" fill="{AMBAR}"/>{hojas}</g></g></g>'
              f'<circle cx="175" cy="125" r="99" fill="none" stroke="{CIAN}" stroke-width="7"/>'
              f'<clipPath id="visor"><rect x="340" y="26" width="420" height="198" rx="10"/></clipPath>'
              f'<g clip-path="url(#visor)"><rect x="340" y="26" width="420" height="198" fill="{NOCHE}"/>{luces}'
              '<circle cx="560" cy="112" r="34" fill="#fff"/><path d="M490 224C490 176 520 158 560 158S630 176 630 224Z" fill="#fff"/></g>')
    app("camera-on", 800, 250, "Camera On", ["Aprende fotografía disparando con los", "controles de nueve cámaras."],
        "Android · three.js · Capacitor", dibujo,
        ".luz{transform-origin:center;animation:luz 8s ease-in-out infinite}.iris{animation:iris 8s ease-in-out infinite}"
        "@keyframes luz{0%,20%,100%{transform:none}50%,72%{transform:scale(.18)}}"
        "@keyframes iris{0%,20%,100%{transform:none}50%,72%{transform:rotate(38deg) scale(.24)}}")


def entreno():
    dibujo = "".join(f'<g class="movil" style="animation-delay:{i * -1.5}s"><clipPath id="m{i}"><rect x="{28 + i * 190}" y="22" width="174" height="386" rx="16"/></clipPath>'
                     f'<g clip-path="url(#m{i})">{captura("entreno-" + n, 28 + i * 190, 22, 174, 387)}</g></g>'
                     for i, n in enumerate(("hoy", "series", "coach", "comida")))
    app("entreno", 800, 430, "Entreno", ["Un entrenador 3D que arma tu plan según", "tu meta y cuenta cada repetición."],
        "Android · Kotlin · Jetpack Compose", dibujo,
        ".movil{animation:movil 6s ease-in-out infinite}@keyframes movil{0%,100%{transform:translateY(8px)}50%{transform:translateY(-8px)}}")


def cuentas():
    dibujo, animacion = pases([f"cuentas-{n}" for n in ("panel", "graficos", "gastos")], 800, 430)
    app("cuentas-claras", 800, 430, "Cuentas Claras", ["Muestra en qué se va tu dinero cada mes.", "Los datos nunca salen del navegador."],
        "Web · Next.js · TypeScript", dibujo, animacion)


# ---------------------------------------------------------------- trayectoria y contacto
def trayectoria():
    etapas = [("2015–2020", "Ingeniería", "Electrónica", "U. Manuela Beltrán"),
              ("2020 · 2021–2022", "Práctica y", "Joven Talento", "Movistar / Telefónica"),
              ("2022–2024", "Analítica", "Comercial", "Movistar / Telefónica"),
              ("Hoy", "Experiencia", "de cliente", "Claro Colombia")]
    d, cuerpo = "M0 380", ""
    for i, (cuando, uno, dos, donde) in enumerate(etapas):
        x, y = i * 300, 360 - i * 52
        d += f"{'H' + str(x) if i else ''}V{y}H{x + 300}"
        cuerpo += (f'<rect x="{x}" y="{y}" width="301" height="{400 - y}" fill="{PANEL}"/><g class="e" style="animation-delay:{.3 + i * .6}s">'
                   + texto(x + 24, y - 128, cuando, 28, CIAN) + texto(x + 24, y - 90, uno, 29, clase="t")
                   + texto(x + 24, y - 56, dos, 29, clase="t") + texto(x + 24, y - 20, donde, 27, CLARO) + "</g>")
    cuerpo += (f'<path d="{d}" fill="none" stroke="{AZUL}" stroke-width="6"/>'
               f'<path class="pulso" d="{d}" fill="none" stroke="{CIAN}" stroke-width="8" stroke-linecap="round" pathLength="100" stroke-dasharray="14 100" stroke-dashoffset="-86"/>')
    guardar("trayectoria.svg", 1200, 400, "Trayectoria de Brian Barreto", cuerpo,
            ".pulso{animation:pulso 5s linear infinite}@keyframes pulso{from{stroke-dashoffset:14}to{stroke-dashoffset:-100}}"
            ".e{animation:e .8s ease-out both}@keyframes e{from{opacity:0;transform:translateY(18px)}}")


def contacto():
    guardar("linkedin.svg", 580, 96, "Hablemos en LinkedIn",
            texto(34, 60, "Hablemos en LinkedIn", 32, NOCHE, clase="t")
            + f'<path class="flecha" d="M510 48H546M532 34L546 48L532 62" fill="none" stroke="{NOCHE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
            ".flecha{animation:f 1.8s ease-in-out infinite}@keyframes f{50%{transform:translateX(-10px)}}", fondo=CIAN)


if __name__ == "__main__":
    for dibujar in (portada, nps, soporte, factura, indicadores, suficiencia, etl, onda_corta, camera_on, entreno, cuentas, trayectoria, contacto):
        dibujar()
