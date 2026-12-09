"""Turn the revised proposal into the final degree-project report (python-docx, style-preserving edits)."""
import copy, sys
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC, DST = sys.argv[1], sys.argv[2]
d = Document(SRC)
body = d.element.body


def paras():
    return [Paragraph(e, d) for e in body.iterchildren() if e.tag == qn('w:p')]


def find(text, style=None, startswith=True):
    hits = [p for p in paras() if (p.text.strip().startswith(text) if startswith else p.text.strip() == text)
            and (style is None or p.style.name == style)]
    assert len(hits) == 1, (text, style, len(hits))
    return hits[0]


def set_text(p, text, bold_lead=None):
    """Replace a paragraph's runs with plain text, keeping the first run's formatting."""
    runs = p._p.findall(qn('w:r'))
    tpl = copy.deepcopy(runs[0]) if runs else None
    for r in p._p.findall(qn('w:r')) + p._p.findall(qn('w:hyperlink')):
        p._p.remove(r)
    def add(t, bold):
        r = copy.deepcopy(tpl) if tpl is not None else OxmlElement('w:r')
        for child in list(r):
            if child.tag != qn('w:rPr'):
                r.remove(child)
        rpr = r.find(qn('w:rPr'))
        if rpr is not None:
            for b in rpr.findall(qn('w:b')):
                rpr.remove(b)
        if bold:
            if rpr is None:
                rpr = OxmlElement('w:rPr'); r.insert(0, rpr)
            rpr.append(OxmlElement('w:b'))
        te = OxmlElement('w:t'); te.text = t; te.set(qn('xml:space'), 'preserve'); r.append(te)
        p._p.append(r)
    if bold_lead:
        add(bold_lead, True); add(' ' + text, False)
    else:
        add(text, False)
    return p


TPL_BODY = copy.deepcopy(find('En Cúcuta, con cerca', 'First Paragraph')._p)
TPL_H1 = copy.deepcopy(find('3. PROBLEMA Y JUSTIFICACIÓN', 'Heading 1')._p)
TPL_H2 = copy.deepcopy(find('3.1 Planteamiento del problema', 'Heading 2')._p)
TPL_CAP = copy.deepcopy(find('Tabla 5.1.', 'TablaTitulo')._p)
TPL_TBL4 = copy.deepcopy(d.tables[2]._tbl)   # Tabla 5.1: 4 columns, 6 rows
TPL_TBL3 = copy.deepcopy(d.tables[8]._tbl)   # Tabla B.2: 3 columns


def strip_bookmarks(el):
    for tag in ('w:bookmarkStart', 'w:bookmarkEnd'):
        for b in el.iter(qn(tag)):
            b.getparent().remove(b)
    return el


def new_p(tpl, text, bold_lead=None, style=None):
    el = strip_bookmarks(copy.deepcopy(tpl))
    p = Paragraph(el, d)
    set_text(p, text, bold_lead)
    if style:
        p.style = d.styles[style]
    return el


def insert_after(anchor_el, elements):
    for el in elements:
        anchor_el.addnext(el)
        anchor_el = el
    return anchor_el


def insert_before(anchor_el, elements):
    for el in elements:
        anchor_el.addprevious(el)


def cell_text(cell, text, bold=False):
    ps = cell.paragraphs
    if bold:
        set_text(ps[0], '', bold_lead=text)
        last = ps[0]._p.findall(qn('w:r'))[-1]
        ps[0]._p.remove(last)
    else:
        set_text(ps[0], text)
    for extra in ps[1:]:
        extra._p.getparent().remove(extra._p)


