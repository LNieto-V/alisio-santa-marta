%% Paso 1: Modelo Base en MATLAB Puro (Sin Simulink)
% *Proyecto:* Sistema de Inteligencia Artificial Embebida para la Predicción
% Temprana de PM2.5 en Nodos Sensores Autónomos (`MS26_E16`)
%
% En este Live Script arrancamos de forma ágil con *solo código MATLAB puro*.
% La idea es entender primero qué pasa con los datos reales de Santa Marta
% (estación `UNIMAG` de SISAIRE) usando ecuaciones sencillas de un solo
% tanque de energía, antes de pasar a un diagrama de bloques en Simulink.

%% 1. Cargar 7 días reales de Santa Marta (UNIMAG)
% Leemos la ventana real de 7 días (168 horas) medida en junio de 2024.
clear; clc; close all;
baseDir = fileparts(mfilename('fullpath'));
csvPath = fullfile(fileparts(fileparts(fileparts(baseDir))), 'data', 'reales', 'ventana_real_unimag_7d.csv');
T = readtable(csvPath);

t_h   = T.t_h;           % Tiempo [h]
pm_ok = T.pm25_sisaire;  % PM2.5 real de referencia [ug/m^3]
rh    = T.rh_pct;        % Humedad relativa [%]
rad   = T.rglobal_wm2;   % Radiacion solar [W/m^2]

fprintf('Datos cargados: %d horas (PM2.5 medio = %.2f ug/m^3, RH>=85%% en %.1f%% de las horas)\n', ...
    height(T), mean(pm_ok), 100*mean(rh >= 85));

%% 2. Cómo la humedad infla la lectura óptica (regla kappa-Köhler)
% Cuando la humedad está por debajo de 85 %, el sensor óptico casi no se
% desvía. Al pasar de 85 %, las partículas absorben agua y la lectura se dispara.
aw = min(max(rh / 100, 0), 0.97);
g_rh = ones(size(rh));
lo = rh < 85;
g_rh(lo)  = 1 + 0.15 * aw(lo);
g_rh(~lo) = 1 + (1.0 / 1.65) * 0.38 * aw(~lo) ./ (1 - aw(~lo));
y_opt = g_rh .* pm_ok;

figure('Color', 'w', 'Position', [100 100 880 340]);
try theme(gcf, 'light'); catch; end
plot(t_h, pm_ok, 'b-', 'LineWidth', 1.6); hold on;
plot(t_h, y_opt, 'r-', 'LineWidth', 1.3);
yline(35, '--k', 'Umbral 35 \mug/m^3', 'LabelHorizontalAlignment', 'left');
grid on; box on; xlim([0 168]);
xlabel('Tiempo [h]'); ylabel('PM_{2.5} [\mug/m^3]');
title('Efecto real de la humedad nocturna sobre el sensor óptico (UNIMAG)');
legend({'PM_{2.5} real (SISAIRE)', 'Lectura óptica y_{opt}'}, 'Location', 'northwest');

%% 3. Balance simple de batería (un solo tanque: dE/dt = P_solar - P_carga)
% En lugar de un modelo complejo, empezamos con un balance directo en Wh:
% la batería guarda entre 0 y 12 Wh, inicia al 70 % (8.4 Wh), se carga con
% el sol y gasta 0.04 W en reposo más 0.33 W cuando transmite una alerta.
[t_e, E_base, al_base, activo_base] = simular_bateria_simple(t_h, y_opt, rad, 35.0, 0.05);

figure('Color', 'w', 'Position', [100 100 880 420]);
try theme(gcf, 'light'); catch; end
subplot(2,1,1);
plot(t_e, 100 * E_base / 12.0, 'Color', [0.1 0.55 0.3], 'LineWidth', 1.6); hold on;
yline(20, '--r', 'Corte 20%'); yline(40, ':b', 'Rearme 40%');
grid on; box on; xlim([0 168]); ylim([0 105]);
ylabel('Batería [%]');
title('Modelo simple de un tanque (umbral LoRaWAN = 35 \mug/m^3)');

