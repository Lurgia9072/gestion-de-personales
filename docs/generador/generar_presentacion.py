# -*- coding: utf-8 -*-
"""Genera la presentación de sustentación (PowerPoint) del proyecto Gestión de Personales."""
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Cm, Pt

ROOT = Path(__file__).resolve().parents[2]
CAP = ROOT / "docs" / "capturas"
DIA = ROOT / "docs" / "diagramas"
LOGO_UNI = ROOT / "frontend" / "public" / "cibertec.png"
OUT = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "docs" / "Presentacion_Gestion_de_Personales_Grupo5.pptx")

INDIGO = RGBColor(0x4F, 0x46, 0xE5)
NAVY = RGBColor(0x1E, 0x1B, 0x4B)
TEXT = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xEE, 0xF2, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Cm(33.867), Cm(19.05)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, content, size=16, color=TEXT, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        segs = line if isinstance(line, list) else [(line, bold)]
        for seg, b in segs:
            r = p.add_run()
            r.text = seg
            r.font.size = Pt(size)
            r.font.bold = b
            r.font.color.rgb = color
            r.font.name = "Arial"
        p.space_after = Pt(6)
    return tb


def bullets(slide, x, y, w, h, items, size=16):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = "●  "
        r.font.size = Pt(size - 6)
        r.font.color.rgb = INDIGO
        if isinstance(it, tuple):
            r2 = p.add_run()
            r2.text = it[0]
            r2.font.bold = True
            r2.font.size = Pt(size)
            r2.font.color.rgb = TEXT
            r2.font.name = "Arial"
            it = it[1]
        r3 = p.add_run()
        r3.text = it
        r3.font.size = Pt(size)
        r3.font.color.rgb = TEXT
        r3.font.name = "Arial"
        p.space_after = Pt(10)
    return tb


def picture(slide, path, x, y, max_w, max_h, border=True):
    im = Image.open(path)
    ratio = min(max_w / im.width, max_h / im.height)
    w, h = int(im.width * ratio), int(im.height * ratio)
    px = x + (max_w - w) // 2
    pic = slide.shapes.add_picture(str(path), px, y, w, h)
    if border:
        pic.line.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
        pic.line.width = Pt(1)
    return pic


_n = [0]


