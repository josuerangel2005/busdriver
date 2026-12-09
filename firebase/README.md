# Base de datos: Firebase Realtime Database

Esta carpeta es el "script de base de datos" de Buseta Ya. La base no es relacional: Realtime Database guarda un único árbol JSON, así que no hay tablas, índices ni procedimientos. En su lugar se entregan la estructura de nodos, las reglas de acceso y los datos iniciales.

| Archivo | Contenido |
|---|---|
| `database.rules.json` | Reglas de acceso y de validación de cada nodo |
| `seed.json` | Datos iniciales: 4 líneas, 8 rutas (ida y vuelta) y 57 paradas |
| `../firebase.json` | Configuración del emulador local (puerto 9400) |
| `../tests/rules/database.rules.test.ts` | 18 pruebas automáticas de las reglas |

## Motor y versión

- Motor: Firebase Realtime Database (Google), base NoSQL administrada con documento JSON y sincronización en tiempo real. Es un servicio administrado, por lo que no tiene un número de versión que instalar.
- Cliente en la app: `@react-native-firebase/database` ^27.1.0.
- Pruebas locales: Firebase Local Emulator Suite (`firebase-tools` ^15.37.0, emulador de base de datos v4.11.2). Requiere Java 21 o posterior.
- Autenticación: Firebase Authentication. Conductores y pasajeros entran de forma anónima; los administradores, con correo y contraseña.

## Estructura de nodos

```text
/
├── admins/{uid}: true
├── rutas/{rutaId}
│   ├── nombre, linea_id, linea_nombre
│   ├── sentido: "ida" | "vuelta"
│   ├── polyline: [{ latitude, longitude }, ...]
│   ├── waypoints: [{ latitude, longitude }, ...]   (opcional)
│   └── activa: boolean                              (opcional)
├── paradas/{paradaId}
│   └── ruta_id, nombre, lat, lng, orden
├── vehiculos_activos/{uid}
│   └── lat, lng, timestamp_ultima_actualizacion, ruta_activa, velocidad_actual, en_servicio
├── usuarios/{uid}/consentimiento
│   └── aceptado, version, timestamp
└── metricas/{id}
    └── id, parada_id, inicio, fin, duracion_ms
```

### Diccionario de datos

| Nodo | Campo | Tipo | Descripción y validación |
|---|---|---|---|
| `admins/{uid}` | (valor) | boolean | `true` si la cuenta con ese uid es administradora. Solo se asigna desde la consola. |
| `rutas/{rutaId}` | `nombre` | string | Nombre visible, de 1 a 120 caracteres. |
| | `linea_id` | string | Identificador de la línea a la que pertenece el sentido. No vacío. |
| | `linea_nombre` | string | Nombre visible de la línea. No vacío. |
| | `sentido` | string | `ida` o `vuelta`. |
| | `polyline` | lista de puntos | Trazado aproximado. Cada punto tiene `latitude` (−90 a 90) y `longitude` (−180 a 180). |
| | `waypoints` | lista de puntos | Puntos marcados por el administrador antes de ajustar a las calles. Opcional. |
| | `activa` | boolean | `false` oculta la línea al pasajero y al conductor sin borrarla. Opcional. |
| | (otros) | — | Se rechazan los campos no listados. |
| `paradas/{paradaId}` | `ruta_id` | string | Id de una ruta existente. |
| | `nombre` | string | Nombre del paradero, de 1 a 80 caracteres. |
| | `lat`, `lng` | number | Coordenadas en rango válido. |
| | `orden` | number | Posición en el recorrido, desde 1. |
| `vehiculos_activos/{uid}` | `lat`, `lng` | number | Última posición GPS del conductor. |
| | `timestamp_ultima_actualizacion` | number | Momento de la lectura, en milisegundos desde 1970 (epoch). |
| | `ruta_activa` | string | Id de la ruta (línea y sentido) que recorre. |
| | `velocidad_actual` | number | Velocidad suavizada en m/s, mayor o igual a 0. |
| | `en_servicio` | boolean | `true` mientras el turno está activo. |
| `usuarios/{uid}/consentimiento` | `aceptado` | boolean | El conductor aceptó el aviso de tratamiento de datos. |
| | `version` | string | Versión del aviso aceptado (`2026-01`). |
| | `timestamp` | number | Fecha de aceptación, en milisegundos. |
| `metricas/{id}` | `parada_id` | string | Parada donde se midió la espera. |
| | `inicio`, `fin` | number | Inicio y fin de la espera, en milisegundos. |
| | `duracion_ms` | number | Duración de la espera. Los registros son anónimos. |