subplot(2,1,2);
stairs(t_e, al_base, 'r-', 'LineWidth', 1.3); hold on;
stairs(t_e, 1.05*activo_base, 'b--', 'LineWidth', 1.2);
grid on; box on; xlim([0 168]); ylim([-0.1 1.25]);
xlabel('Tiempo [h]'); ylabel('Estado {0,1}');
legend({'Alerta LoRaWAN', 'Nodo activo'}, 'Location', 'southwest');

%% 4. Barrido rápido de tres umbrales de alerta (25, 35 y 45 ug/m^3)
% Probamos qué cambia si ponemos el gatillo de transmisión más sensible o más alto.
umbrales = [25, 35, 45];
E_min_pct = zeros(size(umbrales));
pct_alerta = zeros(size(umbrales));

figure('Color', 'w', 'Position', [100 100 880 340]);
try theme(gcf, 'light'); catch; end
hold on;
cols = {'r-', 'b-', 'g-'};
for k = 1:length(umbrales)
    [tk, Ek, alk, ~] = simular_bateria_simple(t_h, y_opt, rad, umbrales(k), 0.05);
    E_min_pct(k)  = min(100 * Ek / 12.0);
    pct_alerta(k) = 100 * mean(alk > 0.5);
    plot(tk, 100 * Ek / 12.0, cols{k}, 'LineWidth', 1.5);
end
grid on; box on; xlim([0 168]); ylim([40 105]);
xlabel('Tiempo [h]'); ylabel('Batería [%]');
title('Sensibilidad de la batería al umbral de transmisión LoRaWAN');
legend({'Umbral 25 \mug/m^3', 'Umbral 35 \mug/m^3', 'Umbral 45 \mug/m^3'}, 'Location', 'southwest');

T_resumen = table(umbrales', E_min_pct', pct_alerta', ...
    'VariableNames', {'Umbral_ug_m3', 'Bateria_Min_pct', 'Tiempo_en_Alerta_pct'});
disp(T_resumen);

%% 5. Chequeo rápido de paso numérico (dt = 0.05 h vs dt = 0.01 h)
% Verificamos en 5 líneas que los resultados no dependan del paso de Euler.
[t1, E1] = simular_bateria_simple(t_h, y_opt, rad, 35.0, 0.05);
[t2, E2] = simular_bateria_simple(t_h, y_opt, rad, 35.0, 0.01);
E2_interp = interp1(t2, E2, t1);
max_diff_Wh = max(abs(E1 - E2_interp));
fprintf('Chequeo de paso (dt=0.05h vs 0.01h): diferencia maxima = %.4e Wh\n', max_diff_Wh);

%% Función local auxiliar (Euler simple de un tanque)
function [t, E, alerta, activo] = simular_bateria_simple(t_h, y_opt, rad, theta_al, dt)
    E_max = 12.0;        % Capacidad total [Wh]
    P_base = 0.04;       % Consumo base [W]
    P_tx   = 0.33;       % Consumo extra al transmitir [W]
    P_sleep = 0.002;     % Consumo en sueño profundo [W]

    t = (0:dt:168)';
    N = length(t);
    y_i   = interp1(t_h, y_opt, t);
    rad_i = interp1(t_h, rad, t);

    E      = zeros(N, 1); E(1) = 0.70 * E_max;
    alerta = zeros(N, 1);
    activo = ones(N, 1);

    for i = 1:N-1
        % Histéresis simple de alerta LoRaWAN (banda de 3 ug/m^3)
        if alerta(i) == 0 && y_i(i) >= theta_al
            al = 1;
        elseif alerta(i) == 1 && y_i(i) <= (theta_al - 3)
            al = 0;
        else
            al = alerta(i);
        end

        % Histéresis simple de protección de batería (20 % / 40 %)
        soc = E(i) / E_max;
        if activo(i) == 1 && soc <= 0.20
            act = 0;
        elseif activo(i) == 0 && soc >= 0.40
            act = 1;
        else
            act = activo(i);
        end

        P_solar = 0.90 * rad_i(i) / (rad_i(i) + 250);
        P_carga = act * (P_base + P_tx * al) + (1 - act) * P_sleep;
        E(i+1)  = min(max(E(i) + dt * (P_solar - P_carga), 0), E_max);
        alerta(i+1) = al;
        activo(i+1) = act;
    end
end