def set_widths(tbl, ratios):
    grid = tbl.find(qn('w:tblGrid'))
    cols = grid.findall(qn('w:gridCol'))
    total = sum(int(c.get(qn('w:w'))) for c in cols)
    widths = [int(total * r) for r in ratios]
    for c, w in zip(cols, widths):
        c.set(qn('w:w'), str(w))
    for tr in tbl.findall(qn('w:tr')):
        for tc, w in zip(tr.findall(qn('w:tc')), widths):
            tcpr = tc.find(qn('w:tcPr'))
            tcw = tcpr.find(qn('w:tcW')) if tcpr is not None else None
            if tcw is not None:
                tcw.set(qn('w:w'), str(w)); tcw.set(qn('w:type'), 'dxa')


def new_table(tpl, rows, ratios=None):
    tbl = copy.deepcopy(tpl)
    t = Table(tbl, d)
    while len(t.rows) < len(rows):
        tbl.append(copy.deepcopy(t.rows[-1]._tr))
    while len(t.rows) > len(rows):
        tbl.remove(t.rows[-1]._tr)
    for i, (r, values) in enumerate(zip(t.rows, rows)):
        for c, v in zip(r.cells, values):
            cell_text(c, v, bold=(i == 0))
    if ratios:
        set_widths(tbl, ratios)
    return tbl


def remove_following_body(heading_p, stop_styles=('Heading 1', 'Heading 2')):
    """Remove paragraphs and tables after a heading until the next heading; keeps bookmarks."""
    el = heading_p._p.getnext()
    while el is not None:
        nxt = el.getnext()
        if el.tag == qn('w:p'):
            p = Paragraph(el, d)
            if p.style.name in stop_styles:
                break
            body.remove(el)
        elif el.tag == qn('w:tbl'):
            body.remove(el)
        el = nxt


# ---------------------------------------------------------------- 1.1 and 1.2
set_text(find('El documento sigue las ocho secciones'),
    'El documento es el informe final del trabajo de grado. La Sección 2 presenta el resumen y las palabras clave; '
    'la Sección 3, la introducción, el problema y la justificación; la Sección 4, el marco teórico y el estado del arte; '
    'la Sección 5, los objetivos y las acotaciones; la Sección 6, la metodología, la planificación y el desarrollo por cada '
    'objetivo específico; la Sección 7, los resultados y las evidencias de cumplimiento; la Sección 8, las conclusiones y '
    'las recomendaciones; y la Sección 9, las referencias. El detalle metodológico, los requisitos, la estructura de desglose '
    'del trabajo, la viabilidad, los recursos, las consideraciones legales y éticas y el uso de inteligencia artificial '
    'generativa se presentan en los anexos. El manual de usuario, el manual técnico, el instalable, la estructura de la base '
    'de datos y el código fuente se entregan como documentos separados.')

h12 = find('1.2 Estado del documento', 'Heading 2')
remove_following_body(h12)
insert_after(h12._p, [new_p(TPL_BODY,
    'Este documento es la versión final del trabajo de grado (diciembre de 2026). Reporta como resultado el producto de '
    'software Buseta Ya, versión 1.0.0, con la evidencia verificable de los objetivos OE2, OE3 y OE4. La línea base de campo '
    '(OE1) y la validación con usuarios (OE5) no se ejecutaron, porque no se formalizó la participación de una empresa '
    'transportadora ni de conductores en la ruta piloto. Por eso el documento no reporta mediciones de tiempo de espera, de '
    'incertidumbre percibida ni del error del tiempo estimado de llegada (ETA), y no declara aprobaciones ni acuerdos que no '
    'existen. La Sección 7 detalla qué se cumplió, qué no y por qué.')])

