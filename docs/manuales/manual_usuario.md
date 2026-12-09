---
title: "Buseta Ya — Manual de usuario"
subtitle: "Aplicación móvil para el rastreo en tiempo real de rutas y tiempos de llegada del transporte público urbano en Cúcuta"
author:
  - Yenderson Josué Rangel Martínez
  - Kevin Sebastian Medina Nava
date: "Diciembre de 2026 · Versión 1.0.0"
lang: es-CO
---

# Introducción

## Propósito de la aplicación

Buseta Ya muestra en un mapa dónde van las busetas de una línea y cuánto falta para que lleguen a cada paradero. Así el pasajero decide cuándo salir hacia la parada, sin esperar a ciegas.

La información sale del teléfono del conductor: mientras está en turno, la aplicación comparte su ubicación cada pocos segundos. Los tiempos de llegada son **estimaciones**, no un horario garantizado, y los trazados de las rutas son **aproximados**.

La aplicación tiene tres perfiles:

| Perfil | Para quién | Qué hace |
|---|---|---|
| Pasajero | Cualquier persona | Ver la ruta, las paradas, las busetas en servicio y el tiempo estimado de llegada |
| Conductor | Conductores de las busetas participantes | Iniciar y finalizar el turno y compartir su ubicación |
| Administrador | Personal autorizado | Crear y editar líneas y paraderos |

## Requisitos para usarla

- Teléfono Android con GPS.
- Conexión a internet (datos móviles o wifi).
- Instalar el archivo `Buseta_Ya_v1.0.0.apk` que se entrega en la carpeta `02_Desplegable`. Android pedirá permitir la instalación de aplicaciones de origen desconocido para el navegador o el gestor de archivos que use.
- El conductor, además, debe dar permiso de ubicación **«Permitir todo el tiempo»** y tener la batería por encima del 30 %.

# Acceso a la aplicación

## Selección de perfil

Al abrir la aplicación aparece la pantalla de inicio con tres opciones:

![Pantalla de inicio y selección de perfil](capturas/01_inicio.png){height=9cm}

1. Toque **«Soy pasajero»** para consultar las busetas.
2. Toque **«Soy conductor»** para iniciar un turno.
3. Toque el enlace **«Soy administrador»** para editar las líneas.

La aplicación recuerda el perfil elegido: la próxima vez abrirá directamente en esa pantalla. Para cambiarlo, use el enlace **«Cambiar rol»** de la parte superior.

Si aparece el mensaje *«Modo demostración: los datos se simulan en el dispositivo»*, la aplicación está en **modo simulado**: las busetas que se ven no son reales. Este modo sirve para conocer la aplicación sin conductores en la vía.

## Registro

**Pasajeros y conductores no necesitan registrarse ni crear contraseña.** La aplicación les asigna un identificador anónimo y no pide nombres, documentos ni números de teléfono.

Los administradores no se registran desde la aplicación. La cuenta (correo y contraseña) la crea el responsable del proyecto en la consola de Firebase y le concede el permiso de administración.

## Recuperación de contraseña

La aplicación no tiene la opción «Olvidé mi contraseña». Si un administrador olvida su contraseña, debe pedir al responsable del proyecto que la restablezca desde la consola de Firebase, en **Authentication → Usuarios → Restablecer contraseña**. Los pasajeros y conductores no tienen contraseña.

# Funciones del pasajero

## Ver la ruta y las busetas en el mapa

![Mapa del pasajero](capturas/02_pasajero_mapa.png){height=9cm}

1. En la pantalla de inicio, toque **«Soy pasajero»**.
2. En el selector de la parte superior, elija la **línea** y el **sentido**. La aplicación recuerda su elección.
3. El mapa muestra:
   - El trazado aproximado de la ruta.
   - Los paraderos numerados en orden.
   - Las busetas en servicio.
4. La etiqueta de estado indica la situación de la ruta:

| Estado | Significado |
|---|---|
| **En servicio** | Hay busetas transmitiendo su ubicación ahora mismo |
| **Desactualizado** | Las busetas no envían su ubicación desde hace más de 30 segundos. La posición puede no ser la actual |
| **Sin unidades** | No hay ninguna buseta en servicio en esta ruta |
| **Sin conexión** | Su teléfono no tiene internet. Se muestra la última información recibida |

## Consultar el tiempo estimado de llegada

1. Debajo del mapa, en el panel **«Próximas paradas»**, cada paradero muestra el tiempo estimado, por ejemplo «4 min» o «menos de 1 min», y la distancia.
2. Toque **«Ver detalle»** para abrir la pantalla **«Tiempo estimado»**, con la lista completa de paradas.

   ![Detalle del tiempo estimado](capturas/03_pasajero_eta.png){height=9cm}