def base(title, subtitle=None):
    _n[0] += 1
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, Cm(0.35), INDIGO)
    text(s, Cm(1.5), Cm(0.9), Cm(28), Cm(1.6), title, size=28, bold=True, color=NAVY)
    if subtitle:
        text(s, Cm(1.5), Cm(2.45), Cm(29), Cm(1), subtitle, size=14, color=MUTED)
    rect(s, Cm(1.5), Cm(3.5), Cm(2.2), Cm(0.12), INDIGO)
    text(s, Cm(1.5), SH - Cm(1.1), Cm(20), Cm(0.8), "Gestión de Personales  ·  Grupo 5  ·  Desarrollo de Aplicaciones Web I", size=10, color=MUTED)
    text(s, SW - Cm(3), SH - Cm(1.1), Cm(1.8), Cm(0.8), str(_n[0] + 1), size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


# 1. Portada -------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, Cm(14.5), SH, NAVY)
rect(s, Cm(2), Cm(2.2), Cm(3), Cm(3), INDIGO, MSO_SHAPE.ROUNDED_RECTANGLE)
picture(s, ROOT / "docs" / "capturas" / "logo_gp.png", Cm(2), Cm(2.2), Cm(3), Cm(3), border=False) if (ROOT / "docs" / "capturas" / "logo_gp.png").exists() else None
text(s, Cm(2), Cm(6.2), Cm(11.5), Cm(4), "Gestión de Personales", size=36, bold=True, color=WHITE)
text(s, Cm(2), Cm(10.6), Cm(11), Cm(3), "Sistema web de gestión de empleados, cargos y salarios con Spring Boot y Angular", size=15, color=RGBColor(0xC7, 0xD2, 0xFE))
text(s, Cm(2), Cm(15.6), Cm(11), Cm(2), ["Desarrollo de Aplicaciones Web I", "Quinto ciclo · Semestre 2026-II"], size=12, color=RGBColor(0xA5, 0xB4, 0xFC))
picture(s, LOGO_UNI, Cm(17), Cm(1.3), Cm(5), Cm(3.6), border=False)
text(s, Cm(17), Cm(5.6), Cm(15), Cm(1), "GRUPO 5", size=14, bold=True, color=INDIGO)
text(s, Cm(17), Cm(6.6), Cm(15.5), Cm(6), [
    [("Coordinadora: ", True), ("Peralta Monja, Mary Cruz", False)],
    [("Integrantes:", True)],
    "Apaza Arias, Jorge Alexis",
    "Peralta Monja, Mary Cruz",
    "Villanueva Chappa, Luis Alberto",
    "Yupa Arias, Lurgia Alida",
], size=15)
text(s, Cm(17), Cm(14.6), Cm(15), Cm(1.2), [[("Docente: ", True), ("[Nombre y apellidos del docente]", False)]], size=15)
text(s, Cm(17), Cm(16.2), Cm(15), Cm(1), "IES CIBERTEC · Escuela de Tecnología · Computación e Informática", size=11, color=MUTED)

# 2. Problema ------------------------------------------------------------------
s = base("El problema", "Diagnóstico situacional de las MYPE peruanas")
for i, (num, lbl, src) in enumerate([("99,1 %", "de las empresas formales son micro y pequeñas empresas", "PRODUCE, 2025"),
                                     ("70,9 %", "de la población ocupada tiene empleo informal", "INEI, 2024"),
                                     ("Ley 29733", "Protección de datos personales: nuevo reglamento vigente desde marzo de 2025", "D.S. 016-2024-JUS")]):
    x = Cm(1.5 + i * 10.4)
    rect(s, x, Cm(4.4), Cm(9.8), Cm(5.4), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + Cm(0.6), Cm(4.8), Cm(9), Cm(2), num, size=34, bold=True, color=INDIGO)
    text(s, x + Cm(0.6), Cm(6.9), Cm(8.8), Cm(2.2), lbl, size=14)
    text(s, x + Cm(0.6), Cm(8.9), Cm(8.8), Cm(0.8), src, size=10, color=MUTED)
bullets(s, Cm(1.5), Cm(10.6), Cm(31), Cm(7), [
    ("Información dispersa: ", "datos del personal en hojas de cálculo, cuadernos y legajos de papel, con duplicados."),
    ("Búsquedas lentas: ", "encontrar a un empleado por su DNI exige revisar varios archivos."),
    ("Errores y riesgos: ", "salarios fuera del rango del cargo y archivos sin contraseña o con claves en texto plano."),
], size=16)

# 3. SEPTE ---------------------------------------------------------------------
s = base("Análisis SEPTE", "Variables del entorno que justifican el proyecto")
septe = [("S", "Social", "Alta informalidad laboral: un registro ordenado del personal facilita la formalización."),
         ("E", "Económico", "MYPE con márgenes reducidos: tecnologías de código abierto y sin costo de licencias."),
         ("P", "Político", "Ley 29733 y D.S. 016-2024-JUS; planilla electrónica (D.S. 018-2007-TR)."),
         ("T", "Tecnológico", "Política Nacional de Transformación Digital al 2030; Java, Spring y Angular son estándares."),
         ("E", "Ecológico", "Menos papel y menos espacio de archivo (ecoeficiencia, D.S. 009-2009-MINAM).")]
for i, (l, t, d) in enumerate(septe):
    y = Cm(4.3 + i * 2.75)
    c = rect(s, Cm(1.5), y, Cm(1.9), Cm(1.9), INDIGO, MSO_SHAPE.OVAL)
    c.text_frame.text = l
    c.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    c.text_frame.paragraphs[0].runs[0].font.size = Pt(20)
    c.text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, Cm(4), y - Cm(0.1), Cm(6), Cm(1), t, size=17, bold=True, color=NAVY)
    text(s, Cm(4), y + Cm(0.8), Cm(28), Cm(1.2), d, size=14, color=TEXT)