# ---------------------------------------------------------------- 2. Resumen
set_text(find('El transporte público colectivo urbano de Cúcuta (Colombia)', 'Resumen'),
    'El transporte público colectivo urbano de Cúcuta (Colombia) opera sin un canal digital que informe la posición de las '
    'busetas, de modo que el usuario espera sin saber cuándo llegará el siguiente vehículo. Este trabajo desarrolló Buseta Ya, '
    'una aplicación móvil multiplataforma en la que el teléfono del propio conductor transmite su posición y el pasajero '
    'consulta en un mapa las busetas activas de una línea y el tiempo estimado de llegada (ETA) a cada paradero, sin hardware '
    'en los vehículos. La aplicación usa React Native (Expo) y TypeScript, Firebase Realtime Database y MapLibre con '
    'OpenStreetMap; el ETA es la distancia restante a lo largo de la ruta dividida por la velocidad efectiva y se suprime '
    'cuando la última posición supera los 30 s. El trabajo siguió un ciclo ágil (Scrum y Kanban) con incrementos verificados '
    'en teléfonos Android. Se entrega la versión 1.0.0 con tres perfiles —pasajero, conductor y administrador—, transmisión '
    'en segundo plano cada 8 s, ETA por paradero, editor de líneas, reglas de acceso que exigen el consentimiento del '
    'conductor, funcionamiento parcial sin conexión y un modo simulado con cuatro líneas del área metropolitana; 160 pruebas '
    'unitarias y 18 pruebas de las reglas de la base de datos se aprobaron sin fallos. La línea base y la validación con '
    'usuarios, previstas en un diseño preexperimental de antes y después, no se ejecutaron porque no se formalizó la '
    'participación de un operador de la ruta piloto; por eso no se reportan efectos sobre el tiempo de espera ni sobre la '
    'incertidumbre percibida, y su medición queda como la principal recomendación de trabajo futuro.')

# ---------------------------------------------------------------- 3. Introducción
h3 = find('3. PROBLEMA Y JUSTIFICACIÓN', 'Heading 1')
set_text(h3, '3. INTRODUCCIÓN, PROBLEMA Y JUSTIFICACIÓN')
set_text(find('3.1 Planteamiento del problema', 'Heading 2'), '3.2 Planteamiento del problema')
set_text(find('3.2 Justificación', 'Heading 2'), '3.3 Justificación')
anchor = h3._p
# the heading may be followed by a bookmarkEnd/bookmarkStart pair; insert right after the heading paragraph
insert_after(anchor, [
    new_p(TPL_H2, '3.1 Introducción'),
    new_p(TPL_BODY,
        'La información en tiempo real sobre la posición de los vehículos es un servicio básico del transporte público en '
        'muchas ciudades: permite al usuario decidir cuándo salir hacia el paradero, qué ruta tomar y cuánto esperará. En '
        'Cúcuta, el colectivo urbano de busetas, principal medio de movilidad formal de la ciudad, no cuenta con ese servicio, '
        'y las soluciones regionales documentadas dependen de instalar hardware en cada vehículo.'),
    new_p(TPL_BODY,
        'Este trabajo aborda ese vacío con una aplicación móvil que usa el teléfono del conductor como emisor de posición y '
        'calcula, para cada paradero, el tiempo estimado de llegada de la buseta más cercana. El proyecto se planteó en cinco '
        'objetivos encadenados: caracterizar la espera en una ruta piloto, definir los requisitos, diseñar la arquitectura, '
        'implementar la aplicación y evaluar su efecto en los usuarios.'),
    new_p(TPL_BODY,
        'El resultado principal es la aplicación Buseta Ya, versión 1.0.0, implementada, cubierta por pruebas automatizadas y '
        'verificada en teléfonos Android. Las mediciones de campo previstas no pudieron realizarse porque no se formalizó la '
        'participación de un operador de transporte. El documento distingue lo que se logró y verificó de lo que quedó '
        'pendiente, y propone cómo completarlo.'),
])

# ---------------------------------------------------------------- 6. Metodología
h6 = find('6. TAREAS Y CRONOGRAMA', 'Heading 1')
set_text(h6, '6. METODOLOGÍA, PLANIFICACIÓN Y DESARROLLO')
for old, new in [('6.4 Dependencias, ruta crítica y holguras', '6.5 Dependencias, ruta crítica y holguras'),
                 ('6.3 Hitos', '6.4 Hitos'), ('6.2 Cronograma', '6.3 Cronograma'),
                 ('6.1 Resumen de actividades', '6.2 Resumen de actividades planificadas')]:
    set_text(find(old, 'Heading 2'), new)
