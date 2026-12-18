# P2 · Atlas de Simulación Dinámica (`E16`)

Contiene los scripts de barrido codim 1 y codim 2 (`scripts/`) y las láminas únicas del Atlas (`laminas/`):
- `A0`–`A5`: diagrama Simulink, bifurcaciones suaves y no suaves (codim 1 y codim 2) y galería de regímenes.
- `V0`–`V2`: entrenamiento con datos reales SISAIRE, verificación Simulink vs `ode45` y puente energético `ESP32-S3`.
- `V3_verificacion_brisa_v1_matlab_vs_python.png`: verificación cruzada $\times 2$ de `brisa-v1` (MATLAB R2026b `ode45` vs Python RK4).
- `C1_control_fpic_vs_base.png`: control adaptativo FPIC (`brisa-v1.2`) frente a caso base fijo, clásico P e histéresis, verificación $\times 2$ de $|\lambda(N)|$ y robustez $\pm 20\,\%$.
