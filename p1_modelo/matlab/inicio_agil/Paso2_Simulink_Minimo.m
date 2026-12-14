%% Paso2_Simulink_Minimo.m
% Proposito: Construir el Simulink mas simple posible (solo bloques basicos,
%            sin MATLAB Function ni subsistemas complejos) equivalente al
%            modelo de un tanque del Live Script Paso 1, y compararlo con
%            el codigo MATLAB puro.

clear; clc; close all;
baseDir = fileparts(mfilename('fullpath'));
evDir   = fullfile(baseDir, 'evidencias');
if ~exist(evDir, 'dir'), mkdir(evDir); end

csvPath = fullfile(fileparts(fileparts(fileparts(baseDir))), 'data', 'reales', 'ventana_real_unimag_7d.csv');
T = readtable(csvPath);

t_h   = T.t_h;
pm_ok = T.pm25_sisaire;
rh    = T.rh_pct;
rad   = T.rglobal_wm2;

aw = min(max(rh / 100, 0), 0.97);
g_rh = ones(size(rh));
lo = rh < 85;
g_rh(lo)  = 1 + 0.15 * aw(lo);
g_rh(~lo) = 1 + (1.0 / 1.65) * 0.38 * aw(~lo) ./ (1 - aw(~lo));
y_opt   = g_rh .* pm_ok;
P_solar = 0.90 * rad ./ (rad + 250);

modelName = 'Paso2_Simulink_Minimo';
slxPath   = fullfile(baseDir, [modelName '.slx']);
if bdIsLoaded(modelName), close_system(modelName, 0); end
if exist(slxPath, 'file'), delete(slxPath); end

%% 1. Construir Simulink minimo con bloques estandar
new_system(modelName);
open_system(modelName);
set_param(modelName, 'Solver', 'ode45', 'StopTime', '168', 'MaxStep', '0.05');

% Guardar entradas reales en el Model Workspace interno (autocontenido)
hws = get_param(modelName, 'ModelWorkspace');
hws.DataSource = 'Model File';
hws.assignin('ts_yopt',   timeseries(y_opt, t_h));
hws.assignin('ts_Psolar', timeseries(P_solar, t_h));

% Bloques de entrada
add_block('simulink/Sources/From Workspace', [modelName '/Lectura_Optica_in'], ...
    'VariableName', 'ts_yopt', 'Interpolate', 'on', 'Position', [40, 60, 140, 90]);
add_block('simulink/Sources/From Workspace', [modelName '/P_solar_in'], ...
    'VariableName', 'ts_Psolar', 'Interpolate', 'on', 'Position', [40, 170, 140, 200]);

% Rele de alerta LoRaWAN (35 / 32 ug/m^3)
add_block('simulink/Discontinuities/Relay', [modelName '/Relay_Alerta'], ...
    'OnSwitchValue', '35', 'OffSwitchValue', '32', ...
    'OnOutputValue', '1', 'OffOutputValue', '0', 'Position', [210, 60, 250, 90]);

% Potencias: P_tx = 0.33 W, P_base = 0.04 W
add_block('simulink/Math Operations/Gain', [modelName '/Gain_Ptx'], ...
    'Gain', '0.33', 'Position', [310, 58, 365, 92]);
add_block('simulink/Sources/Constant', [modelName '/P_base'], ...
    'Value', '0.04', 'Position', [210, 125, 250, 155]);

% Balance de energia: dE/dt = P_solar - P_base - P_tx*alerta
add_block('simulink/Math Operations/Sum', [modelName '/Balance_Energia'], ...
    'Inputs', '+--', 'Position', [420, 110, 450, 180]);

% Integrador saturado entre 0 y 12 Wh (inicial 8.4 Wh = 70%)
add_block('simulink/Continuous/Integrator', [modelName '/Bateria_Wh'], ...
    'InitialCondition', '8.4', 'LimitOutput', 'on', ...
    'LowerSaturationLimit', '0', 'UpperSaturationLimit', '12', ...
    'Position', [510, 128, 550, 162]);

% Salidas y Scope
add_block('simulink/Sinks/Out1', [modelName '/Out_E'], 'Position', [630, 135, 660, 155]);
add_block('simulink/Sinks/Out1', [modelName '/Out_alerta'], 'Position', [630, 25, 660, 45]);
add_block('simulink/Sinks/Scope', [modelName '/Scope_Bateria'], 'Position', [630, 185, 660, 215]);

add_line(modelName, 'Lectura_Optica_in/1', 'Relay_Alerta/1');
add_line(modelName, 'Relay_Alerta/1', 'Gain_Ptx/1');
add_line(modelName, 'Relay_Alerta/1', 'Out_alerta/1');
add_line(modelName, 'P_solar_in/1', 'Balance_Energia/1');
add_line(modelName, 'P_base/1', 'Balance_Energia/2');
add_line(modelName, 'Gain_Ptx/1', 'Balance_Energia/3');
add_line(modelName, 'Balance_Energia/1', 'Bateria_Wh/1');
add_line(modelName, 'Bateria_Wh/1', 'Out_E/1');
add_line(modelName, 'Bateria_Wh/1', 'Scope_Bateria/1');

Simulink.BlockDiagram.arrangeSystem(modelName);
save_system(modelName, slxPath);
fprintf('Simulink minimo guardado en: %s\n', slxPath);

%% 2. Exportar diagrama del Simulink minimo (300 DPI)
diagPng = fullfile(evDir, 'Paso2_Diagrama_Simulink_Minimo.png');
print(['-s' modelName], '-dpng', '-r300', diagPng);

%% 3. Simular y comparar contra MATLAB puro (Euler dt = 0.05 h)
simOut = sim(modelName, 'ReturnWorkspaceOutputs', 'on');
t_slx = simOut.tout;
E_slx = simOut.yout{1}.Values.Data;

dt = 0.05;
t_mat = (0:dt:168)';
y_i = interp1(t_h, y_opt, t_mat);
Ps_i = interp1(t_h, P_solar, t_mat);
E_mat = zeros(size(t_mat)); E_mat(1) = 8.4;
al = 0;
for i = 1:length(t_mat)-1
    if al == 0 && y_i(i) >= 35, al = 1;
    elseif al == 1 && y_i(i) <= 32, al = 0;
    end
    E_mat(i+1) = min(max(E_mat(i) + dt * (Ps_i(i) - 0.04 - 0.33*al), 0), 12);
end

E_slx_i = interp1(t_slx, E_slx, t_mat);
rmse_wh = sqrt(mean((E_slx_i - E_mat).^2));
fprintf('Comparacion MATLAB puro vs Simulink minimo: RMSE = %.4e Wh\n', rmse_wh);

fig = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 920 420]);
try theme(fig, 'light'); catch; end
plot(t_mat, 100*E_mat/12, 'b-', 'LineWidth', 1.8); hold on;
plot(t_slx, 100*E_slx/12, 'r--', 'LineWidth', 1.4);
grid on; box on; xlim([0 168]); ylim([45 105]);
xlabel('Tiempo [h]'); ylabel('Batería [%]');
title(sprintf('MATLAB Puro vs. Simulink Mínimo (RMSE = %.2e Wh)', rmse_wh));
legend({'MATLAB puro (Euler)', 'Simulink mínimo (ode45)'}, 'Location', 'southwest');
exportgraphics(fig, fullfile(evDir, 'Paso2_Comparacion_MATLAB_vs_Simulink.png'), 'Resolution', 300);
close(fig);
close_system(modelName, 0);
fprintf('Paso 2 completado con exito.\n');