3. Las paradas por las que la buseta ya pasó aparecen marcadas como pasadas. Las distancias se miden sobre el recorrido de la ruta, no en línea recta.
4. Toque **«Volver al mapa»** para regresar.

## Marcar «Mi paradero»

1. En el mapa, toque un paradero.
2. Elija **«Marcar como mi paradero»**.
3. Su paradero queda resaltado con una estrella y aparece primero en la lista, aun después de cerrar la aplicación.
4. Para quitarlo, toque de nuevo el paradero y elija **«Quitar mi paradero»**.

## Ver solo el mapa

Toque el botón **«Ver solo el mapa»** para ocultar las tarjetas y ver el mapa completo. Toque **«Mostrar información»** para volver a la vista normal.

## Medición de espera (estudio)

Esta sección se usa solo durante el estudio del proyecto.

1. En **«Tiempo estimado»**, seleccione la parada y toque **«Iniciar medición»** cuando la persona llegue a la parada.
2. Toque **«Finalizar medición»** cuando la persona suba a la buseta.
3. Con **«Exportar CSV anónimo»** se comparte el archivo con las mediciones.

Los datos son anónimos y se guardan solo en el teléfono.

# Funciones del conductor

## Aceptar el aviso de tratamiento de datos

La primera vez que entra como conductor, la aplicación muestra el **«Aviso de tratamiento de datos»**. Explica:

- Qué datos se recolectan.
- Para qué se usan.
- Quién puede verlos.
- Cómo se controlan.

![Aviso de tratamiento de datos](capturas/04_conductor_aviso.png){height=9cm}

1. Lea el aviso completo.
2. Toque **«Acepto y continúo»**. Sin esta aceptación la aplicación no comparte su ubicación.

## Iniciar el turno

![Panel del conductor](capturas/05_conductor_panel.png){height=9cm}

1. En el **«Panel del conductor»**, elija la **línea** y el **sentido** que va a recorrer.
2. Toque **«Iniciar turno»**.
3. La primera vez, Android pedirá permiso de ubicación. Elija **«Permitir todo el tiempo»**. Sin ese permiso, la transmisión se detiene al bloquear la pantalla.
4. El estado cambia a **«En servicio»**. Desde ese momento los pasajeros ven su buseta. Puede bloquear el teléfono: la ubicación se sigue compartiendo en segundo plano y Android muestra una notificación mientras tanto.

## Durante el turno

- La sección **«Transmisión»** muestra los envíos realizados y los fallidos.
- **«Cambiar sentido»**: úselo al llegar al final del recorrido, **solo con el vehículo detenido**.
- Para cambiar de **línea**, primero finalice el turno.
- Siga las **recomendaciones** de la pantalla:
  - Mantenga la batería por encima del 30 %.
  - Desactive la optimización de batería para Buseta Ya.
  - Verifique que el GPS esté activo.

## Finalizar el turno

Toque **«Finalizar turno»**. La buseta deja de aparecer para los pasajeros y la aplicación deja de usar el GPS. Puede finalizar el turno aun sin señal: el cambio se envía cuando vuelva la conexión.

## Registros de prueba

**«Exportar pings CSV»** comparte el registro de envíos del turno. **«Borrar registros de prueba»** elimina esos registros del teléfono; esta acción no se puede deshacer.

# Funciones del administrador

## Iniciar sesión

![Ingreso de administrador](capturas/06_admin_login.png){height=9cm}

1. En la pantalla de inicio, toque **«Soy administrador»**.
2. Escriba su **correo electrónico** y su **contraseña**.
3. Toque **«Iniciar sesión»**.

## Ver y activar o desactivar líneas

![Lista de líneas del administrador](capturas/07_admin_lineas.png){height=9cm}

La pantalla **«Administración»** lista las líneas con sus dos sentidos (ida y vuelta) y su estado, **Activa** o **Inactiva**.

- **«Desactivar línea»** oculta los dos sentidos de la línea para pasajeros y conductores. Los datos se conservan.
- **«Activar línea»** la vuelve a mostrar.
- Ambas acciones piden confirmación.

## Crear o editar una línea

![Editor de líneas](capturas/08_admin_editor.png){height=9cm}

1. Toque **«Nueva línea»**, o **«Editar»** en una línea existente.
2. En la pestaña **«Trazado»**, toque el mapa para agregar puntos **en el orden del recorrido de ida**. Puede **«Deshacer»** o **«Quitar punto»**.
3. Toque **«Ajustar a las calles»** para que el trazado siga las vías.
4. En la pestaña **«Paraderos»**, toque **«Agregar paradero»**, toque cerca de la línea para ubicarlo y escriba un nombre de 1 a 80 caracteres.
5. Toque **«Guardar»**. La aplicación genera el sentido de **vuelta** invirtiendo la ida y muestra *«Línea guardada. Se actualizaron los dos sentidos.»*