insert_after(h6._p, [
    new_p(TPL_H2, '6.1 Enfoque de investigación y metodología de software'),
    new_p(TPL_BODY,
        'El trabajo combina un proyecto de desarrollo tecnológico con un componente de investigación aplicada de enfoque '
        'cuantitativo. El diseño de evaluación previsto es preexperimental, de un solo grupo con medición antes y después: '
        'los mismos participantes se miden sin la aplicación (línea base) y con ella, en tiempo de espera en minutos, '
        'incertidumbre percibida en escala ordinal de 1 a 5 y error absoluto del ETA. La muestra es por conveniencia y el '
        'análisis es descriptivo, por lo que los resultados no se generalizarían a la red urbana (Anexo A, secciones A.5 y A.6).',
        bold_lead='Enfoque de investigación.'),
    new_p(TPL_BODY,
        'Se adoptó un ciclo de vida ágil con hitos fijos que combina Scrum —sprints semanales, revisión con el director e '
        'incrementos funcionales— y Kanban —tablero con límite de trabajo en curso— [16, 17, 18]. Se descartó el modelo en '
        'cascada porque exige requisitos estables desde el inicio y descubre los errores tarde [5, 19, 20]. Cada incremento se '
        'integró en la rama principal del repositorio como un cambio pequeño con mensaje convencional, pruebas automatizadas y '
        'verificación en un teléfono Android. El Anexo A detalla los roles, el ciclo, la arquitectura y las definiciones '
        'operativas.', bold_lead='Metodología de software.'),
    new_p(TPL_BODY,
        'Las secciones 6.2 a 6.5 conservan la planificación del anteproyecto: actividades, cronograma, hitos y ruta crítica. '
        'La Sección 6.6 describe lo que efectivamente se desarrolló para cada objetivo específico.'),
])

