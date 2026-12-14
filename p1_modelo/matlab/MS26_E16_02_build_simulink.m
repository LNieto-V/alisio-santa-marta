%% MS26_E16_02_build_simulink.m
% Proyecto: Sistema de Inteligencia Artificial Embebida para la Prediccion
%           Temprana de PM2.5 en Nodos Sensores Autonomos (MS26_E16)
% Proposito: Construir programaticamente el modelo Simulink autocontenido
%            simulink/MS26_E16_Nodo_PM25_Semilla.slx usando el Model
%            Workspace interno (sin depender del Base Workspace), simular
%            3 ventanas reales de 7 dias (R1, R2 UNIMAG; R3 TAYRONA),
%            verificar contra ode45 y exportar A0, A5 y V1 (300 DPI).

clear; clc; close all;
baseDir = fileparts(fileparts(fileparts(mfilename('fullpath'))));
slxDir  = fullfile(baseDir, 'p1_modelo', 'simulink');
figDir  = fullfile(baseDir, 'p2_atlas', 'laminas');
realDir = fullfile(baseDir, 'data', 'reales');
if ~exist(slxDir, 'dir'), mkdir(slxDir); end
if ~exist(figDir, 'dir'), mkdir(figDir); end

calMat = fullfile(realDir, 'datos_calibrados_MS26_E16.mat');
if ~exist(calMat, 'file')
    error('No se encontro %s. Ejecute primero MS26_E16_00_datos_y_entrenamiento.m', calMat);
end
load(calMat, 'ventanas', 'p_cal');

modelName = 'MS26_E16_Nodo_PM25_Semilla';
slxPath   = fullfile(slxDir, [modelName '.slx']);

if bdIsLoaded(modelName)
    close_system(modelName, 0);
end
if exist(slxPath, 'file')
    delete(slxPath);
end

%% 1. Parametros calibrados (microambiente desde UNIMAG + KiBaM/LoRaWAN nominal)
p.a       = 0.35;                              % Tasa ventilacion calibrada [h^-1]
p.kd      = max(p_cal.akd - p.a, 0.05);        % Tasa deposicion complementaria [h^-1]
p.P       = 0.90;                              % Factor penetracion carcasa sensor [-]
p.rho_w   = 1.00;                              % Densidad agua [g/cm^3]
p.rho_p   = 1.65;                              % Densidad particula [g/cm^3]
p.kappa   = 0.38;                              % Parametro higroscopico kappa [-]
p.alpha_l = 0.15;                              % Pendiente lineal RH < 85% [-]
p.RH_sw   = 85.0;                              % Umbral de conmutacion optica [%]
p.Q_max   = 3.50;                              % Capacidad KiBaM [Ah]
p.c_kibam = 0.65;                              % Fraccion pozo disponible [-]
p.k_kibam = 0.25;                              % Conductancia interna [h^-1]
p.V_min   = 3.00;                              % Voltaje minimo [V]
p.V_max   = 4.20;                              % Voltaje maximo [V]
p.I_max   = 0.28;                              % Corriente maxima panel solar [A]
p.G_half  = 250.0;                             % Irradiancia semisaturacion [W/m^2]
p.I_base  = 0.012;                             % Corriente base nodo activo [A]
p.I_tx    = 0.100;                             % Corriente alerta LoRaWAN [A]
p.I_sleep = 0.0005;                            % Corriente deep sleep [A]
p.theta_al= 35.0;                              % Umbral alerta LoRaWAN [ug/m^3]
p.d_theta = 3.0;                               % Banda histeresis alerta [ug/m^3]
p.V_low   = 3.30;                              % Umbral corte BMS [V]
p.V_high  = 3.65;                              % Umbral reconexion BMS [V]
p.C0      = ventanas{2}.pm25(1);               % Condicion inicial real R2 [ug/m^3]
p.SoC0    = 0.70;                              % Estado de carga inicial [-]

%% 2. Construccion programatica del modelo Simulink autocontenido
new_system(modelName);
open_system(modelName);

set_param(modelName, ...
    'Solver', 'ode45', ...
    'StopTime', '168', ...
    'MaxStep', '0.02', ...
    'RelTol', '1e-7', ...
    'AbsTol', '1e-9');

% Configurar Model Workspace interno (autocontenido en el .slx)
hws = get_param(modelName, 'ModelWorkspace');
hws.DataSource = 'Model File';