Relaciones: `paradas.ruta_id → rutas`, `vehiculos_activos.ruta_activa → rutas`, y `rutas.linea_id` agrupa los dos sentidos de una línea. Las reglas validan que `ruta_id` exista.

## Reglas de acceso

| Nodo | Lectura | Escritura |
|---|---|---|
| Raíz | Nadie | Nadie |
| `rutas`, `paradas` | Cualquier usuario autenticado | Solo un administrador (`admins/<uid> === true`) que haya entrado con correo y contraseña |
| `vehiculos_activos/{uid}` | Cualquier usuario autenticado | Solo el propio conductor (`auth.uid === uid`), y solo si aceptó el aviso de datos |
| `usuarios/{uid}` | Solo el propio usuario | Solo el propio usuario |
| `metricas` | Nadie | Cualquier usuario autenticado, solo para crear registros nuevos |
| `admins/{uid}` | Solo el propio usuario | Nadie desde la app |

Para probar las reglas en el emulador:

```bash
npm run test:rules
```

## Carga inicial

1. En la consola de Firebase, abre **Realtime Database → Reglas**, pega `database.rules.json` y publica.
2. En **Realtime Database → Datos → menú ⋮ → Importar JSON**, importa `seed.json`.
3. Para crear un administrador:
   - En **Authentication**, crea un usuario con correo y contraseña y copia su uid.
   - En **Datos**, agrega `admins/<uid>: true`.

> Importante: **Importar JSON** en la raíz reemplaza toda la base, incluidos `admins`, `usuarios` y `vehiculos_activos`. Con datos en uso, importa solo los nodos `rutas` y `paradas`: selecciona cada nodo antes de importar, o usa la CLI como se indica abajo.

## Respaldo

Con la consola: **Realtime Database → Datos → menú ⋮ → Exportar JSON**. Se descarga un archivo con todo el árbol.

Con la CLI (`npx firebase login` una sola vez):

```bash
# Respaldo completo con fecha
npx firebase database:get / --project <id-del-proyecto> > respaldo-$(date +%F).json

# Respaldo solo del catálogo
npx firebase database:get /rutas   --project <id-del-proyecto> > rutas.json
npx firebase database:get /paradas --project <id-del-proyecto> > paradas.json
```

En el plan Blaze se pueden activar respaldos diarios automáticos en la consola. El plan gratuito (Spark) no los incluye.

## Restauración

Restaura por nodo para no borrar las cuentas de administrador ni los consentimientos:

```bash
npx firebase database:set /rutas   rutas.json   --project <id-del-proyecto>
npx firebase database:set /paradas paradas.json --project <id-del-proyecto>
```

La restauración completa (`database:set / respaldo.json`) reemplaza todo el árbol. Úsala solo con todos los turnos finalizados. Después verifica que `admins/<uid>` siga presente.

## Datos de prueba

`seed.json` contiene solo el catálogo de rutas y paradas. Los trazados son aproximados y se derivaron de fuentes públicas: no los ha validado el operador y no contienen información personal. Los vehículos, los consentimientos y las métricas se generan al usar la app. En el modo simulado (`EXPO_PUBLIC_USE_MOCK=true`) la app usa el catálogo incluido en `src/data/seed.ts` y no se conecta a Firebase.