h7 = find('7. RESULTADOS Y BENEFICIARIOS ESPERADOS', 'Heading 1')
dev = [
    new_p(TPL_H2, '6.6 Desarrollo por objetivo específico'),
    new_p(TPL_BODY,
        'Se definieron los instrumentos de la línea base —observación cronometrada en el paradero y entrevista— (Anexo A.6), '
        'y la aplicación incorporó una herramienta de medición anónima de la espera con exportación a CSV. La observación en '
        'campo no se realizó: sin un operador ni una ruta piloto acordados no era posible fijar los paraderos ni repetir '
        'después la medición con los mismos participantes y la aplicación en servicio. En su lugar, los recorridos y las '
        'paradas de las líneas del prototipo se trazaron a partir de información pública de la empresa Corta Distancia '
        '(Villa del Rosario) y se declararon aproximados.', bold_lead='OE1. Caracterización de la espera.'),
    new_p(TPL_BODY,
        'A partir del planteamiento del problema, de los antecedentes y del análisis del equipo —no de la línea base, que no '
        'se obtuvo— se definieron los requisitos y siete historias de usuario con criterio de aceptación verificable '
        '(Tabla B.1). Los requisitos no funcionales fijaron los umbrales de la evaluación: transmisión cada 10 s o menos, '
        'demora de 15 s o menos en el mapa del pasajero y error medio del ETA de 3 min o menos. Durante el desarrollo se '
        'agregaron el perfil de administrador para mantener el catálogo de líneas y paraderos, el aviso de funcionamiento sin '
        'conexión, el paradero favorito, el modo de solo mapa y la revisión de accesibilidad.',
        bold_lead='OE2. Requisitos e historias de usuario.'),
    new_p(TPL_BODY,
        'Se diseñó una arquitectura cliente-servidor sin servidor propio (Figura A.1): el teléfono del conductor publica su '
        'posición en Firebase Realtime Database y el del pasajero se suscribe a los cambios. El modelo de datos organiza la '
        'información en los nodos rutas, paradas, vehiculos_activos, usuarios, admins y metricas, con reglas de acceso que '
        'validan cada campo y que solo permiten publicar una posición al conductor que aceptó el aviso de tratamiento de datos. '
        'El código separa la lógica de dominio —cálculo del ETA, geometría y editor de líneas— en funciones puras, y abstrae el '
        'acceso a datos en un repositorio con dos implementaciones: Firebase y un simulador local. Las interfaces usan un '
        'sistema visual inspirado en los letreros pintados de las busetas, con alto contraste y etiquetas de accesibilidad. El '
        'manual técnico documenta los diagramas de componentes, de despliegue y de datos. No se dispone de un registro formal de '
        'la prueba de concepto de 15 min con la pantalla bloqueada.',
        bold_lead='OE3. Arquitectura, modelo de datos y prototipos.'),
    new_p(TPL_BODY,
        'La aplicación se implementó en incrementos entre el 10 y el 22 de noviembre de 2026, con 23 cambios integrados en la '
        'rama principal. El módulo del conductor solicita la posición cada 8 s mediante una tarea en segundo plano con servicio '
        'en primer plano, suaviza la velocidad y publica la posición con un tiempo límite de 8 s, registrando cada envío en una '
        'base SQLite local. El módulo del pasajero muestra el trazado, las paradas, las busetas en servicio y el ETA por '
        'paradero, con cuatro estados: en servicio, desactualizado, sin unidades y sin conexión. El ETA proyecta el vehículo y '
        'cada parada sobre la polilínea y divide la distancia restante entre la velocidad efectiva, con un respaldo de '
        '5,5 m/s; se suprime cuando la última posición supera los 30 s, y con varias busetas cada parada toma la más cercana '
        'que aún no la ha pasado. El administrador, con acceso por correo y contraseña, crea, edita, desactiva y reactiva '
        'líneas, ajusta los trazados a las calles con OSRM y regenera el sentido de vuelta. El modo simulado, identificado en '
        'pantalla, recorre cuatro líneas del área metropolitana —Directo Cúcuta, Campo Verde, Natura y Ruta 1 Claret–Campus— '
        'con 57 paradas. El instalable de Android se firma con una clave propia del proyecto.',
        bold_lead='OE4. Implementación.'),
    new_p(TPL_BODY,
        'La aplicación incluye los instrumentos de la evaluación: registro anónimo de la espera, registro de la latencia entre '
        'la emisión y la visualización de una posición y registro de pruebas del ETA contra la llegada real, todos exportables '
        'en CSV. La evaluación con usuarios no se ejecutó por la misma causa que la línea base: sin conductores participantes en '
        'una ruta real no hay busetas que rastrear, y el modo simulado no es válido para medir el efecto. La evaluación '
        'realizada se limitó a la verificación técnica del software (Sección 7.2).',
        bold_lead='OE5. Evaluación con usuarios.'),
]
insert_before(h7._p, dev)

