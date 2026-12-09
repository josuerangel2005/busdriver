---
title: "Buseta Ya — Manual técnico"
subtitle: "Aplicación móvil para el rastreo en tiempo real de rutas y tiempos de llegada del transporte público urbano en Cúcuta"
author:
  - Yenderson Josué Rangel Martínez
  - Kevin Sebastian Medina Nava
date: "Diciembre de 2026 · Versión 1.0.0"
lang: es-CO
---

# Introducción

## Propósito

Este manual describe cómo está construida la aplicación Buseta Ya y cómo instalarla, ejecutarla, probarla y mantenerla. Está dirigido al director, a los jurados y a cualquier desarrollador que deba continuar el proyecto.

## Alcance

Buseta Ya es una sola aplicación móvil con tres perfiles:

- **Conductor**: acepta el aviso de tratamiento de datos, elige línea y sentido, inicia y finaliza el turno y transmite su posición GPS en segundo plano.
- **Pasajero**: elige línea y sentido y ve en un mapa el trazado aproximado, las paradas, las busetas en servicio y el tiempo estimado de llegada (ETA) a cada parada.
- **Administrador**: crea, edita, activa y desactiva líneas y paraderos.

La aplicación funciona en dos modos:

- **Modo Firebase**: datos reales en Firebase Realtime Database.
- **Modo simulado**: busetas simuladas en el dispositivo, sin servicios externos. Sirve para demostraciones.

Quedan fuera del alcance los pagos, la publicación en tiendas, la integración con sistemas oficiales de tránsito y las notificaciones automáticas.

## Versión

| Elemento | Valor |
|---|---|
| Versión de la aplicación | 1.0.0 (`app.json`, `package.json`) |
| Identificador Android | `com.proyectointegrador.rastreocucuta` |
| Repositorio | <https://github.com/josuerangel2005/busdriver> |
| Licencia | MIT (`LICENSE`); dependencias en `THIRD_PARTY_LICENSES.md` |

# Requisitos

## Hardware

- **Desarrollo**: computador con 8 GB de RAM o más y unos 10 GB libres para Android SDK, Gradle y `node_modules`.
- **Ejecución**: teléfono Android con GPS y datos móviles. El conductor necesita poder conceder el permiso de ubicación «Permitir todo el tiempo». Las pruebas del proyecto se hicieron en dos teléfonos Android, un Motorola y un ZTE.

## Software

