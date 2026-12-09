# Final delivery (Entrega final TG)

Objective: assemble the final degree-project delivery required by `entregables/Entregables Finales TG Proyecto Intergador.pdf` (deadline 2026-12-12 23:59). Branch: `docs/final-delivery` (from `main` b74b66d). Delivery strategy: ask-on-risk. Checks: structural readback of generated documents; `npx vitest run` unchanged. Package assembled outside the repo at `/home/josue/Documentos/Universidad/TG_Rangel_Medina/`.

## Specs

- S1 (01_Documentacion): "Documento TG, manual de usuario y manual técnico, en PDF y editable". User manual sections: "Propósito de la aplicación y requisitos para usarla", "Acceso, registro y recuperación de contraseña", "Funciones paso a paso por cada rol, con capturas", "Mensajes de error y cómo resolverlos", "Preguntas frecuentes y contacto de soporte". Technical manual sections: Introducción, Requisitos, Arquitectura, Diseño, Base de datos, Código, API e integraciones, Instalación y despliegue, Seguridad, Pruebas, Mantenimiento, Limitaciones (as listed in the PDF).
- S2 (02_Desplegable): "APK o AAB (Android)" with compatibility, permissions, build and signing, "Usuarios de prueba por rol", "Las credenciales de prueba se entregan aparte", external services identified.
- S3 (03_Script_BD): "Si la base de datos no es relacional, se entregan la estructura de colecciones, las reglas de acceso y los datos de prueba", plus "Motor y versión" and "Instrucciones de respaldo y restauración".
- S4 (04_Codigo_Fuente): "Release con etiqueta de versión, por ejemplo v1.0.0", "Archivo ZIP de esa versión", "README, archivo de licencia, variables de ejemplo y script de base de datos dentro del repositorio", "Licencias del proyecto y de los componentes de terceros".
- S5 (packaging): "Nombre del archivo: TG_Apellidos.zip", folders 01_Documentacion, 02_Desplegable, 03_Script_BD, 04_Codigo_Fuente; "Excluir las carpetas node_modules, build, dist y .gradle".
- S6 (Documento TG): sections "Introducción, problema y justificación", "Metodología ... y desarrollo por cada objetivo específico", "Resultados y evidencias de cumplimiento", "Conclusiones y recomendaciones". Assumption: no field data exists (OE1/OE5 not executed); results must not be fabricated.

## Tasks

| ID | Specs | Route | Status | Commit |
|----|-------|-------|--------|--------|
| T1 | S4 | inline (passive: LICENSE, third-party notices) | pending | |
| T2 | S3 | inline (passive docs: firebase/README.md) | pending | |
| T3 | S1 | inline (technical manual, markdown → docx/pdf) | pending | |
| T4 | S1 | inline (user manual; real screenshots need a phone over adb) | pending | |
| T5 | S6 | inline (TG final document) | pending | |
| T6 | S2, S4, S5 | inline (tag, APK, zip) — push/release is a user decision | pending | |

Route rationale: all units are passive documents written by the parent; no code changes, so no OpenCode/Codex writer. One read-only explorer mapped the codebase for the manuals.

## Log

- L1 (2026-12-08, user): "analice los enrtegables" → analysis; then "proceda como mejor le parezca".
- L2: Authors from the TG cover: Yenderson Josué Rangel Martínez, Kevin Sebastian Medina Nava → `TG_Rangel_Medina.zip`. No git tag exists; no LICENSE; APK at android/app/build/outputs/apk/release/app-release.apk (release-signed per app-completion L7). poster/shots are HTML mockups with invented values, not usable as manual screenshots. No phone connected over adb.
