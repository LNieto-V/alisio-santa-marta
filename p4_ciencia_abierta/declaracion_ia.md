# Declaración de Uso de IA (`P4 · E16`)

Registro transparente de codirección humano–IA en el Paquete Técnico-científico M&S v1.

| Etapa / Pieza | Qué decidí yo (arbitraje propio) | Qué delegué a la IA | Cómo lo verifiqué |
|---|---|---|---|
| **W1 · Datos y Modelo Semilla (`P1`)** | Descartar series sintéticas propuestas por la IA e imponer datos horarios reales de SISAIRE (`UNIMAG` y `TAYRONA`); selección de `DLinear int8` para ESP32-S3. | Estructuración de scripts MATLAB/Simulink y análisis simbólico inicial. | Verificación numérica `Simulink` vs `ode45`, pruebas de paso e ida/vuelta en `MS26_E16_02_build_simulink.m`. |
| **W2 · Reorganización y Arnés P3** | Aprobación de la arquitectura oficial del Kit del Paquete v1 (`p1_modelo`–`p4_ciencia_abierta`), consolidación en `archivo/w1_historico/` y estandarización `S16` → `E16`. | Migración de archivos, actualización de rutas relativas y creación de esqueletos `AGENTS.md`, `registry.py` y JSONs. | Validación de sintaxis Python, JSON y ausencia de referencias `S16` en activos. |