| Componente | Versión |
|---|---|
| Sistema operativo de desarrollo | Linux, macOS o Windows |
| Node.js y npm | Node 20 o posterior |
| Java (JDK) | 21 o posterior; lo necesitan Gradle y el emulador de Firebase |
| Android SDK | Plataforma y build-tools que exige Expo SDK 58 |
| Lenguaje | TypeScript ~6.0.3 |
| Framework | Expo SDK ~58.0.23, React Native 0.88.1, React 19.3.0 |
| Navegación | expo-router ~58.0.30 |
| Mapa | @maplibre/maplibre-react-native ^11.5.1 |
| Backend | @react-native-firebase/app, auth y database ^27.1.0 |
| Ubicación | expo-location ~58.0.20, expo-task-manager ~58.0.13 |
| Estado | zustand ^5.1.0 |
| Geometría | @turf/* ^7.4.0 |
| Almacenamiento local | expo-sqlite ~58.0.15, @react-native-async-storage/async-storage 2.2.0 |
| Pruebas | vitest ^5.1.0, firebase-tools ^15.37.0, @firebase/rules-unit-testing ^6.0.0 |

La lista completa, con sus licencias, está en `package.json` y `THIRD_PARTY_LICENSES.md`.

# Arquitectura

## Diagrama de componentes

![Diagrama de componentes de Buseta Ya](diagramas/componentes.png)

La aplicación se organiza en capas:

1. **Pantallas** (`src/app`, expo-router): una carpeta por perfil, `(passenger)`, `(driver)` y `admin`, más la selección de rol (`index.tsx`).
2. **Estado** (`src/stores`, zustand):
   - `auth`: uid, rol y verificación de administrador.
   - `connection`: en línea o sin conexión, con un margen de 3 s antes de cambiar de estado.
   - `routeCatalog`: catálogo de líneas.
   - `tracking`: estado del turno.
3. **Lógica de dominio** (`src/lib`): funciones puras y probadas.
   - `eta.ts`: tiempo estimado.
   - `geo.ts`: geometría.
   - `adminLine.ts`: editor de líneas.
   - `metrics.ts` y `fieldLog.ts`: métricas de campo.
   - `offlinePresentation.ts`: mensajes sin conexión.
4. **Repositorio** (`src/services/repository.ts`): una interfaz con dos implementaciones, `firebaseRepository` y `mockRepository`. La variable `EXPO_PUBLIC_USE_MOCK` elige cuál se usa.
5. **Tarea en segundo plano** (`src/tasks/backgroundLocation.ts`): recibe las lecturas del GPS aunque la pantalla esté bloqueada y publica la posición.

## Diagrama de despliegue

![Diagrama de despliegue](diagramas/despliegue.png)

No hay un servidor propio. Los tres perfiles usan el mismo APK y se comunican a través de Firebase, que se encarga de la autenticación, la base de datos en tiempo real y las reglas de seguridad. El mapa descarga el estilo y las teselas de OpenFreeMap, construidas con datos de OpenStreetMap. El editor del administrador consulta el servidor público de OSRM para ajustar los trazados a las calles.

## Justificación de las tecnologías

| Tecnología | Motivo |
|---|---|
| React Native con Expo y TypeScript | Un solo código para Android e iOS. Tipado estático. Expo ofrece módulos nativos de ubicación en segundo plano sin escribir código Java o Swift. |
| Firebase Realtime Database | Sincronización en tiempo real por suscripción sin servidor propio. El plan gratuito alcanza para un piloto. Las reglas declarativas protegen cada nodo. |
| Firebase Authentication | Acceso anónimo sin registro para conductores y pasajeros, y correo y contraseña para administradores. |
| MapLibre con OpenStreetMap | Mapas vectoriales libres sin clave de API ni costo por carga. |
| Turf | Operaciones geométricas probadas: punto más cercano sobre una línea y distancia a lo largo del trazado. |
| zustand | Estado global simple y con poco código repetitivo. |
| SQLite local | Registro de pings, latencias, pruebas de ETA y esperas, aun sin conexión. |
| vitest | Pruebas unitarias rápidas de la lógica pura. Junto con el emulador de Firebase, también prueba las reglas. |

# Diseño

## Historias de usuario

| ID | Historia | Criterio de aceptación |
|---|---|---|
| HU-01 | Como conductor, quiero iniciar y finalizar mi turno para que los pasajeros me vean solo cuando estoy en servicio | El estado «en servicio» se refleja en el mapa en 15 s o menos |
| HU-02 | Como conductor, quiero que la aplicación transmita mi posición en segundo plano para no manipular el teléfono mientras conduzco | Transmisión cada 10 s o menos con la pantalla bloqueada durante 30 min |
| HU-03 | Como conductor, quiero aceptar el aviso de tratamiento de datos antes de transmitir para saber cómo se usa mi ubicación | No se transmite posición sin una aceptación registrada |
| HU-04 | Como pasajero, quiero ver la ruta piloto y sus paradas para saber qué buseta me sirve | Se muestran la ruta y todas sus paradas |
| HU-05 | Como pasajero, quiero ver las busetas activas en tiempo real para saber si ya pasó o si viene en camino | Posición actualizada en 15 s o menos respecto de lo transmitido |
| HU-06 | Como pasajero, quiero ver el tiempo estimado de llegada a mi paradero para decidir cuándo salir | ETA visible por paradero; error medio de 3 min o menos en campo |
| HU-07 | Como equipo, quiero registrar de forma anónima el tiempo de espera de cada prueba para medir la hipótesis | Registro exportable por sesión, sin datos de identificación |
| HU-08 | Como administrador, quiero crear, editar y desactivar líneas y paraderos para mantener el catálogo actualizado. Esta historia se agregó durante el desarrollo | Los cambios se reflejan para pasajeros y conductores sin publicar una nueva versión de la app |

## Flujo de una posición, del conductor al pasajero

![Secuencia de transmisión y cálculo del ETA](diagramas/flujo.png)

El ETA se calcula en `src/lib/eta.ts`:

1. **Proyección**: el vehículo y cada parada se proyectan sobre la polilínea de la ruta con `nearestPointOnLine`. Así se obtiene su distancia a lo largo del recorrido.
2. **Distancia restante**: es la distancia de la parada menos la del vehículo, en metros, y nunca menor que cero. Si el vehículo ya superó la parada por más de 20 m, la parada se marca como **pasada**.
3. **Velocidad efectiva**: se usa la velocidad reportada cuando es mayor que 1 m/s. Si no, se usa el valor de respaldo de 5,5 m/s (unos 20 km/h).
4. **ETA**: es la distancia restante dividida entre la velocidad efectiva.
5. **Datos desactualizados**: si la última posición tiene más de 30 s, no se muestra ETA y la buseta aparece como «Desactualizado».
6. **Varias busetas en la misma ruta**: se toma, para cada parada, la buseta con datos vigentes que aún no ha pasado y está más cerca.

## Estados de la interfaz del pasajero

| Estado | Condición |
|---|---|
| En servicio | Hay al menos una buseta con datos de 30 s o menos |
| Desactualizado | Las busetas en servicio no envían datos desde hace más de 30 s |
| Sin unidades | No hay ninguna buseta en servicio en la ruta elegida |
| Sin conexión | El teléfono perdió la conexión. Se muestra la última información disponible |

# Base de datos

## Modelo de datos

![Modelo de datos de Firebase Realtime Database](diagramas/modelo.png)

La base es un árbol JSON en Firebase Realtime Database. El diccionario de datos completo, las reglas de acceso y las instrucciones de respaldo están en `firebase/README.md`, que también se entrega en la carpeta `03_Script_BD`. Este es el resumen de los nodos:

| Nodo | Contenido |
|---|---|
| `rutas/{rutaId}` | Un sentido de una línea, con nombre, línea, sentido, polilínea y estado activo |
| `paradas/{paradaId}` | Parada con ruta, nombre, coordenadas y orden |
| `vehiculos_activos/{uid}` | Última posición, velocidad y estado de servicio del conductor |
| `usuarios/{uid}/consentimiento` | Aceptación del aviso de datos, con su versión y fecha |
| `admins/{uid}` | Marca de administrador |
| `metricas/{id}` | Tiempos de espera anónimos |

## Almacenamiento local

| Almacén | Clave o tabla | Uso |
|---|---|---|
| SQLite `metricas.db` | `esperas` | Mediciones de espera del estudio |
| | `pings` | Cada intento de publicación de posición, con su resultado |
| | `latencias` | Demora entre la emisión y la recepción de una posición |
| | `pruebas_eta` | ETA predicho y llegada real |
| AsyncStorage | `auth_uid`, `auth_role` | Sesión y rol elegido |
| | `passenger_route` | Línea y sentido elegidos por el pasajero |
| | `route_catalog_v1` | Copia del catálogo para usar sin conexión |
| | `tracking_session`, `tracking_last_ping` | Estado del turno del conductor |

# Código

## Estructura de carpetas

```text
src/
├── app/                 Pantallas (expo-router)
│   ├── index.tsx        Selección de rol
│   ├── (passenger)/     map.tsx, eta.tsx
│   ├── (driver)/        consent.tsx, shift.tsx
│   └── admin/           login.tsx, index.tsx, line/[lineaId].tsx
├── components/          Componentes de UI reutilizables (Button, RouteMap, EtaCard…)
├── constants/           config.ts (intervalos, umbrales, claves), theme.ts
├── data/seed.ts         Catálogo incluido en la app (modo simulado)
├── hooks/               useRouteData, useFavoriteStop
├── lib/                 Lógica pura: eta, geo, adminLine, metrics, fieldLog…
├── services/            Repositorio Firebase y simulado, turno, consentimiento
├── stores/              Estado global (zustand)
├── tasks/               Tarea de ubicación en segundo plano
└── types/               Modelos de datos TypeScript
firebase/                Reglas, datos iniciales y guía de la base de datos
plugins/                 Plugin de Expo para firmar el APK de release
tests/                   Pruebas unitarias y de reglas
```

## Convenciones

- TypeScript estricto. Los identificadores van en inglés y los campos de la base en español, como `vehiculos_activos` o `ruta_activa`.
- La lógica de negocio vive en `src/lib` como funciones puras y probadas. Las pantallas solo la componen.
- El acceso a datos pasa siempre por el repositorio, nunca directamente a Firebase desde una pantalla.
- Mensajes de commit en formato *Conventional Commits* (`feat:`, `fix:`, `docs:`, `test:`).
- Revisión estática con `npm run lint` (ESLint con la configuración de Expo) y `npm run typecheck`.

# API e integraciones

La app no expone una API propia: se integra con servicios externos.

| Servicio | Operación | Parámetros y respuesta | Errores y manejo |
|---|---|---|---|
| Firebase Authentication | `signInAnonymously` (conductor y pasajero) | Devuelve un uid persistente en el dispositivo | Sin conexión, la app conserva la sesión guardada |
| | `signInWithEmailAndPassword` (admin) | Correo y contraseña; luego se comprueba `admins/<uid>` | Credenciales inválidas: «El correo electrónico o la contraseña no son correctos.»; sin permiso: «Esta cuenta no tiene permisos de administrador.» |
| Realtime Database | `set` / `update` en `vehiculos_activos/<uid>` | Objeto `VehiculoActivo` cada ~8 s | Timeout de 8 s; el ping fallido se registra en SQLite |
| | `onValue` en `rutas`, `paradas`, `vehiculos_activos` | Suscripción en tiempo real | `.info/connected` alimenta el aviso «Sin conexión» |
| | `set` en `usuarios/<uid>/consentimiento` | `{aceptado, version, timestamp}` | Sin conexión: «Necesitas conexión para guardar el consentimiento.» |
| OSRM (`router.project-osrm.org`) | `GET /route/v1/driving/{lng,lat;…}?overview=full&geometries=geojson` | Geometría de la ruta ajustada a las calles | Timeout de 10 s; si falla: «No se pudo ajustar a las calles; se guardará en línea recta.» |
| OpenFreeMap | Estilo `EXPO_PUBLIC_MAP_STYLE_URL` | Estilo vectorial y teselas | Sin red, las zonas no descargadas del mapa pueden quedar en blanco |

**Autenticación y autorización**: toda lectura o escritura exige un usuario autenticado. Las reglas de `firebase/database.rules.json` limitan quién puede escribir en cada nodo (sección 9).

# Instalación y despliegue

## Variables de entorno

Copie `env.example` a `.env`:

| Variable | Valor | Efecto |
|---|---|---|
| `EXPO_PUBLIC_USE_MOCK` | `true` (por defecto) o `false` | `true`: modo simulado, sin Firebase. `false`: datos reales; requiere `google-services.json` |
| `EXPO_PUBLIC_MAP_STYLE_URL` | `https://tiles.openfreemap.org/styles/liberty` | Estilo del mapa |

## Ejecución local en modo simulado

```bash
git clone https://github.com/josuerangel2005/busdriver.git
cd busdriver
npm install
cp env.example .env          # EXPO_PUBLIC_USE_MOCK=true
npx expo run:android         # compila e instala en el teléfono conectado por USB
```

Expo Go no sirve, porque la ubicación en segundo plano necesita módulos nativos. Hay que usar un *development build* (`npx expo run:android` o `npx eas build --profile development --platform android`).

## Ejecución con Firebase

1. Cree un proyecto en la consola de Firebase.
2. Habilite **Authentication → Anónimo** y **Correo/contraseña**.
3. Cree una **Realtime Database**, publique `firebase/database.rules.json` e importe `firebase/seed.json` (ver `firebase/README.md`).
4. Descargue `google-services.json` en la raíz del proyecto.
5. En `.env`, ponga `EXPO_PUBLIC_USE_MOCK=false`.
6. Vuelva a compilar.

## Generación del APK de release firmado

1. Cree un almacén de claves fuera del repositorio:

   ```bash
   keytool -genkeypair -v -storetype PKCS12 -keystore ~/.android-keystores/buseta-ya-release.jks -alias buseta-ya -keyalg RSA -keysize 2048 -validity 10000
   ```

2. Declare la ruta y las contraseñas en `~/.gradle/gradle.properties`. No las agregue al repositorio.

   ```properties
   BUSETA_RELEASE_STORE_FILE=/ruta/a/buseta-ya-release.jks
   BUSETA_RELEASE_KEY_ALIAS=buseta-ya
   BUSETA_RELEASE_STORE_PASSWORD=...
   BUSETA_RELEASE_KEY_PASSWORD=...
   ```

3. Genere el proyecto nativo y compile:

   ```bash
   npx expo prebuild --platform android
   cd android && ./gradlew assembleRelease
   ```

4. Verifique la firma:

   ```bash
   apksigner verify --print-certs app/build/outputs/apk/release/app-release.apk
   ```

El plugin `plugins/withReleaseSigning.js` agrega la configuración de firma al `build.gradle` generado. Si faltan las propiedades, firma con la clave de depuración y muestra una advertencia en Gradle.

Un APK firmado con la clave de release no se instala encima de uno firmado con la de depuración. Hay que desinstalar el anterior, y eso borra los datos locales. Exporte antes los CSV de métricas.

# Seguridad

## Roles y permisos

| Rol | Acceso | Puede |
|---|---|---|
| Pasajero | Anónimo | Leer rutas, paradas y vehículos activos; registrar esperas anónimas |
| Conductor | Anónimo | Lo anterior, más guardar su consentimiento y publicar solo su propia posición después de aceptarlo |
| Administrador | Correo y contraseña, con `admins/<uid>: true` | Crear, editar, activar y desactivar líneas y paraderos |

Las cuentas de administrador se crean desde la consola de Firebase. La app no permite registrar administradores ni recuperar contraseñas; la contraseña se restablece desde la consola. Esto reduce la superficie de ataque.

## Contraseñas y claves

- Las contraseñas de administrador las gestiona Firebase Authentication. La app nunca las guarda.
- La cuenta `admin@demo.local` / `demo1234` existe solo en el modo simulado (`src/services/demoAdmin.ts`), no abre ninguna cuenta real y no tiene efecto con Firebase.
- `google-services.json`, el almacén de claves y sus contraseñas están fuera del repositorio (`.gitignore`).
- Revisión del historial: no se encontraron claves reales en los commits.

## Datos personales

- El conductor debe aceptar un aviso de tratamiento de datos (versión 2026-01) antes de transmitir su ubicación. Las reglas rechazan cualquier posición de un conductor sin consentimiento.
- Solo se almacena la última posición de cada conductor activo, sin historial de recorridos en la nube.
- Las métricas de espera son anónimas: incluyen la parada y los tiempos, pero no la identidad.
- Los usuarios se identifican por un uid anónimo. No se piden nombres, documentos ni teléfonos.

# Pruebas

## Cómo ejecutarlas

```bash
npm test                 # pruebas unitarias (vitest)
npm run typecheck        # verificación de tipos
npm run lint             # análisis estático
npm run test:rules       # reglas de la base de datos en el emulador de Firebase (puerto 9400, requiere Java 21+)
```

## Resultados

Resultados de la ejecución del 8 de diciembre de 2026 sobre la versión 1.0.0:

| Suite | Resultado |
|---|---|
| Pruebas unitarias (`npm test`) | 23 archivos, 160 pruebas aprobadas, 0 fallidas |
| Reglas de la base de datos (`npm run test:rules`) | 1 archivo, 18 pruebas aprobadas, 0 fallidas |
| Verificación de tipos (`npm run typecheck`) | Sin errores |

Cobertura funcional de las pruebas:

- Cálculo del ETA: distancia sobre el trazado, paradas pasadas, velocidad de respaldo, datos desactualizados y varias busetas.
- Geometría y catálogo de rutas.
- Turnos y cambio de rol.
- Editor de líneas del administrador.
- Métricas de campo y exportación CSV.
- Presentación sin conexión.
- Paradero favorito.
- Plugin de firma.
- Reglas de acceso por nodo.

Además se verificaron en teléfonos Android reales:

- El aviso «Sin conexión» en modo avión.
- El panel del conductor sin conexión.
- El paradero favorito y el modo de solo mapa.
- Las etiquetas de accesibilidad.
- La firma del APK con `apksigner`.

No hay integración continua configurada.

# Mantenimiento

## Respaldo y restauración

Ver `firebase/README.md`. En resumen:

- **Respaldo**: exporte el JSON desde la consola o ejecute `firebase database:get /`.
- **Restauración**: restaure por nodo con `firebase database:set /rutas rutas.json`, para no borrar administradores ni consentimientos.

## Registros

- **Conductor**: el panel muestra los pings enviados y fallidos, el intervalo máximo y el porcentaje de intervalos de 10 s o menos. Se exportan con «Exportar pings CSV».
- **Pasajero**: la pantalla «Tiempo estimado» exporta latencias, pruebas de ETA y esperas en CSV.
- **Firebase**: la consola muestra el uso, las conexiones y las denegaciones de reglas.

## Fallas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| La buseta no aparece para el pasajero | El conductor no inició turno, no aceptó el aviso o no tiene señal | Revisar el panel del conductor: estado «En servicio» y último ping |
| La transmisión se detiene con la pantalla bloqueada | Falta el permiso «Permitir todo el tiempo» o el ahorro de batería cierra la app | Conceder el permiso y desactivar la optimización de batería para Buseta Ya |
| «Desactualizado» en el mapa | No llegan posiciones desde hace más de 30 s | Verificar los datos móviles del conductor |
| El editor no guarda | Sin conexión, o la sesión de administrador no está verificada | Reconectar y volver a iniciar sesión |
| La compilación pide `google-services.json` | `EXPO_PUBLIC_USE_MOCK=false` sin el archivo de Firebase | Agregar el archivo o volver al modo simulado |
| El APK no se instala | La firma no coincide con la de la app instalada | Desinstalar la versión anterior después de exportar los CSV |
| `npm run test:rules` falla al iniciar | Falta Java 21+ o el puerto 9400 está ocupado | Instalar Java 21 o liberar el puerto |

# Limitaciones

- Los trazados y las paradas son aproximados. Se derivaron de fuentes públicas y no los ha validado el operador.
- El editor regenera el sentido de vuelta invirtiendo el de ida. Por eso no representa líneas con un recorrido de vuelta propio, como la Ruta 1 Claret–Campus. Si se edita esa línea, se pierde su vuelta propia.
- El funcionamiento sin conexión es parcial. El pasajero conserva la última información, pero el conductor necesita conexión para iniciar el turno y el administrador para guardar.
- Las métricas de campo se guardan solo en el teléfono y se comparten como CSV.
- No hay registro de administradores ni recuperación de contraseña dentro de la app.
- Falta validar en campo la latencia de 15 s, el error del ETA de 3 min y la transmisión continua de 30 min con la pantalla bloqueada.
- No hay integración continua ni publicación en tiendas. La app se validó solo en Android.
- **Mejoras propuestas**:
  - Editor con trazado de vuelta independiente.
  - Notificación cuando la buseta esté cerca del paradero favorito.
  - Envío de métricas a la nube con consentimiento.
  - Integración continua con las pruebas actuales.