w_def = ventanas{2}; % Escenario por defecto: R2 UNIMAG Humeda Costera
hws.assignin('p', p);
hws.assignin('ts_Cout', timeseries(w_def.pm25, w_def.t_h));
hws.assignin('ts_s',    timeseries(zeros(size(w_def.t_h)), w_def.t_h));
hws.assignin('ts_RH',   timeseries(w_def.rh_pct, w_def.t_h));
hws.assignin('ts_G',    timeseries(w_def.rglobal_wm2, w_def.t_h));

% Bloques de entrada (From Workspace lee desde Model Workspace)
add_block('simulink/Sources/From Workspace', [modelName '/C_out_in'], ...
    'VariableName', 'ts_Cout', 'Interpolate', 'on', 'Position', [40, 40, 140, 70]);
add_block('simulink/Sources/From Workspace', [modelName '/s_in'], ...
    'VariableName', 'ts_s', 'Interpolate', 'on', 'Position', [40, 100, 140, 130]);
add_block('simulink/Sources/From Workspace', [modelName '/RH_in'], ...
    'VariableName', 'ts_RH', 'Interpolate', 'on', 'Position', [40, 200, 140, 230]);
add_block('simulink/Sources/From Workspace', [modelName '/G_in'], ...
    'VariableName', 'ts_G', 'Interpolate', 'on', 'Position', [40, 320, 140, 350]);

% Subsistema 1: Microambiente (Nazaroff ODE)
add_block('simulink/Math Operations/Gain', [modelName '/Gain_Pa'], ...
    'Gain', 'p.P * p.a', 'Position', [200, 38, 260, 72]);
add_block('simulink/Math Operations/Sum', [modelName '/Sum_C'], ...
    'Inputs', '++-', 'Position', [310, 60, 340, 130]);
add_block('simulink/Continuous/Integrator', [modelName '/Int_C'], ...
    'InitialCondition', 'p.C0', 'Position', [390, 78, 430, 112]);
add_block('simulink/Math Operations/Gain', [modelName '/Gain_loss'], ...
    'Gain', 'p.a + p.kd', 'Orientation', 'left', 'Position', [370, 145, 430, 175]);

add_line(modelName, 'C_out_in/1', 'Gain_Pa/1');
add_line(modelName, 'Gain_Pa/1', 'Sum_C/1');
add_line(modelName, 's_in/1', 'Sum_C/2');
add_line(modelName, 'Sum_C/1', 'Int_C/1');
add_line(modelName, 'Int_C/1', 'Gain_loss/1');
add_line(modelName, 'Gain_loss/1', 'Sum_C/3');

% Subsistema 2: Observacion optica higroscopica (Crilley et al. 2018)
blkOpt = [modelName '/Observacion_Optica'];
add_block('simulink/User-Defined Functions/MATLAB Function', blkOpt, ...
    'Position', [510, 120, 650, 195]);
rt = sfroot;
emChart = rt.find('-isa', 'Stateflow.EMChart', 'Path', blkOpt);
emChart.Script = sprintf([ ...
    'function [y_opt, g_rh] = fcn(C, RH)\n' ...
    'aw = min(max(RH / 100.0, 0.0), 0.97);\n' ...
    'if RH < 85.0\n' ...
    '    g_rh = 1.0 + 0.15 * aw;\n' ...
    'else\n' ...
    '    g_rh = 1.0 + (1.0 / 1.65) * 0.38 * aw / (1.0 - aw);\n' ...
    'end\n' ...
    'y_opt = g_rh * max(C, 0.0);\n']);

add_line(modelName, 'Int_C/1', 'Observacion_Optica/1');
add_line(modelName, 'RH_in/1', 'Observacion_Optica/2');

% Subsistema 3: Panel solar MPPT + Logica Hibrida (LoRaWAN + BMS)
blkPwr = [modelName '/Cosecha_y_Carga'];
add_block('simulink/User-Defined Functions/MATLAB Function', blkPwr, ...
    'Position', [210, 310, 340, 375]);
emPwr = rt.find('-isa', 'Stateflow.EMChart', 'Path', blkPwr);
emPwr.Script = sprintf([ ...
    'function I_harv = fcn(G)\n' ...
    'G_pos = max(G, 0.0);\n' ...
    'I_harv = 0.28 * G_pos / (G_pos + 250.0);\n']);
