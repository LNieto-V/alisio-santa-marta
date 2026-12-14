# Declaración de Uso de IA (`P4 · E16`)

Registro transparente de codirección humano–IA en el Paquete Técnico-científico M&S v1.

| Etapa / Pieza | Qué decidí yo (arbitraje propio) | Qué delegué a la IA | Cómo lo verifiqué |
|---|---|---|---|
| **W1 · Datos y Modelo Semilla (`P1`)** | Descartar series sintéticas propuestas por la IA e imponer datos horarios reales de SISAIRE (`UNIMAG` y `TAYRONA`); selección de `DLinear int8` para ESP32-S3. | Estructuración de scripts MATLAB/Simulink y análisis simbólico inicial. | Verificación numérica `Simulink` vs `ode45`, pruebas de paso e ida/vuelta en `MS26_E16_02_build_simulink.m`. |
| **W2 · Reorganización y Arnés P3** | Aprobación de la arquitectura oficial del Kit del Paquete v1 (`p1_modelo`–`p4_ciencia_abierta`), consolidación en `archivo/w1_historico/` y estandarización `S16` → `E16`. | Migración de archivos, actualización de rutas relativas y creación de esqueletos `AGENTS.md`, `registry.py` y JSONs. | Validación de sintaxis Python, JSON y ausencia de referencias `S16` en activos. |
| **W2–W3 · Alisio Web, Flujo SISAIRE y TRL 5/6 (`P3`)** | Definición de identidad **Alisio by VeltSystem** + modelo **Brisa**, eliminación del modo dual para priorizar lenguaje universal (ciudadanos y jóvenes investigadores), y foco único en el relé de alerta en noches húmedas. | Implementación de `p1_modelo/solver.py`, ingesta `sisaire_sync.py` (`g4t8-zkc3`), auto-entrenador `auto_trainer.py`, evaluadores TRL 5/6 y app Astro 5 (`alisio-web/`) con `<ClientRouter />` e ilustraciones de marca. | Suite automática de `17/17` pruebas `unittest` (`P3.1`–`P3.7` + `build`), `astro build` (6 rutas) y contraste directo con datos reales SISAIRE (`UNIMAG` y `TAYRONA`). |
