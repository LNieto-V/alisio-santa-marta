%% Modelo Semilla V0: Simulación Integrada en MATLAB y Simulink con Datos Reales
% *Proyecto:* Sistema de Inteligencia Artificial Embebida para la Predicción
% Temprana de PM2.5 en Nodos Sensores Autónomos (`MS26_S16`)
%
% Este Live Script integra todo el flujo de simulación en un solo lugar:
% carga los datos horarios reales de Santa Marta (estación `UNIMAG` de
% SISAIRE), calcula el sesgo óptico por humedad, ejecuta el balance en
% MATLAB puro, corre los dos modelos autocontenidos de Simulink
% (`02_Simulink_Minimo.slx` y `03_Simulink_Completo.slx`) y cruza los
% resultados con el consumo real medido en un ESP32-S3.

%% 1. Cargar datos reales de Santa Marta (UNIMAG)
clear; clc; close all;
csvWin = resolver_archivo('datos', 'ventana_real_unimag_7d.csv');
csvEsp = resolver_archivo('datos', 'presupuesto_esp32.csv');

T = readtable(csvWin);
t_h   = T.t_h;           % Tiempo [h]
pm_ok = T.pm25_sisaire;  % PM2.5 real de referencia [ug/m^3]
rh    = T.rh_pct;        % Humedad relativa [%]
rad   = T.rglobal_wm2;   % Radiacion solar [W/m^2]

fprintf('Datos reales cargados (%d horas): PM2.5 medio = %.2f ug/m^3, RH>=85%% en %.1f%% de las horas.\n', ...
    height(T), mean(pm_ok), 100*mean(rh >= 85));

%% 2. Cómo la humedad nocturna infla la lectura óptica (ley kappa-Köhler)
aw = min(max(rh / 100, 0), 0.97);
g_rh = ones(size(rh));
lo = rh < 85;
g_rh(lo)  = 1 + 0.15 * aw(lo);
g_rh(~lo) = 1 + (1.0 / 1.65) * 0.38 * aw(~lo) ./ (1 - aw(~lo));
y_opt = g_rh .* pm_ok;

figure('Color', 'w', 'Position', [100 100 880 330]);
try theme(gcf, 'light'); catch; end
plot(t_h, pm_ok, 'b-', 'LineWidth', 1.6); hold on;
plot(t_h, y_opt, 'r-', 'LineWidth', 1.3);
yline(35, '--k', 'Umbral 35 \mug/m^3', 'LabelHorizontalAlignment', 'left');
grid on; box on; xlim([0 168]);
xlabel('Tiempo [h]'); ylabel('PM_{2.5} [\mug/m^3]');
title('Efecto de la humedad nocturna sobre el sensor óptico (UNIMAG, 7 días reales)');
legend({'PM_{2.5} real (SISAIRE)', 'Lectura óptica y_{opt}'}, 'Location', 'northwest');

%% 3. Simulación integrada: MATLAB puro + Simulink mínimo + Simulink completo
% Comparamos el balance de un tanque en MATLAB puro (Euler, dt=0.05 h)
% frente a los modelos Simulink autocontenidos.
[t_mat, E_mat, al_mat, ~] = simular_bateria_simple(t_h, y_opt, rad, 35.0, 0.05);

slxMin  = resolver_archivo('matlab', '02_Simulink_Minimo.slx');
slxFull = resolver_archivo('matlab', '03_Simulink_Completo.slx');

load_system(slxMin);
outMin = sim('02_Simulink_Minimo', 'ReturnWorkspaceOutputs', 'on');
t_smin = outMin.tout;
E_smin = outMin.yout{1}.Values.Data;
close_system('02_Simulink_Minimo', 0);

load_system(slxFull);
outFull = sim('03_Simulink_Completo', 'ReturnWorkspaceOutputs', 'on');
t_sfull = outFull.tout;
soc_full = outFull.yout{4}.Values.Data * 100;
close_system('03_Simulink_Completo', 0);

rmse_min = sqrt(mean((interp1(t_smin, E_smin, t_mat) - E_mat).^2));
fprintf('Comparacion MATLAB puro vs Simulink minimo: RMSE = %.4e Wh\n', rmse_min);