add_line(modelName, 'G_in/1', 'Cosecha_y_Carga/1');

add_block('simulink/Discontinuities/Relay', [modelName '/Relay_LoRa'], ...
    'OnSwitchValue', 'p.theta_al', 'OffSwitchValue', 'p.theta_al - p.d_theta', ...
    'OnOutputValue', '1', 'OffOutputValue', '0', ...
    'Position', [700, 125, 740, 155]);
add_line(modelName, 'Observacion_Optica/1', 'Relay_LoRa/1');

add_block('simulink/Discontinuities/Relay', [modelName '/Relay_BMS'], ...
    'OnSwitchValue', 'p.V_high', 'OffSwitchValue', 'p.V_low', ...
    'OnOutputValue', '1', 'OffOutputValue', '0', ...
    'Position', [700, 260, 740, 290]);

blkLoad = [modelName '/Calculo_Corriente_Carga'];
add_block('simulink/User-Defined Functions/MATLAB Function', blkLoad, ...
    'Position', [800, 190, 930, 265]);
emLoad = rt.find('-isa', 'Stateflow.EMChart', 'Path', blkLoad);
emLoad.Script = sprintf([ ...
    'function I_load = fcn(alerta, ell)\n' ...
    'if ell > 0.5\n' ...
    '    I_load = 0.012 + 0.100 * double(alerta > 0.5);\n' ...
    'else\n' ...
    '    I_load = 0.0005;\n' ...
    'end\n']);
add_line(modelName, 'Relay_LoRa/1', 'Calculo_Corriente_Carga/1');
add_line(modelName, 'Relay_BMS/1', 'Calculo_Corriente_Carga/2');

% Subsistema 4: Bateria KiBaM (separado para evitar lazo algebraico)
blkVSoc = [modelName '/Voltaje_SoC_KiBaM'];
add_block('simulink/User-Defined Functions/MATLAB Function', blkVSoc, ...
    'Position', [420, 415, 560, 480]);
emVSoc = rt.find('-isa', 'Stateflow.EMChart', 'Path', blkVSoc);
emVSoc.Script = sprintf([ ...
    'function [V_bat, soc] = fcn(q1, q2)\n' ...
    'Qmax = 3.50;\n' ...
    'soc = min(max((q1 + q2) / Qmax, 0.0), 1.0);\n' ...
    'V_bat = 3.00 + (4.20 - 3.00) * soc;\n']);

blkKiBaM = [modelName '/Bateria_KiBaM'];
add_block('simulink/User-Defined Functions/MATLAB Function', blkKiBaM, ...
    'Position', [420, 310, 560, 395]);
emKiBaM = rt.find('-isa', 'Stateflow.EMChart', 'Path', blkKiBaM);
emKiBaM.Script = sprintf([ ...
    'function [dq1, dq2] = fcn(q1, q2, I_harv, I_load)\n' ...
    'c = 0.65; k = 0.25; Qmax = 3.50;\n' ...
    'q_tot = q1 + q2;\n' ...
    'I_net = I_harv - I_load;\n' ...
    'if q_tot >= Qmax && I_net > 0\n' ...
    '    I_net = 0.0;\n' ...
    'elseif q_tot <= 0.0 && I_net < 0\n' ...
    '    I_net = 0.0;\n' ...
    'end\n' ...
    'dq1 = -(k/c)*q1 + (k/(1-c))*q2 + I_net;\n' ...
    'dq2 =  (k/c)*q1 - (k/(1-c))*q2;\n']);

add_block('simulink/Continuous/Integrator', [modelName '/Int_q1'], ...
    'InitialCondition', 'p.c_kibam * p.SoC0 * p.Q_max', 'Position', [600, 315, 635, 345]);
add_block('simulink/Continuous/Integrator', [modelName '/Int_q2'], ...
    'InitialCondition', '(1 - p.c_kibam) * p.SoC0 * p.Q_max', 'Position', [600, 370, 635, 400]);

add_line(modelName, 'Int_q1/1', 'Bateria_KiBaM/1');
add_line(modelName, 'Int_q2/1', 'Bateria_KiBaM/2');
add_line(modelName, 'Cosecha_y_Carga/1', 'Bateria_KiBaM/3');
add_line(modelName, 'Calculo_Corriente_Carga/1', 'Bateria_KiBaM/4');
add_line(modelName, 'Bateria_KiBaM/1', 'Int_q1/1');
add_line(modelName, 'Bateria_KiBaM/2', 'Int_q2/1');