# 4. Objetivos -----------------------------------------------------------------
s = base("Objetivos SMART", "Objetivo general: aplicación web empresarial con Spring (backend) y Angular (frontend)")
objs = [("OBJ 1", "Reducir en 60 % el tiempo de registro o actualización de un empleado (de 10 a 4 min) en 4 semanas.", "%Reducción = 1 − (TiempoConSistema / TiempoSinSistema)"),
        ("OBJ 2", "Resolver el 95 % de las búsquedas por documento en menos de 5 segundos durante el primer mes.", "% = ConsultasMenores5s / TotalConsultas × 100"),
        ("OBJ 3", "100 % de contraseñas cifradas con BCrypt y 100 % de pruebas exitosas antes de la Sesión 13.", "Resultado: 19 / 19 pruebas = 100 %")]
for i, (k, d, ind) in enumerate(objs):
    y = Cm(4.3 + i * 4.4)
    rect(s, Cm(1.5), y, Cm(31), Cm(3.9), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Cm(2.1), y + Cm(0.4), Cm(3), Cm(1), k, size=20, bold=True, color=INDIGO)
    text(s, Cm(5.6), y + Cm(0.35), Cm(26), Cm(1.8), d, size=16)
    text(s, Cm(5.6), y + Cm(2.3), Cm(26), Cm(1), "Indicador: " + ind, size=13, color=MUTED)

# 5. Solución ------------------------------------------------------------------
s = base("La solución: Gestión de Personales", "Funcionalidades del alcance")
bullets(s, Cm(1.5), Cm(4.3), Cm(14), Cm(13), [
    ("Login seguro: ", "correo y contraseña en MySQL, cifrada con BCrypt; token JWT."),
    ("Registrar ", "empleados con validaciones y salario dentro del rango del cargo."),
    ("Editar ", "datos personales y laborales."),
    ("Eliminar ", "con confirmación y animación."),
    ("Buscar ", "por número de documento (DNI, CE o pasaporte)."),
    ("Consultar ", "cargos, rangos salariales y promedios."),
    ("Mensajes ", "de éxito, error (no se logró) y advertencia."),
], size=15)
picture(s, CAP / "06_empleados_listado.png", Cm(16), Cm(4.3), Cm(16.5), Cm(12.5))

# 6. Arquitectura --------------------------------------------------------------
s = base("Arquitectura y tecnologías", "Cliente-servidor en capas con API REST")
picture(s, DIA / "arquitectura.png", Cm(1.2), Cm(4.0), Cm(20), Cm(13.5), border=False)
bullets(s, Cm(22), Cm(4.3), Cm(11), Cm(13), [
    ("Backend: ", "Java 17, Spring Boot 3.4"),
    ("Spring MVC: ", "servicios REST"),
    ("Spring Data JPA ", "+ MySQL 8"),
    ("Lombok: ", "entidades y DTO"),
    ("Spring Security: ", "BCrypt + JWT"),
    ("Frontend: ", "Angular 19"),
    ("Pruebas: ", "JUnit 5, Mockito, MockMvc"),
], size=14)

# 7. Login seguro --------------------------------------------------------------
s = base("Servicio REST de login", "POST /api/auth/login · usuario y contraseña en la base de datos · BCryptPasswordEncoder")
picture(s, DIA / "secuencia_login.png", Cm(1.2), Cm(4.1), Cm(12.5), Cm(10.5), border=False)
picture(s, CAP / "34_bd_mysql_bcrypt.png", Cm(14.3), Cm(4.1), Cm(18.5), Cm(13))