# ---------------------------------------------------------------- 7. Resultados
set_text(h7, '7. RESULTADOS Y EVIDENCIAS DE CUMPLIMIENTO')
set_text(find('7.1 Productos esperados', 'Heading 2'), '7.1 Productos y criterios de aceptación')
h72 = find('7.2 Resultados esperados en la espera y en la incertidumbre', 'Heading 2')
set_text(h72, '7.2 Evidencias de cumplimiento por objetivo')
remove_following_body(h72)
t72 = new_table(TPL_TBL4, [
    ['OE', 'Estado', 'Evidencia', 'Dónde verificarla'],
    ['OE1', 'No cumplido', 'Instrumentos definidos y herramienta de medición de la espera implementada; sin observaciones de campo ni entrevistas', 'Anexo A.6; pantalla «Tiempo estimado» de la aplicación'],
    ['OE2', 'Cumplido parcialmente', 'Historias HU-01 a HU-07 con criterio verificable y requisitos agregados durante el desarrollo; sin trazabilidad a una línea base', 'Anexo B.1; manual técnico, sección Diseño'],
    ['OE3', 'Cumplido parcialmente', 'Arquitectura, modelo de datos con diccionario, reglas de acceso probadas e interfaces implementadas; sin registro de la prueba de concepto de 15 min', 'Manual técnico, secciones Arquitectura y Base de datos; carpeta 03_Script_BD'],
    ['OE4', 'Cumplido en el software; umbrales de campo sin medir', 'Versión 1.0.0 con los tres perfiles, transmisión solicitada cada 8 s, ETA por paradero, modo simulado identificado y pruebas aprobadas (Tabla 7.3)', 'Repositorio, etiqueta v1.0.0; instalable en 02_Desplegable'],
    ['OE5', 'No cumplido', 'Instrumentos de medición implementados; sin participantes ni mediciones', 'Sección 7.4'],
], ratios=[0.08, 0.17, 0.45, 0.30])
t73 = new_table(TPL_TBL3, [
    ['Verificación', 'Alcance', 'Resultado'],
    ['Pruebas unitarias (vitest)', 'ETA, geometría, turnos, catálogo de rutas, roles, editor de líneas, métricas de campo, funcionamiento sin conexión, accesibilidad y firma del instalable', '23 archivos, 160 pruebas aprobadas, 0 fallidas'],
    ['Reglas de la base de datos (emulador de Firebase)', 'Lectura y escritura por nodo, consentimiento del conductor y permisos de administrador', '18 pruebas aprobadas, 0 fallidas; al debilitar a propósito la regla de rutas, 4 pruebas fallan'],
    ['Verificación de tipos (TypeScript)', 'Todo el código fuente', 'Sin errores'],
    ['Verificación en teléfono Android', 'Aviso sin conexión, panel del conductor sin red, paradero favorito, modo de solo mapa, etiquetas de accesibilidad y firma del instalable', 'Comportamiento esperado observado'],
], ratios=[0.25, 0.45, 0.30])
insert_after(h72._p, [
    new_p(TPL_BODY,
        'La Tabla 7.2 resume el estado de cada objetivo específico con su evidencia, y la Tabla 7.3, las verificaciones del '
        'software ejecutadas el 8 de diciembre de 2026 sobre la versión 1.0.0.'),
    new_p(TPL_CAP, 'Tabla 7.2. Estado de cumplimiento y evidencia por objetivo específico.'),
    t72,
    new_p(TPL_CAP, 'Tabla 7.3. Resultados de las verificaciones del software.'),
    t73,
    new_p(TPL_BODY,
        'Los umbrales de campo de OE4 —transmisión cada 10 s o menos durante 30 min con la pantalla bloqueada, demora de 15 s o '
        'menos y error medio del ETA de 3 min o menos— no se midieron en una ruta real. El intervalo de solicitud de 8 s deja '
        'margen frente a la meta de 10 s, pero el cumplimiento en campo depende de la señal móvil y de las políticas de batería '
        'del teléfono, que solo una prueba continua puede confirmar.'),
])

hb = find('7.3 Beneficiarios', 'Heading 2')
remove_following_body(hb)
insert_after(hb._p, [new_p(TPL_BODY,
    'Con la aplicación desplegada en una ruta real, los beneficiarios directos serían los usuarios del transporte colectivo, '
    'en particular estudiantes, trabajadores de estratos bajos y personas que se movilizan por primera vez en la ciudad, que '
    'contarían con información de ubicación y de tiempo de llegada antes de salir. Los beneficiarios secundarios serían los '
    'conductores y la empresa transportadora, que ganan visibilidad digital durante el turno sin adquirir equipos. El '
    'beneficio ya obtenido es para el programa y la universidad: un producto de software documentado, probado y de código '
    'abierto, con un modelo de geolocalización en vivo replicable en otras rutas fijas del colectivo convencional de '
    'ciudades intermedias sin sistema de transporte masivo.')])