add_line(modelName, 'Int_q1/1', 'Voltaje_SoC_KiBaM/1');
add_line(modelName, 'Int_q2/1', 'Voltaje_SoC_KiBaM/2');
add_line(modelName, 'Voltaje_SoC_KiBaM/1', 'Relay_BMS/1');

% Puertos de salida
add_block('simulink/Sinks/Out1', [modelName '/Out_C'], 'Position', [510, 65, 540, 85]);
add_block('simulink/Sinks/Out1', [modelName '/Out_y_opt'], 'Position', [700, 170, 730, 190]);
add_block('simulink/Sinks/Out1', [modelName '/Out_V_bat'], 'Position', [700, 415, 730, 435]);
add_block('simulink/Sinks/Out1', [modelName '/Out_SoC'], 'Position', [700, 460, 730, 480]);
add_block('simulink/Sinks/Out1', [modelName '/Out_alerta'], 'Position', [800, 125, 830, 145]);
add_block('simulink/Sinks/Out1', [modelName '/Out_ell'], 'Position', [800, 290, 830, 310]);
add_block('simulink/Sinks/Out1', [modelName '/Out_I_load'], 'Position', [960, 215, 990, 235]);

add_line(modelName, 'Int_C/1', 'Out_C/1');
add_line(modelName, 'Observacion_Optica/1', 'Out_y_opt/1');
add_line(modelName, 'Voltaje_SoC_KiBaM/1', 'Out_V_bat/1');
add_line(modelName, 'Voltaje_SoC_KiBaM/2', 'Out_SoC/1');
add_line(modelName, 'Relay_LoRa/1', 'Out_alerta/1');
add_line(modelName, 'Relay_BMS/1', 'Out_ell/1');
add_line(modelName, 'Calculo_Corriente_Carga/1', 'Out_I_load/1');

Simulink.BlockDiagram.arrangeSystem(modelName);
save_system(modelName, slxPath);
fprintf('Modelo Simulink autocontenido guardado en: %s\n', slxPath);

%% 3. Exportar A0: Diagrama de bloques Simulink (300 DPI)
a0Path = fullfile(figDir, 'A0_diagrama_simulink.png');
try
    print(['-s' modelName], '-dpng', '-r300', a0Path);
catch ME
    warning('print -s fallo (%s), intentando createSnapshot...', ME.message);
    Simulink.BlockDiagram.createSnapshot(modelName, a0Path);
end

%% 4. Ejecutar 3 ventanas reales de 7 dias (168 h)
titulos = { ...
    'R1: UNIMAG Seca (09-16 Abr 2024)', ...
    'R2: UNIMAG Humeda (05-12 Jun 2024)', ...
    'R3: TAYRONA Externa (09-16 Jun 2024)'};

resSim = cell(1, 3);
for k = 1:3
    w = ventanas{k};
    p_k = p;
    p_k.C0 = w.pm25(1);
    if k == 3
        p_k.SoC0 = 0.34; % Prueba de arranque bajo umbral V_HIGH en ventana externa
    else
        p_k.SoC0 = 0.70;
    end

    C_out_vec = w.pm25;
    s_vec     = zeros(size(w.t_h));
    RH_vec    = w.rh_pct;
    G_vec     = w.rglobal_wm2;

    hws.assignin('p', p_k);
    hws.assignin('ts_Cout', timeseries(C_out_vec, w.t_h));
    hws.assignin('ts_s',    timeseries(s_vec, w.t_h));
    hws.assignin('ts_RH',   timeseries(RH_vec, w.t_h));
    hws.assignin('ts_G',    timeseries(G_vec, w.t_h));

    simOut = sim(modelName, 'ReturnWorkspaceOutputs', 'on');
    t_sim  = simOut.tout;
    yout   = simOut.yout;

    resSim{k}.w      = w;
    resSim{k}.nombre = titulos{k};
    resSim{k}.p_k    = p_k;
    resSim{k}.t      = t_sim;
    resSim{k}.C      = yout{1}.Values.Data;
    resSim{k}.y_opt  = yout{2}.Values.Data;
    resSim{k}.V_bat  = yout{3}.Values.Data;
    resSim{k}.SoC    = yout{4}.Values.Data;
    resSim{k}.alerta = yout{5}.Values.Data;
    resSim{k}.ell    = yout{6}.Values.Data;
    resSim{k}.I_load = yout{7}.Values.Data;
    resSim{k}.RH_g   = interp1(w.t_h, RH_vec, t_sim);
    resSim{k}.G_g    = interp1(w.t_h, G_vec, t_sim);

    fprintf('%s -> V_min=%.3f V, V_max=%.3f V, Activo=%.1f%%, Alertas=%.1f%%\n', ...
        titulos{k}, min(resSim{k}.V_bat), max(resSim{k}.V_bat), ...
        100*mean(resSim{k}.ell > 0.5), 100*mean(resSim{k}.alerta > 0.5));
