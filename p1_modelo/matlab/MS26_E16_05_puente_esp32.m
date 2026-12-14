%% MS26_E16_05_puente_esp32.m
% Proyecto: Sistema de Inteligencia Artificial Embebida para la Prediccion
%           Temprana de PM2.5 en Nodos Sensores Autonomos (MS26_E16)
% Proposito: Puente de validacion hacia ESP32:
%            1) Exportar serie sintetica horaria (7 dias, 168 h) compatible
%               con el esquema de entrenamiento/inferencia TinyML.
%            2) Leer tabla real esp32_hil_comparison.csv (solo lectura) y
%               cuantificar E_inf vs E_tx (LoRaWAN) para validar E_inf << E_tx.
%            3) Exportar V2_puente_esp32_energia.png y presupuesto_esp32.csv.
% Nota: Datos ambientales/bateria son [SINTETICO]; latencias HIL son reales.

clear; clc; close all;
baseDir = fileparts(fileparts(fileparts(mfilename('fullpath'))));
realDir = fullfile(baseDir, 'data', 'reales');
figDir  = fullfile(baseDir, 'p2_atlas', 'laminas');

simMat = fullfile(realDir, 'resultados_simulink_3ventanas.mat');
hilCsv = '/home/tensei/Proyectos/modeling_temperature/results/tables/esp32_hil_comparison.csv';

if ~exist(simMat, 'file')
    error('No se encontro %s. Ejecute primero MS26_E16_02_build_simulink.m', simMat);
end
load(simMat, 'resSim', 'p');

%% 1. Exportar ventana real horaria de 7 dias (R2 UNIMAG Humeda)
r2 = resSim{2};
w2 = r2.w;
t_hr      = w2.t_h;
C_hr      = interp1(r2.t, r2.C, t_hr);
y_hr      = interp1(r2.t, r2.y_opt, t_hr);
V_hr      = interp1(r2.t, r2.V_bat, t_hr);
SoC_hr    = interp1(r2.t, r2.SoC, t_hr);
alerta_hr = round(interp1(r2.t, r2.alerta, t_hr, 'nearest'));
ell_hr    = round(interp1(r2.t, r2.ell, t_hr, 'nearest'));

hr_day = mod(t_hr + hour(w2.t_start), 24);
sin_hr = sin(2*pi*hr_day/24);
cos_hr = cos(2*pi*hr_day/24);

T_real = table(t_hr, w2.pm25, C_hr, y_hr, w2.temp_c, w2.rh_pct, w2.vviento_ms, ...
    sin_hr, cos_hr, w2.rglobal_wm2, V_hr, SoC_hr, alerta_hr, ell_hr, ...
    'VariableNames', {'t_h', 'pm25_sisaire', 'pm25_nodo', 'pm25_optico', 'temp_c', 'rh_pct', ...
                      'vviento_ms', 'sin_hour', 'cos_hour', 'rglobal_wm2', 'v_bat', 'soc', 'alerta_lora', 'bms_activo'});
outCsv = fullfile(realDir, 'ventana_real_unimag_7d.csv');
writetable(T_real, outCsv);
fprintf('Ventana real 7d exportada en: %s (%d filas)\n', outCsv, height(T_real));

%% 2. Puente energetico con tabla HIL real de ESP32
if ~exist(hilCsv, 'file')
    error('No se encontro tabla HIL: %s', hilCsv);
end
T_hil = readtable(hilCsv);

% Parametros electricos de referencia [SUPUESTO]
V_mcu    = 3.30;   % Voltaje logico ESP32 [V]
I_mcu    = 0.045;  % Corriente activa promedio durante inferencia [A]
I_lora   = 0.100;  % Corriente TX LoRaWAN +14/+17 dBm [A]
t_tx     = 0.150;  % Tiempo en aire (ToA) paquete LoRaWAN [s]
E_tx_mJ  = V_mcu * I_lora * t_tx * 1e3; % 49.5 mJ por transmision