h74 = find('7.4 Estado del prototipo y evidencia pendiente', 'Heading 2')
set_text(h74, '7.4 Resultados no obtenidos y sus causas')
remove_following_body(h74)
insert_after(h74._p, [
    new_p(TPL_BODY,
        'No se obtuvieron los resultados que dependían del trabajo de campo: la línea base de tiempos de espera (E1), la '
        'medición de la latencia y del error del ETA en una ruta real y la validación con al menos 20 participantes (E5). Por '
        'tanto, la hipótesis de que la aplicación reduce el tiempo de espera y la incertidumbre percibida no se contrastó, y '
        'este trabajo no afirma ese efecto.'),
    new_p(TPL_BODY,
        'La causa común es que no se formalizó la participación de una empresa transportadora ni de conductores de la ruta '
        'piloto, supuesto declarado en la Sección 5.3 y riesgo identificado en el Anexo D. Sin vehículos reales transmitiendo no '
        'es posible medir la espera con la aplicación, y el modo simulado, aunque demuestra el flujo completo, se excluye de '
        'cualquier medición. Los trazados y las paradas, tomados de fuentes públicas, tampoco fueron validados por el operador. '
        'La Tabla B.2 del Anexo B detalla la evidencia de campo que falta por componente.'),
])

# ---------------------------------------------------------------- 8. Conclusiones, 9. Referencias
href = find('8. REFERENCIAS', 'Heading 1')
set_text(href, '9. REFERENCIAS')
conclusions = [
    'Es técnicamente viable informar la posición de las busetas del colectivo urbano y el tiempo estimado de llegada usando '
    'solo el teléfono del conductor y servicios gratuitos, sin instalar hardware en los vehículos: la versión 1.0.0 de '
    'Buseta Ya transmite la posición en segundo plano, la muestra al pasajero en tiempo real y calcula el ETA por paradero.',
    'El cálculo del ETA sobre la distancia a lo largo del trazado, con supresión de la estimación cuando la posición deja de '
    'ser reciente, es simple, explicable y verificable con pruebas automáticas. Su exactitud real, sin embargo, solo puede '
    'establecerse con mediciones en una ruta en operación.',
    'Las reglas de acceso de la base de datos permiten aplicar en el servidor las decisiones de privacidad del diseño —en '
    'particular, que ningún conductor publique su posición sin haber aceptado el aviso de tratamiento de datos— y probarlas '
    'de forma automática en un emulador.',
    'El objetivo general se cumplió en su componente de desarrollo, pero no en el de evaluación: sin la línea base ni la '
    'validación con usuarios no es posible afirmar que la aplicación reduce el tiempo de espera o la incertidumbre '
    'percibida. La dependencia de un operador externo, declarada como supuesto, resultó ser el factor crítico del proyecto.',
    'El ciclo ágil con incrementos pequeños, pruebas automatizadas y verificación en dispositivos reales permitió incorporar '
    'requisitos surgidos durante el desarrollo —el perfil de administrador, el funcionamiento sin conexión y la '
    'accesibilidad— sin perder estabilidad.',
]
recommendations = [
    'Formalizar, antes de un nuevo ciclo, un acuerdo con una empresa transportadora y al menos un conductor, y ejecutar la '
    'línea base y la validación con los instrumentos ya implementados en la aplicación.',
    'Medir en una ruta real la transmisión continua de 30 min con la pantalla bloqueada, la demora entre emisión y '
    'visualización y el error del ETA con al menos 20 llegadas, usando los registros exportables de la aplicación.',
    'Validar con el operador los trazados y las paradas, y extender el editor de líneas para admitir un sentido de vuelta '
    'con recorrido propio.',
    'Enviar las métricas de campo a la nube, con consentimiento, para no depender de la exportación manual desde cada teléfono.',
    'Agregar integración continua que ejecute las pruebas existentes en cada cambio y, si el piloto lo justifica, '
    'notificaciones cuando la buseta se acerque al paradero favorito y la publicación en la tienda de aplicaciones.',
]
insert_before(href._p,
    [new_p(TPL_H1, '8. CONCLUSIONES Y RECOMENDACIONES'), new_p(TPL_H2, '8.1 Conclusiones')]
    + [new_p(TPL_BODY, t) for t in conclusions]
    + [new_p(TPL_H2, '8.2 Recomendaciones')]
    + [new_p(TPL_BODY, t) for t in recommendations])