end

% Restaurar R2 como escenario por defecto en el Model Workspace y guardar
w_def = ventanas{2};
p_def = p; p_def.C0 = w_def.pm25(1); p_def.SoC0 = 0.70;
hws.assignin('p', p_def);
hws.assignin('ts_Cout', timeseries(w_def.pm25, w_def.t_h));
hws.assignin('ts_s',    timeseries(zeros(size(w_def.t_h)), w_def.t_h));
hws.assignin('ts_RH',   timeseries(w_def.rh_pct, w_def.t_h));
hws.assignin('ts_G',    timeseries(w_def.rglobal_wm2, w_def.t_h));
save_system(modelName, slxPath);

%% 5. Verificacion cruzada Simulink vs ode45 (Ventana real R2)
r2 = resSim{2};
[t_ode, X_ode, y_ode, V_ode] = solve_ode45_hybrid(r2.w.t_h, r2.w.pm25, zeros(size(r2.w.t_h)), r2.w.rh_pct, r2.w.rglobal_wm2, r2.p_k);

C_sim_i = interp1(r2.t, r2.C, t_ode);
y_sim_i = interp1(r2.t, r2.y_opt, t_ode);
V_sim_i = interp1(r2.t, r2.V_bat, t_ode);

rmse_C = sqrt(mean((C_sim_i - X_ode(:,1)).^2));
mae_C  = mean(abs(C_sim_i - X_ode(:,1)));
rmse_y = sqrt(mean((y_sim_i - y_ode).^2));
rmse_V = sqrt(mean((V_sim_i - V_ode).^2));
mae_V  = mean(abs(V_sim_i - V_ode));

fprintf('\n=== VERIFICACION CRUZADA SIMULINK vs ODE45 (R2 UNIMAG Humeda) ===\n');
fprintf('  RMSE(C)     = %.4e ug/m^3 | MAE(C) = %.4e ug/m^3\n', rmse_C, mae_C);
fprintf('  RMSE(y_opt) = %.4e ug/m^3\n', rmse_y);
fprintf('  RMSE(V_bat) = %.4e V       | MAE(V) = %.4e V\n', rmse_V, mae_V);

%% 6. Figura A5: Galeria de regimenes Simulink (3 ventanas reales x 3 paneles)
figA5 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1400, 950]);
try theme(figA5, 'light'); catch; end
tiledlayout(3, 3, 'TileSpacing', 'compact', 'Padding', 'compact');