E_inf_s3_uJ      = V_mcu * I_mcu * T_hil.lat_us_esp32_s3;      % uJ (A * V * us = uJ)
E_inf_classic_uJ = V_mcu * I_mcu * T_hil.lat_us_esp32_classic;
E_inf_c3_uJ      = V_mcu * I_mcu * T_hil.lat_us_esp32_c3;
ratio_tx_inf_s3  = (E_tx_mJ * 1e3) ./ E_inf_s3_uJ;

T_budget = table(T_hil.model, T_hil.precision, T_hil.mae_esp32_s3, ...
    T_hil.lat_us_esp32_s3, E_inf_s3_uJ, E_inf_classic_uJ, E_inf_c3_uJ, ratio_tx_inf_s3, ...
    'VariableNames', {'model', 'precision', 'mae_hil', 'lat_us_s3', ...
                      'E_inf_s3_uJ', 'E_inf_classic_uJ', 'E_inf_c3_uJ', 'ratio_Etx_sobre_Einf_s3'});
budgetCsv = fullfile(realDir, 'presupuesto_esp32.csv');
writetable(T_budget, budgetCsv);
fprintf('Presupuesto energetico ESP32 guardado en: %s\n', budgetCsv);

% Resumen por consola para modelos clave int8 en ESP32-S3
idx_int8 = strcmp(T_budget.precision, 'int8');
fprintf('\n=== PUENTE ESP32-S3 (int8) vs TRANSMISION LoRaWAN (E_tx = %.2f mJ [SUPUESTO]) ===\n', E_tx_mJ);
sub = T_budget(idx_int8, :);
for r = 1:height(sub)
    fprintf('  %-16s | MAE=%.4f | lat=%.2f us | E_inf=%.2f uJ | E_tx/E_inf = %.0fx\n', ...
        sub.model{r}, sub.mae_hil(r), sub.lat_us_s3(r), sub.E_inf_s3_uJ(r), sub.ratio_Etx_sobre_Einf_s3(r));
end

%% 3. Figura V2: Frontera MAE vs Energia de Inferencia en ESP32-S3
figV2 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1250, 560]);
try theme(figV2, 'light'); catch; end
tiledlayout(1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
precs = {'fp32', 'int16', 'int8'};
cols  = [0.2 0.45 0.8; 0.1 0.65 0.4; 0.85 0.35 0.1];
for k = 1:3
    m = strcmp(T_budget.precision, precs{k});
    semilogx(T_budget.E_inf_s3_uJ(m), T_budget.mae_hil(m), 'o', ...
        'Color', cols(k,:), 'MarkerFaceColor', cols(k,:), 'MarkerSize', 6); hold on;
end
xline(E_tx_mJ*1e3, '--k', sprintf('E_{tx} LoRaWAN = %.1f mJ', E_tx_mJ), 'LineWidth', 1.5, 'LabelVerticalAlignment', 'middle', 'LabelHorizontalAlignment', 'left');
grid on; box on;
xlabel('Energia de Inferencia ESP32-S3 [\muJ] (escala log)');
ylabel('MAE HIL [\mug/m^3]');
title('Exactitud vs Costo Energetico de Inferencia (E_{inf} << E_{tx})');
legend(precs, 'Location', 'northeast');

nexttile;
% Comparativa de barras horizontales para modelos int8
[lat_sorted, ord] = sort(sub.lat_us_s3, 'ascend');
names_sorted = sub.model(ord);
barh(categorical(names_sorted, names_sorted), sub.E_inf_s3_uJ(ord), 'FaceColor', [0.15 0.55 0.45]);
set(gca, 'XScale', 'log', 'TickLabelInterpreter', 'none');
grid on; box on;
xlabel('Energia por Inferencia en ESP32-S3 (int8) [\muJ]');
title('Costo Energetico por Modelo Cuantizado (int8)');

sgtitle('Puente de Validacion Hardware-in-the-Loop (ESP32-S3): Justificacion Energetica de TinyML por Eventos', ...
    'FontSize', 12, 'FontWeight', 'bold');
exportgraphics(figV2, fullfile(figDir, 'V2_puente_esp32_energia.png'), 'Resolution', 300);
close(figV2);
fprintf('Script 05 completado con exito.\n');
