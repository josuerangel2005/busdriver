# Rastreo Cúcuta

App móvil de rastreo de transporte público para Cúcuta. Una sola app Expo con
selección de rol:

- **Conductor**: acepta el aviso de tratamiento de datos, inicia/termina turno y
  transmite su ubicación en segundo plano.
- **Pasajero**: ve la ruta piloto, las paradas, los vehículos en servicio y el
  tiempo estimado de llegada (ETA) por parada.

Stack: Expo SDK 58 + TypeScript + expo-router, MapLibre + OpenStreetMap,
Firebase (Auth anónima + Realtime Database), expo-location + expo-task-manager,
@turf/* para geometría, zustand, expo-sqlite para métricas locales.

## Requisitos

- Node 20+ y npm.
- Un development build de la app (**Expo Go no sirve**): la ubicación en
  segundo plano requiere módulos nativos.
- Opcional: proyecto Firebase si vas a usar datos reales.

## Puesta en marcha (modo simulado)

El modo simulado no necesita Firebase: tres busetas recorren la ruta piloto cada
3 segundos. La buseta `demo-buseta-3` pierde la señal 45 s cada 3 min para que se
vea el estado **desactualizado** durante más tiempo que el umbral de 30 s. En
este modo, el conductor **no** usa el GPS del teléfono: al iniciar el turno la
buseta se mueve sola por la ruta. Con el modo simulado activo (cualquier valor
distinto de `false` en `EXPO_PUBLIC_USE_MOCK`) los plugins de React Native
Firebase se omiten automáticamente en la configuración de Expo, por lo que **no
necesitas `google-services.json` ni `GoogleService-Info.plist`** para compilar.

```bash
npm install
cp env.example .env      # EXPO_PUBLIC_USE_MOCK=true
npx expo run:android     # o npx expo run:ios
```

Para generar el build nativo en la nube:

```bash
npx eas build --profile development --platform android
```

La compilación `development` abre el selector de servidores de Expo y necesita
Metro en el PC. Para instalar un APK que abra sin el PC, usa el perfil
`standalone` (incluye el JavaScript en el APK):

```bash
npx eas-cli login
npx eas-cli build --profile standalone --platform android
```

El icono de chiva y la pantalla nativa de inicio se incorporan al APK al
compilar; una actualización de JavaScript no cambia el icono de un APK ya
instalado. Tras instalar el nuevo APK, el bus se anima mientras la app termina
de preparar fuentes y sesión.

### Recorridos de los letreros

El panel del conductor muestra los textos de los tres letreros aportados como
referencia. Sus nombres y destinos no representan por sí solos una calle ni una
línea GPS. En Firebase, una ruta se habilita para rastreo cuando existe en
`rutas/{id}` con `verificada: true`, `nombre`, `polyline` ordenada (al menos dos
puntos `{latitude, longitude}` válidos) y, opcionalmente, `calles` como lista de
calles verificadas en orden. Las paradas correspondientes van en `paradas` con
`ruta_id` igual al ID de la ruta. El pasajero puede elegir cualquier ruta
habilitada y el mapa y ETA usan su trazado. La ruta piloto incluida en
`firebase/seed.json` es solo una demostración y carece de `verificada: true`.

### Versión de Kotlin en Android

El build de Android fija `android.kotlinVersion` en `2.3.21` dentro del plugin
`expo-build-properties` de `app.json`. Firebase Auth 25 se compila con Kotlin 2.4,
cuya metadata rechaza el compilador por defecto de Expo (2.2), y el
`pika-compiler` de Expo todavía no tiene una versión 2.4.21. Puedes quitar ese
pin cuando el Kotlin por defecto de Expo lea metadata 2.4.

## Puesta en marcha con Firebase

1. Crea un proyecto en la consola de Firebase.
2. Habilita **Authentication → Anónimo**.
3. Crea una **Realtime Database** y publica las reglas de
   `firebase/database.rules.json`.
4. Importa `firebase/seed.json` en la Realtime Database (consola → menú ⋮ →
   Importar JSON).
5. Descarga `google-services.json` (Android) y `GoogleService-Info.plist`
   (iOS) en la raíz del proyecto.
6. En `.env` coloca `EXPO_PUBLIC_USE_MOCK=false`.
7. Vuelve a compilar el development build.

Para los builds de EAS también debes definir `EXPO_PUBLIC_USE_MOCK=false` en el
entorno de EAS (variables de entorno del proyecto o el bloque `env` de
`eas.json`), porque EAS no sube el archivo `.env`. Sin esa variable el build
usaría el modo simulado y omitiría Firebase.

> `google-services.json` (Android) y `GoogleService-Info.plist` (iOS) deben
> existir en la raíz del proyecto antes de compilar con
> `EXPO_PUBLIC_USE_MOCK=false`; sin ellos el build nativo falla.

## Comandos

| Comando             | Qué hace                                  |
| ------------------- | ----------------------------------------- |
| `npm start`         | Metro + dev client                        |
| `npm run android`   | Compila y ejecuta en Android              |
| `npm run ios`       | Compila y ejecuta en iOS                  |
| `npm test`          | Pruebas unitarias de ETA, geometría, turnos y métricas de campo |
| `npm run typecheck` | Verificación de tipos                     |
| `npm run lint`      | ESLint                                    |

## Estructura

```
src/
  app/                 rutas de expo-router
    (driver)/          consentimiento y turno
    (passenger)/       mapa y detalle de ETA
  components/          Screen, Button, Badge, RouteMap, EtaCard
  constants/           configuración y tema
  data/                ruta y paradas placeholder
  hooks/               suscripción a datos del piloto
  lib/                 geometría, ETA y métricas SQLite
  services/            repositorio (mock y Firebase), tracking
  stores/              zustand (auth, tracking)
  tasks/               tarea de ubicación en segundo plano
tests/                 pruebas unitarias (vitest)
firebase/              reglas y datos semilla
```

## Modelo de datos (Realtime Database)

- `rutas/{rutaId}`: `nombre`, `polyline` (lista de `{latitude, longitude}`).
- `paradas/{paradaId}`: `ruta_id`, `nombre`, `lat`, `lng`, `orden`.
- `vehiculos_activos/{vehiculoId}`: `lat`, `lng`,
  `timestamp_ultima_actualizacion`, `ruta_activa`, `velocidad_actual`,
  `en_servicio`.
- `usuarios/{uid}/consentimiento`: `aceptado`, `version`, `timestamp`.
- `metricas/{metricaId}`: `parada_id`, `inicio`, `fin`, `duracion_ms`.

No se guarda historial de posiciones: la velocidad se calcula en el dispositivo
y se envía como `velocidad_actual`.

## Lógica del ETA

1. Se ajusta (snap) la posición del vehículo y de cada parada a la polilínea de
   la ruta con `@turf/nearest-point-on-line`.
2. La distancia restante se mide **a lo largo de la ruta**, no en línea recta.
3. `ETA = distancia_restante / velocidad`, con velocidad efectiva mínima de
   5.5 m/s cuando el vehículo está detenido.
4. Si la última posición tiene más de 30 s, la parada se marca como
   desactualizada y no se muestra ETA.

## Criterios de aceptación

- **HU-01**: el estado "en servicio" se refleja en la base de datos y en el mapa
  en ≤ 15 s.
- **HU-02**: transmisión cada 10 s con pantalla bloqueada durante 30 minutos.
- **HU-03**: sin consentimiento guardado no se inicia la transmisión.
- **HU-04**: el mapa dibuja la polilínea y todas las paradas.
- **HU-05**: el marcador del vehículo se actualiza en ≤ 15 s.
- **HU-06**: ETA visible por parada, error ≤ 3 min en pruebas y aviso de datos
  desactualizados.
- **HU-07**: registro anónimo de espera (inicio, fin, parada) exportable a CSV.

## Pruebas de campo

La app registra en el dispositivo las mediciones necesarias para demostrar los
criterios de aceptación de las HU-02, HU-05 y HU-06. Todo se guarda en la base
local `metricas.db` y se exporta como CSV desde la propia app.

### Prueba de 30 minutos con pantalla bloqueada (HU-02)

1. En el teléfono del conductor, inicia sesión como conductor y otorga el
   permiso de ubicación "Permitir todo el tiempo".
2. Inicia el turno y bloquea la pantalla.
3. Mantén la prueba durante 30 minutos continuos (puedes moverte por la ruta).
4. Al terminar, desbloquea el teléfono y vuelve al panel del conductor.
5. La tarjeta **Prueba de transmisión** muestra el total de pings, los fallidos,
   la duración, el intervalo máximo y el porcentaje de intervalos ≤ 10 s.
6. Usa **Exportar pings CSV** para guardar la evidencia.

Meta: cada intervalo entre pings exitosos debe ser ≤ 10 s (`PING_TARGET_MS`)
durante al menos 30 minutos continuos.

### Latencia del marcador (HU-05)

Cada vez que el teléfono del pasajero recibe una nueva emisión de posición, la
app registra la diferencia entre `timestamp_ultima_actualizacion` y la hora de
recepción. En la pantalla de ETA, la tarjeta **Pruebas de campo** muestra el
promedio, el máximo y el porcentaje de latencias ≤ 15 s (`LATENCY_TARGET_MS`).
Usa **Exportar latencias CSV** para guardar la evidencia.

> La latencia depende de que ambos teléfonos tengan el reloj sincronizado. Deja
> activada la hora automática por red en los dos dispositivos.

### Error del ETA (HU-06 / HU-07)

1. Selecciona una parada y pulsa **Iniciar medición**; la app guarda el ETA que
   se mostraba en ese momento y el vehículo asociado.
2. Cuando el vehículo llegue de verdad a la parada, pulsa **Finalizar medición**.
3. La app guarda el tiempo real y calcula el error absoluto contra la predicción.

La tarjeta **Pruebas de campo** muestra el promedio, el máximo y el porcentaje de
errores ≤ 3 min (`ETA_ERROR_TARGET_S`). Usa **Exportar pruebas ETA CSV**.

### Contenido de los CSV

| Archivo       | Columnas                                                                   |
| ------------- | -------------------------------------------------------------------------- |
| Pings         | `id`, `vehiculo_id`, `timestamp_gps_iso`, `enviado_en_iso`, `ok`, `error`   |
| Latencias     | `id`, `vehiculo_id`, `timestamp_emision_iso`, `recibido_en_iso`, `latencia_ms` |
| Pruebas ETA   | `id`, `parada_id`, `vehiculo_id`, `inicio_iso`, `llegada_iso`, `eta_predicha_s` |
| Esperas       | `id`, `parada_id`, `inicio_iso`, `fin_iso`, `duracion_ms`                  |

Metas: pings ≤ 10 s, latencia ≤ 15 s, error de ETA ≤ 3 min. El botón
**Borrar registros de prueba** del panel del conductor elimina pings, latencias
y pruebas de ETA de este dispositivo; no borra las mediciones de espera.

## Limitaciones conocidas

- La ruta y las paradas son **placeholder** hasta cargar el trazado real.
- El estilo de mapa por defecto es **OpenFreeMap Liberty** (OpenStreetMap, sin
  API key); puedes cambiarlo con `EXPO_PUBLIC_MAP_STYLE_URL`.
- Las métricas se guardan localmente en SQLite; el CSV se comparte desde el
  dispositivo y no incluye datos personales.