for k = 1:3
    r = resSim{k};
    nexttile;
    plot(r.t, r.C, 'Color', [0.15 0.45 0.75], 'LineWidth', 1.4); hold on;
    plot(r.t, r.y_opt, 'Color', [0.85 0.33 0.10], 'LineWidth', 1.2);
    yline(p.theta_al, '--k', 'LineWidth', 1.0);
    grid on; box on; xlim([0 168]);
    ylabel('PM_{2.5} [\mug/m^3]');
    title(r.nombre, 'FontWeight', 'bold', 'FontSize', 10);
    if k == 1
        legend({'C_{nodo}', 'y_{optico}', '\theta_{alerta}'}, 'Location', 'northwest', 'FontSize', 8);
    end
    if k == 3, xlabel('Tiempo [h]'); end

    nexttile;
    plot(r.t, r.V_bat, 'Color', [0.10 0.60 0.35], 'LineWidth', 1.5); hold on;
    yline(p.V_low, '--r', 'V_{LOW}=3.30V', 'LabelHorizontalAlignment', 'left', 'FontSize', 8);
    yline(p.V_high, ':b', 'V_{HIGH}=3.65V', 'LabelHorizontalAlignment', 'left', 'FontSize', 8);
    grid on; box on; xlim([0 168]); ylim([2.95 4.28]);
    ylabel('V_{bat} [V]');
    title('Dinamica KiBaM y Proteccion BMS', 'FontSize', 10);
    if k == 3, xlabel('Tiempo [h]'); end

    nexttile;
    yyaxis left;
    stairs(r.t, r.ell, 'Color', [0.1 0.5 0.2], 'LineWidth', 1.4); hold on;
    stairs(r.t, 0.85*r.alerta, 'Color', [0.85 0.2 0.2], 'LineWidth', 1.1);
    ylim([-0.1 1.25]); ylabel('Estado Hibrido {0,1}');
    yyaxis right;
    plot(r.t, r.RH_g, 'Color', [0.4 0.4 0.7 0.6], 'LineWidth', 1.0);
    yline(85, ':k'); ylim([30 100]); ylabel('RH [%]');
    grid on; box on; xlim([0 168]);
    title('Conmutacion Hibrida (BMS / LoRaWAN)', 'FontSize', 10);
    if k == 1
        legend({'L_{BMS}', 'Alerta LoRa', 'RH [%]'}, 'Location', 'southwest', 'FontSize', 7.5);
    end
    if k == 3, xlabel('Tiempo [h]'); end
end
sgtitle('Atlas V0 — A5: Galeria de Regimenes en Simulink (Datos Reales SISAIRE 7 dias)', 'FontSize', 13, 'FontWeight', 'bold');
exportgraphics(figA5, fullfile(figDir, 'A5_galeria_regimenes_simulink.png'), 'Resolution', 300);
close(figA5);

