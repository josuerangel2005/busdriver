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
| T1 | S4 | inline (passive: LICENSE, third-party notices) | done | b41d3fd |
| T2 | S3 | inline (passive docs: firebase/README.md) | done | b41d3fd |
| T3 | S1 | inline (technical manual, markdown → docx/pdf) | done | (manuals commit) |
| T4 | S1 | inline (user manual; real screenshots via adb) | done | (screenshots commit) |
| T5 | S6 | inline (TG final document via docs/manuales/tg_final.py) | done (39 pages; docx gitignored, in zip only) | 95b5287 |
| T6 | S2, S4, S5 | inline (tag, APK, zip) | done except phone checks | tag v1.0.0 = 95b5287 |

Route rationale: all units are passive documents written by the parent; no code changes, so no OpenCode/Codex writer. One read-only explorer mapped the codebase for the manuals.

## Log

- L1 (2026-12-08, user): "analice los enrtegables" → analysis; then "proceda como mejor le parezca".
- L2: Authors from the TG cover: Yenderson Josué Rangel Martínez, Kevin Sebastian Medina Nava → `TG_Rangel_Medina.zip`. No git tag exists; no LICENSE; APK at android/app/build/outputs/apk/release/app-release.apk (release-signed per app-completion L7). poster/shots are HTML mockups with invented values, not usable as manual screenshots. No phone connected over adb.
- L3 (T1-T2): MIT LICENSE (both authors), THIRD_PARTY_LICENSES.md generated from node_modules (45 MIT, 6 Apache-2.0, 1 MIT AND OFL-1.1), firebase/README.md (engine, node tree, data dictionary, rules, seed, backup/restore by node). Passive: structural readback.
- L4 (T3-T4): docs/manuales/{manual_tecnico,manual_usuario}.md + diagramas/*.dot (graphviz /usr/bin/dot; `dot` on PATH is a dotfiles script) + build.sh (pandoc + LibreOffice UNO convert.py to refresh the TOC and export PDF). Checks run 2026-12-08: vitest 23 files / 160 passed; test:rules 18 passed; tsc clean. Technical manual 17 pages. User manual needs real screenshots; no phone, no emulator installed. APK on disk is from 2026-11-22 14:47, older than b74b66d (Ruta 1), so it must be rebuilt for delivery.
- L5 (user, 2026-12-08, AskUserQuestion): field data → "Declarar no ejecutado (Recommended)"; APK → "Modo simulado (Recommended)"; GitHub → "Sí, tag + release al final" (merge docs/final-delivery into main, push, tag v1.0.0, Release with the APK).
- L6 (T5): docs/Trabajo_de_grado_rastreo_transporte_cucuta_final.docx generated from the revisado copy by docs/manuales/tg_final.py (new 3.1 Introducción, 6.1 methodology, 6.6 development per OE, 7.2 evidence tables 7.2/7.3, 7.4 causes, 8 Conclusiones y recomendaciones, 9 Referencias, F.2 AI disclosure, TOC/lists as real fields refreshed by convert.py). OE1/OE5 declared not executed. Section break after list of figures preserved.
- L7 (T6, in progress): APK rebuild in mock mode running (prebuild --clean wiped android/local.properties; restored sdk.dir=/home/josue/Android/Sdk). Pending: verify APK (apksigner, mock bundle, Ruta 1), 8 screenshots via adb, merge to main, push, tag v1.0.0, Release, assemble TG_Rangel_Medina.zip.
- L8 (user, 2026-12-08): repo is PUBLIC and the final report has cédulas/phones → "Sacarlo del repo (Recommended)". The final .docx is gitignored and delivered only in the zip; the generator script stays in the repo.
- L9 (T6): APK rebuilt (mock, BUILD SUCCESSFUL 10m31s): 154 MB, 4 ABIs, minSdk 24 / target 36, versionName 1.0.0, signed with the project key (SHA-256 b68bc7fe…12b312), no Firebase plugins in build.gradle, bundle contains "Ruta 1 Claret".
- L10 (T6): main fast-forwarded and pushed; annotated tag v1.0.0 → 95b5287; GitHub Release https://github.com/josuerangel2005/busdriver/releases/tag/v1.0.0 with Buseta_Ya_v1.0.0.apk. Package /home/josue/Documentos/Universidad/TG_Rangel_Medina/ (01 TG+manuals docx/pdf, 02 APK+INSTRUCCIONES.md, 03 rules/seed/firebase.json/LEEME, 04 git-archive zip + REPOSITORIO.txt, CREDENCIALES_DE_PRUEBA.txt) zipped to TG_Rangel_Medina.zip (66 MB → must go by Drive link). Pending: 8 user-manual screenshots (needs phone over adb) then rebuild manuals and re-zip; install the release APK on a phone (uninstalling the debug build wipes local data).
- L11 (user, 2026-12-08): "Instalar el APK final (Recommended)". Old build was not debuggable (run-as refused), so its local data could not be backed up; uninstalled and installed Buseta_Ya_v1.0.0.apk on the Motorola edge 30 (Android 14). Observed: home shows the demo-mode notice; passenger map with ETA; consent → Iniciar turno → "En servicio" (mock, no GPS) → Finalizar turno; admin login admin@demo.local → line list → editor. 8 screenshots captured with the SystemUI demo status bar (restored afterwards); images capped at 9 cm height (user manual 12 pages). Package and zip refreshed.