# 8. API REST ------------------------------------------------------------------
s = base("Servicios web REST", "GET · POST · PUT · DELETE que persisten en MySQL")
rows = [("Método", "Endpoint", "Operación"),
        ("POST", "/api/auth/login", "Login (JWT)"),
        ("GET", "/api/empleados", "Listar empleados"),
        ("GET", "/api/empleados/documento/{n}", "Buscar por documento"),
        ("POST", "/api/empleados", "Registrar empleado"),
        ("PUT", "/api/empleados/{id}", "Editar datos personales"),
        ("DELETE", "/api/empleados/{id}", "Eliminar empleado"),
        ("GET", "/api/cargos", "Consultar cargos y salarios"),
        ("POST/PUT/DELETE", "/api/cargos[/{id}]", "Mantener cargos")]
tbl = s.shapes.add_table(len(rows), 3, Cm(1.5), Cm(4.3), Cm(16), Cm(11)).table
for c, w in enumerate((Cm(3.6), Cm(7.4), Cm(5))):
    tbl.columns[c].width = w
for r, row in enumerate(rows):
    for c, v in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = v
        para = cell.text_frame.paragraphs[0]
        para.runs[0].font.size = Pt(12)
        para.runs[0].font.bold = r == 0 or c == 0
        para.runs[0].font.color.rgb = WHITE if r == 0 else TEXT
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (LIGHT if r % 2 else WHITE)
picture(s, CAP / "29_api_post_empleado.png", Cm(18.3), Cm(4.3), Cm(14.5), Cm(13))

# 9-11. Demo -------------------------------------------------------------------
s = base("Demostración: acceso", "Logo animado, validaciones y mensajes")
picture(s, CAP / "01_login.png", Cm(1.5), Cm(4.2), Cm(15.2), Cm(10))
picture(s, CAP / "03_login_error_credenciales.png", Cm(17.3), Cm(4.2), Cm(15.2), Cm(10))
text(s, Cm(1.5), Cm(14.6), Cm(15), Cm(2), "Pantalla de inicio de sesión (lurgiayupa@gmail.com / 123)", size=13, color=MUTED, align=PP_ALIGN.CENTER)
text(s, Cm(17.3), Cm(14.6), Cm(15), Cm(2), "Advertencia: datos incompletos · Error: credenciales incorrectas", size=13, color=MUTED, align=PP_ALIGN.CENTER)