%% 7. Figura V1: Verificacion Simulink vs ode45
figV1 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1200, 700]);
try theme(figV1, 'light'); catch; end
tiledlayout(2, 2, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
plot(r2.t, r2.C, 'b-', 'LineWidth', 1.6); hold on;
plot(t_ode, X_ode(:,1), 'r--', 'LineWidth', 1.2);
grid on; box on; xlim([0 168]);
xlabel('Tiempo [h]'); ylabel('C [\mug/m^3]');
title(sprintf('Concentracion PM_{2.5} (RMSE = %.2e)', rmse_C));
legend({'Simulink', 'ode45'}, 'Location', 'northwest');

nexttile;
plot(r2.t, r2.V_bat, 'b-', 'LineWidth', 1.6); hold on;
plot(t_ode, V_ode, 'r--', 'LineWidth', 1.2);
grid on; box on; xlim([0 168]);
xlabel('Tiempo [h]'); ylabel('V_{bat} [V]');
title(sprintf('Voltaje Bateria KiBaM (RMSE = %.2e V)', rmse_V));
legend({'Simulink', 'ode45'}, 'Location', 'southeast');

nexttile;
plot(t_ode, C_sim_i - X_ode(:,1), 'k-', 'LineWidth', 1.0);
grid on; box on; xlim([0 168]);
xlabel('Tiempo [h]'); ylabel('Error C [\mug/m^3]');
title('Residuo Simulink - ode45 (PM_{2.5})');

nexttile;
plot(t_ode, V_sim_i - V_ode, 'k-', 'LineWidth', 1.0);
grid on; box on; xlim([0 168]);
xlabel('Tiempo [h]'); ylabel('Error V [V]');
title('Residuo Simulink - ode45 (Voltaje)');

sgtitle('Verificacion Numerica Independiente: Simulink vs ode45 (Ventana Real R2 UNIMAG)', 'FontSize', 12, 'FontWeight', 'bold');
exportgraphics(figV1, fullfile(figDir, 'V1_verificacion_simulink_vs_ode45.png'), 'Resolution', 300);
close(figV1);

save(fullfile(realDir, 'resultados_simulink_3ventanas.mat'), 'resSim', 'p', 'rmse_C', 'mae_C', 'rmse_y', 'rmse_V', 'mae_V');
close_system(modelName, 0);
fprintf('Script 02 completado con exito.\n');

%% Funcion auxiliar: Integracion hibrida ode45 por segmentos
function [t_all, X_all, y_all, V_all] = solve_ode45_hybrid(t_grid, C_out_vec, s_vec, RH_vec, G_vec, p)
    X0 = [p.C0; p.c_kibam*p.SoC0*p.Q_max; (1-p.c_kibam)*p.SoC0*p.Q_max];
    ell = double((p.V_min + (p.V_max - p.V_min)*p.SoC0) >= p.V_high);
    alerta = 0;
    t_cur = t_grid(1);
    t_end = t_grid(end);

    t_all = []; X_all = []; y_all = []; V_all = [];
    while t_cur < t_end - 1e-9
        opts = odeset('RelTol', 1e-8, 'AbsTol', 1e-10, 'MaxStep', 0.02, ...
            'Events', @(t, x) hybrid_events(t, x, t_grid, RH_vec, p, ell, alerta));
        [t_seg, X_seg, te, xe, ie] = ode45(@(t, x) ode_rhs(t, x, t_grid, C_out_vec, s_vec, G_vec, p, ell, alerta), ...
            [t_cur, t_end], X0, opts);

        RH_seg = interp1(t_grid, RH_vec, t_seg);
        g_seg = arrayfun(@(rh) optical_gain(rh), RH_seg);
        y_seg = g_seg .* max(X_seg(:,1), 0);
        V_seg = p.V_min + (p.V_max - p.V_min) * min(max((X_seg(:,2)+X_seg(:,3))/p.Q_max, 0), 1);

        if isempty(t_all)
            t_all = t_seg; X_all = X_seg; y_all = y_seg; V_all = V_seg;
        else
            t_all = [t_all; t_seg(2:end)];
            X_all = [X_all; X_seg(2:end,:)];
            y_all = [y_all; y_seg(2:end)];
            V_all = [V_all; V_seg(2:end)];
        end

        if isempty(ie), break; end
        t_cur = te(end);
        X0 = xe(end,:)';
        ev = ie(end);
        if ev == 1, alerta = 1;
        elseif ev == 2, alerta = 0;
        elseif ev == 3, ell = 0;
        elseif ev == 4, ell = 1;
        end
    end
end

function dX = ode_rhs(t, x, t_grid, C_out_vec, s_vec, G_vec, p, ell, alerta)
    C_out = interp1(t_grid, C_out_vec, t);
    s_val = interp1(t_grid, s_vec, t);
    G_val = max(interp1(t_grid, G_vec, t), 0);

    dC = -(p.a + p.kd)*x(1) + p.P*p.a*C_out + s_val;
    I_harv = p.I_max * G_val / (G_val + p.G_half);
    if ell > 0.5
        I_load = p.I_base + p.I_tx * double(alerta > 0.5);
    else
        I_load = p.I_sleep;
    end
    I_net = I_harv - I_load;
    q_tot = x(2) + x(3);
    if q_tot >= p.Q_max && I_net > 0, I_net = 0; end
    if q_tot <= 0 && I_net < 0, I_net = 0; end

    dq1 = -(p.k_kibam/p.c_kibam)*x(2) + (p.k_kibam/(1-p.c_kibam))*x(3) + I_net;
    dq2 =  (p.k_kibam/p.c_kibam)*x(2) - (p.k_kibam/(1-p.c_kibam))*x(3);
    dX = [dC; dq1; dq2];
end

function [value, isterminal, direction] = hybrid_events(t, x, t_grid, RH_vec, p, ell, alerta)
    rh = interp1(t_grid, RH_vec, t);
    y = optical_gain(rh) * max(x(1), 0);
    V = p.V_min + (p.V_max - p.V_min) * min(max((x(2)+x(3))/p.Q_max, 0), 1);

    v1 = y - p.theta_al;              if alerta == 1, v1 = 1; end
    v2 = y - (p.theta_al - p.d_theta);if alerta == 0, v2 = 1; end
    v3 = V - p.V_low;                 if ell == 0,    v3 = 1; end
    v4 = V - p.V_high;                if ell == 1,    v4 = 1; end

    value = [v1; v2; v3; v4];
    isterminal = [1; 1; 1; 1];
    direction  = [1; -1; -1; 1];
end

function g = optical_gain(rh)
    aw = min(max(rh/100, 0), 0.97);
    if rh < 85.0
        g = 1.0 + 0.15*aw;
    else
        g = 1.0 + (1.0/1.65)*0.38*aw/(1.0 - aw);
    end
end