figure('Color', 'w', 'Position', [100 100 880 350]);
try theme(gcf, 'light'); catch; end
plot(t_mat, 100 * E_mat / 12.0, 'b-', 'LineWidth', 1.8); hold on;
plot(t_smin, 100 * E_smin / 12.0, 'r--', 'LineWidth', 1.4);
plot(t_sfull, soc_full, 'Color', [0.1 0.6 0.3], 'LineWidth', 1.4);
grid on; box on; xlim([0 168]); ylim([45 105]);
xlabel('Tiempo [h]'); ylabel('Estado de carga [%]');
title('Integración MATLAB + Simulink Mínimo (1 tanque) + Simulink Completo (KiBaM)');
legend({'MATLAB puro (Euler)', 'Simulink mínimo (ode45)', 'Simulink completo KiBaM'}, 'Location', 'southwest');

%% 4. Sensibilidad al umbral de alerta (25, 35 y 45 ug/m^3) y chequeo de paso
umbrales = [25, 35, 45];
E_min_pct = zeros(size(umbrales));
pct_alerta = zeros(size(umbrales));
for k = 1:length(umbrales)
    [~, Ek, alk, ~] = simular_bateria_simple(t_h, y_opt, rad, umbrales(k), 0.05);
    E_min_pct(k)  = min(100 * Ek / 12.0);
    pct_alerta(k) = 100 * mean(alk > 0.5);
end
T_umbrales = table(umbrales', E_min_pct', pct_alerta', ...
    'VariableNames', {'Umbral_ug_m3', 'Bateria_Min_pct', 'Tiempo_en_Alerta_pct'});
disp(T_umbrales);

[t1, E1] = simular_bateria_simple(t_h, y_opt, rad, 35.0, 0.05);
[t2, E2] = simular_bateria_simple(t_h, y_opt, rad, 35.0, 0.01);
fprintf('Chequeo de paso (dt=0.05h vs 0.01h): diferencia maxima = %.4e Wh\n', ...
    max(abs(E1 - interp1(t2, E2, t1))));

%% 5. Puente energético real con ESP32-S3 (int8 vs LoRaWAN)
T_esp = readtable(csvEsp);
sub = T_esp(strcmp(T_esp.precision, 'int8') & ismember(T_esp.model, {'DLinear', 'MLP', 'TinyGRU', 'TinyLSTM'}), ...
    {'model', 'mae_hil', 'lat_us_s3', 'E_inf_s3_uJ', 'ratio_Etx_sobre_Einf_s3'});
disp(sub);

%% Funciones locales auxiliares
function p = resolver_archivo(subcarpeta, fname)
    baseRepo = '/home/tensei/Proyectos/latex/05_asistencia_magma/MS26_S16_Entrega_V0';
    candidatos = {};
    try
        af = matlab.desktop.editor.getActiveFilename;
        if ~isempty(af)
            candidatos{end+1} = fullfile(fileparts(af), '..', subcarpeta, fname);
            candidatos{end+1} = fullfile(fileparts(af), fname);
        end
    catch
    end
    candidatos{end+1} = fullfile(pwd, subcarpeta, fname);
    candidatos{end+1} = fullfile(pwd, '..', subcarpeta, fname);
    candidatos{end+1} = fullfile(fileparts(mfilename('fullpath')), '..', subcarpeta, fname);
    candidatos{end+1} = fullfile(baseRepo, subcarpeta, fname);

    for k = 1:length(candidatos)
        if exist(candidatos{k}, 'file') == 2
            p = candidatos{k};
            return;
        end
    end
    error('No se encontro %s/%s.', subcarpeta, fname);
end

function [t, E, alerta, activo] = simular_bateria_simple(t_h, y_opt, rad, theta_al, dt)
    E_max = 12.0; P_base = 0.04; P_tx = 0.33; P_sleep = 0.002;
    t = (0:dt:168)'; N = length(t);
    y_i = interp1(t_h, y_opt, t); rad_i = interp1(t_h, rad, t);
    E = zeros(N, 1); E(1) = 0.70 * E_max;
    alerta = zeros(N, 1); activo = ones(N, 1);

    for i = 1:N-1
        if alerta(i) == 0 && y_i(i) >= theta_al, al = 1;
        elseif alerta(i) == 1 && y_i(i) <= (theta_al - 3), al = 0;
        else, al = alerta(i);
        end

        soc = E(i) / E_max;
        if activo(i) == 1 && soc <= 0.20, act = 0;
        elseif activo(i) == 0 && soc >= 0.40, act = 1;
        else, act = activo(i);
        end

        P_solar = 0.90 * rad_i(i) / (rad_i(i) + 250);
        P_carga = act * (P_base + P_tx * al) + (1 - act) * P_sleep;
        E(i+1)  = min(max(E(i) + dt * (P_solar - P_carga), 0), E_max);
        alerta(i+1) = al; activo(i+1) = act;
    end
end