s = base("Demostración: gestión de empleados", "Registrar · editar · eliminar · buscar por documento")
for i, (img, lbl) in enumerate([("10_empleado_registrado_exito.png", "Registro exitoso"),
                                ("08_salario_fuera_rango_warning.png", "Advertencia: salario fuera de rango"),
                                ("17_confirmar_eliminacion.png", "Confirmación de eliminación"),
                                ("12_busqueda_por_documento.png", "Búsqueda por documento")]):
    x = Cm(1.5 + (i % 2) * 15.8)
    y = Cm(4.0 + (i // 2) * 7.1)
    picture(s, CAP / img, x, y, Cm(15.2), Cm(5.9))
    text(s, x, y + Cm(5.95), Cm(15.2), Cm(0.8), lbl, size=11, color=MUTED, align=PP_ALIGN.CENTER)

s = base("Demostración: cargos y salarios", "Rango salarial, promedio pagado y empleados por cargo")
picture(s, CAP / "21_cargos_salarios.png", Cm(1.5), Cm(4.2), Cm(19.5), Cm(13))
picture(s, CAP / "05_dashboard_bienvenida.png", Cm(21.5), Cm(4.2), Cm(11), Cm(7))
text(s, Cm(21.5), Cm(11.2), Cm(11), Cm(1.5), "Panel de inicio con indicadores y mensaje de bienvenida", size=12, color=MUTED, align=PP_ALIGN.CENTER)

# 12. Pruebas ------------------------------------------------------------------
s = base("Pruebas de la capa de acceso a datos", "19 pruebas automatizadas · 100 % exitosas")
bullets(s, Cm(1.5), Cm(4.3), Cm(13), Cm(13), [
    ("EmpleadoRepositoryTest: ", "insertar, actualizar, eliminar, listar y buscar."),
    ("CargoRepositoryTest: ", "insertar, actualizar, eliminar y listar."),
    ("UsuarioRepositoryTest: ", "contraseña cifrada con BCrypt."),
    ("EmpleadoServiceImplTest: ", "reglas de negocio con Mockito."),
    ("AuthControllerTest: ", "login 200 / 401 / 400 y acceso sin token."),
], size=15)
picture(s, CAP / "35_pruebas_unitarias.png", Cm(15), Cm(4.6), Cm(18), Cm(10))

# 13. Ventaja comparativa ----------------------------------------------------------
s = base("Ventaja comparativa y beneficiarios")
bullets(s, Cm(1.5), Cm(4.3), Cm(15.5), Cm(13), [
    ("Frente a hojas de cálculo: ", "búsqueda inmediata, sin duplicados, acceso seguro."),
    ("Frente a software comercial: ", "sin costo de licencias y adaptable a cada empresa."),
    ("Diferencial: ", "validación del salario según el rango del cargo."),
], size=15)
text(s, Cm(18), Cm(4.3), Cm(14.5), Cm(1), "Beneficiarios directos", size=17, bold=True, color=INDIGO)
text(s, Cm(18), Cm(5.4), Cm(14.5), Cm(3.5), ["Administradores y personal de RR.HH. de las MYPE", "Dueños y gerentes", "Equipo desarrollador (Grupo 5)"], size=14)
text(s, Cm(18), Cm(9.6), Cm(14.5), Cm(1), "Beneficiarios indirectos", size=17, bold=True, color=INDIGO)
text(s, Cm(18), Cm(10.7), Cm(14.5), Cm(3.5), ["Trabajadores (datos correctos y protegidos)", "SUNAT / MTPE (información ordenada)", "Proveedores de TI y alojamiento"], size=14)

# 14. Conclusiones -----------------------------------------------------------------
s = base("Conclusiones y recomendaciones")
text(s, Cm(1.5), Cm(4.2), Cm(15), Cm(1), "Conclusiones", size=18, bold=True, color=INDIGO)
bullets(s, Cm(1.5), Cm(5.4), Cm(15), Cm(12), [
    "Las MYPE necesitan herramientas de bajo costo para ordenar a su personal; el sistema centraliza el registro, la búsqueda y la consulta de salarios.",
    "Spring MVC, Spring Data JPA, Lombok y Spring Security permitieron una API REST completa con login y contraseña cifrada con BCrypt.",
    "Las 19 pruebas son exitosas y Angular consume todos los servicios con mensajes claros.",
], size=13)
text(s, Cm(17.5), Cm(4.2), Cm(15), Cm(1), "Recomendaciones", size=18, bold=True, color=INDIGO)
bullets(s, Cm(17.5), Cm(5.4), Cm(15), Cm(12), [
    "Realizar un piloto de 4 semanas en una MYPE para medir los indicadores SMART.",
    "Agregar roles, auditoría, recuperación de contraseña, reportes y HTTPS en producción.",
    "Definir desde el inicio un formato único de errores y escribir las pruebas junto con los repositorios.",
], size=13)

# 15. Gracias ----------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, NAVY)
text(s, Cm(0), Cm(6.5), SW, Cm(2.5), "¡Gracias!", size=48, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, Cm(0), Cm(9.5), SW, Cm(1.5), "Gestión de Personales · Grupo 5 · IES CIBERTEC", size=18, color=RGBColor(0xC7, 0xD2, 0xFE), align=PP_ALIGN.CENTER)
text(s, Cm(0), Cm(11.3), SW, Cm(1.5), "¿Preguntas?", size=16, color=RGBColor(0xA5, 0xB4, 0xFC), align=PP_ALIGN.CENTER)

prs.save(OUT)
print("OK", OUT, len(prs.slides), "diapositivas")