# keep the page break that heading 1 may carry: copy pageBreakBefore from the template automatically (deepcopy)

# ---------------------------------------------------------------- 5.3 tense, F.2 AI disclosure
f2 = find('Los autores redactaron el documento a partir de su anteproyecto.')
set_text(f2,
    'Los autores redactaron el documento a partir de su anteproyecto. Como apoyo, consultaron a Claude (Anthropic) para '
    'revisar la organización del texto, considerar alternativas de expresión, apoyar la búsqueda y la síntesis de '
    'bibliografía, revisar el documento frente a las observaciones de una evaluación previa del anteproyecto y preparar los '
    'manuales y esta versión final. En la implementación del software se usaron asistentes de programación (Codex de OpenAI '
    'y OpenCode) bajo la dirección de los autores, que definieron cada tarea, revisaron cada cambio, ejecutaron las pruebas '
    'y verificaron el resultado en el teléfono. Las decisiones y la responsabilidad por el contenido, el código, las cifras '
    'y las citas corresponden a los autores. No se usó inteligencia artificial para generar datos de campo ni resultados '
    'experimentales, y las atribuciones a las fuentes se contrastaron con las versiones consultadas de cada documento citado.')

# ---------------------------------------------------------------- Tabla 1.1 "Fecha de radicación"
# ---------------------------------------------------------------- Rebuild TOC and lists as real fields

def field_paragraph(instr, style_tpl):
    p = copy.deepcopy(style_tpl)
    for child in list(p):
        if child.tag != qn('w:pPr'):
            p.remove(child)
    def run(*children):
        r = OxmlElement('w:r')
        for c in children:
            r.append(c)
        p.append(r)
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin'); run(b)
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = f' {instr} '; run(it)
    s = OxmlElement('w:fldChar'); s.set(qn('w:fldCharType'), 'separate'); run(s)
    t = OxmlElement('w:t'); t.text = 'Actualice el índice (F9).'; run(t)
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end'); run(e)
    return p


def replace_block(title, style, instr):
    head = find(title, 'TituloPreliminar')
    items = []
    el = head._p.getnext()
    while el is not None and el.tag == qn('w:p') and Paragraph(el, d).style.name in style:
        items.append(el); el = el.getnext()
    tpl = items[0]
    fp = field_paragraph(instr, tpl)
    for it in items:
        sect = it.find(qn('w:pPr') + '/' + qn('w:sectPr'))
        if sect is not None:
            ppr = fp.find(qn('w:pPr'))
            old_sect = ppr.find(qn('w:sectPr'))
            if old_sect is not None:
                ppr.remove(old_sect)
            ppr.append(sect)
    head._p.addnext(fp)
    for it in items:
        body.remove(it)


replace_block('TABLA DE CONTENIDO', ('TOC1', 'TOC2'), 'TOC \\o "1-2" \\h \\z \\u')
replace_block('LISTA DE TABLAS', ('ListaPreliminar',), 'TOC \\h \\z \\t "TablaTitulo,1"')
replace_block('LISTA DE FIGURAS', ('ListaPreliminar',), 'TOC \\h \\z \\t "FiguraTitulo,1"')

d.save(DST)
print('saved', DST)