Si hay busetas en servicio en la línea, los cambios se ven de inmediato.

**Atención**: al guardar se reemplaza el trazado de vuelta. En líneas cuya vuelta sigue un recorrido distinto, como la Ruta 1 Claret–Campus, esa vuelta propia se pierde.

## Cerrar sesión

En **«Administración»**, toque **«Cerrar sesión»**.

# Mensajes de error y cómo resolverlos

| Mensaje | Dónde aparece | Qué hacer |
|---|---|---|
| «Sin conexión. Mostrando la última información disponible.» | Pasajero | Active los datos móviles o el wifi. El aviso desaparece al reconectar |
| «No hay vehículos en servicio. El tiempo estimado aparecerá cuando un conductor inicie su turno.» | Pasajero | No hay busetas transmitiendo en esa ruta. Intente más tarde o elija otra línea |
| «Desactualizado» | Pasajero | La buseta perdió señal. La posición mostrada puede ser antigua |
| «Necesitas conexión para guardar el consentimiento.» | Conductor | Conéctese a internet y vuelva a tocar «Acepto y continúo» |
| «Sin conexión: no se pudo verificar el consentimiento.» | Conductor | Conéctese y toque «Reintentar» |
| «Necesitas conexión para iniciar el turno.» | Conductor | El turno solo se inicia con internet. Conéctese y vuelva a intentarlo |
| «Permiso de ubicación en segundo plano» | Conductor | Abra Ajustes → Aplicaciones → Buseta Ya → Permisos → Ubicación y elija «Permitir todo el tiempo» |
| «No se pudo confirmar la conexión. Inténtalo de nuevo.» | Conductor | La señal es débil. Espere unos segundos y toque de nuevo «Iniciar turno» |
| «Sin conexión: la ubicación se enviará cuando vuelva la señal.» | Conductor | No requiere acción. Siga conduciendo; el envío se reanuda solo |
| «Finaliza el turno antes de cambiar de rol.» | Conductor | Toque «Finalizar turno» y luego «Cambiar rol» |
| «El correo electrónico o la contraseña no son correctos.» | Administrador | Revise los datos. Si olvidó la contraseña, pida que la restablezcan |
| «Esta cuenta no tiene permisos de administrador.» | Administrador | La cuenta existe pero no está autorizada. Pida al responsable del proyecto que le conceda el permiso |
| «No hay conexión. Revisa tu conexión a internet e inténtalo de nuevo.» | Administrador | Conéctese a internet |
| «Sin conexión: no se puede guardar ahora.» | Editor de líneas | Espere a tener conexión para guardar |
| «El punto está a más de 150 m del trazado. Toca más cerca de la línea.» | Editor de líneas | Ubique el paradero sobre la línea dibujada |
| «No se pudo ajustar a las calles; se guardará en línea recta.» | Editor de líneas | El servicio de mapas no respondió. Intente de nuevo más tarde o guarde así |
| «Define el trazado antes de agregar paraderos.» | Editor de líneas | Dibuje primero el trazado en la pestaña «Trazado» |

# Preguntas frecuentes

**¿El tiempo de llegada es exacto?**
No. Es una estimación que se calcula con la distancia que le falta recorrer a la buseta y su velocidad. El tráfico, los semáforos y las paradas pueden cambiarlo.

**¿Por qué no veo ninguna buseta?**
Solo aparecen las busetas cuyos conductores usan la aplicación y tienen el turno iniciado. Si la etiqueta dice «Sin unidades», no hay ninguna en servicio en esa ruta.

**¿La aplicación funciona sin internet?**
En parte. El pasajero ve la última información recibida, pero no las posiciones nuevas. El conductor necesita conexión para iniciar el turno.

**¿Quién puede ver mi ubicación como conductor?**
Los usuarios de la aplicación ven la posición de su buseta solo mientras el turno está activo. Al finalizar, deja de compartirse. No se guarda un historial de sus recorridos en la nube.

**¿La aplicación gasta mucha batería?**
El GPS en segundo plano consume batería durante el turno. Se recomienda mantener la carga por encima del 30 % o conectar el teléfono al cargador del vehículo.

**¿Por qué el trazado no coincide exactamente con las calles?**
Los trazados son aproximados y se elaboraron con fuentes públicas. El operador de las rutas todavía no los ha validado.

**¿Funciona en iPhone?**
El código es compatible con iOS, pero esta versión solo se entrega y se probó en Android.

# Contacto de soporte

| Nombre | Correo |
|---|---|
| Yenderson Josué Rangel Martínez | yenderson.rangel@unipamplona.edu.co |
| Kevin Sebastian Medina Nava | kevin.medina2@unipamplona.edu.co |

Programa de Ingeniería de Sistemas, Universidad de Pamplona, sede Villa del Rosario.
