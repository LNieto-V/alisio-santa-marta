%% MS26_E16_04_Atlas_codim2.m
% Proyecto: Sistema de Inteligencia Artificial Embebida para la Prediccion
%           Temprana de PM2.5 en Nodos Sensores Autonomos (MS26_E16)
% Proposito: Generar laminas de codimension 2 del Atlas V0:
%            - A3_codim2_suave.png (malla 150x150 en H x d_max)
%            - A4_codim2_nosuave.png (malla 120x120 en RH_max x theta_alerta)
% Nota: Todos los parametros son [SUPUESTO] / [SINTETICO].

clear; clc; close all;
baseDir = fileparts(fileparts(fileparts(mfilename('fullpath'))));
figDir  = fullfile(baseDir, 'p2_atlas', 'laminas');
realDir = fullfile(baseDir, 'data', 'reales');
if ~exist(figDir, 'dir'), mkdir(figDir); end

load(fullfile(realDir, 'datos_calibrados_MS26_E16.mat'), 'p_cal', 'ventanas');
w_real = ventanas{2};

%% ========================================================================
%  PARTE 1: A3 — CODIMENSION 2 SUAVE (MALLA 150x150 EN H x d_max)
%  ========================================================================
N1 = 150;
H_vec    = linspace(0.02, 0.25, N1);
dmax_vec = linspace(0.10, 1.00, N1);
[HH, DD] = meshgrid(H_vec, dmax_vec);

E_half = 0.50; v_half = 25.0; T_c = 1.0; p0 = 0.05; pd = 0.25;
rho = p_cal.rho_ar1; q_w = p_cal.qw_ar1; r = 15.0; E_max = 3.5;

E = 0.8 * ones(N1, N1);
v = 45.0 * ones(N1, N1);

N_trans = 800;
N_keep  = 60;

% Transitorio vectorizado
for n = 1:N_trans
    d = DD .* (E ./ (E + E_half)) .* (v ./ (v + v_half));
    E = min(max(E + HH - T_c*(p0 + pd*d), 0.0), E_max);
    v = max(rho^2*v + q_w - d.*(v.^2 ./ (v + r)), 1e-6);
end

% Acumular estadisticos y traza/determinante aproximado para lambda_max
v_mean = zeros(N1, N1);
E_mean = zeros(N1, N1);
for n = 1:N_keep
    d = DD .* (E ./ (E + E_half)) .* (v ./ (v + v_half));
    E = min(max(E + HH - T_c*(p0 + pd*d), 0.0), E_max);
    v = max(rho^2*v + q_w - d.*(v.^2 ./ (v + r)), 1e-6);
    v_mean = v_mean + v / N_keep;
    E_mean = E_mean + E / N_keep;
end

% Multiplicador de Floquet dominante en el punto promedio
d_eq    = DD .* (E_mean ./ (E_mean + E_half)) .* (v_mean ./ (v_mean + v_half));
dd_dE   = DD .* (E_half ./ (E_mean + E_half).^2) .* (v_mean ./ (v_mean + v_half));
dd_dv   = DD .* (E_mean ./ (E_mean + E_half)) .* (v_half ./ (v_mean + v_half).^2);
sat_mask = (E_mean >= E_max - 1e-5) | (E_mean <= 1e-5);

J11 = (1.0 - T_c*pd*dd_dE) .* (~sat_mask);
J12 = (-T_c*pd*dd_dv) .* (~sat_mask);
J21 = -dd_dE .* (v_mean.^2 ./ (v_mean + r));
J22 = rho^2 - dd_dv.*(v_mean.^2 ./ (v_mean + r)) - d_eq.*(v_mean.^2 + 2*r*v_mean)./(v_mean + r).^2;

trJ  = J11 + J22;
detJ = J11.*J22 - J12.*J21;
disc = trJ.^2 - 4*detJ;
mu1  = 0.5*(trJ + sqrt(complex(disc)));
mu2  = 0.5*(trJ - sqrt(complex(disc)));
lyap_map = log(max(max(abs(mu1), abs(mu2)), 1e-9));

% Curva analitica de saturacion H_sat(d_max)
H_sat_curve = nan(size(dmax_vec));
for i = 1:N1
    dm = dmax_vec(i);
    v_s = fzero(@(vv) rho^2*vv + q_w - dm*(E_max/(E_max+E_half))*(vv/(vv+v_half))*(vv^2/(vv+r)) - vv, [5, 150]);
    H_sat_curve(i) = T_c*(p0 + pd*dm*(E_max/(E_max+E_half))*(v_s/(v_s+v_half)));
end

figA3 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1280, 560]);
try theme(figA3, 'light'); catch; end
tiledlayout(1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
imagesc(H_vec, dmax_vec, v_mean); set(gca, 'YDir', 'normal');
hold on;
xline(T_c*p0, '--w', 'H_{min}', 'LineWidth', 1.5, 'LabelVerticalAlignment', 'middle');
plot(H_sat_curve, dmax_vec, 'w--', 'LineWidth', 1.6);
text(0.16, 0.85, 'Saturacion E=E_{max}', 'Color', 'w', 'FontWeight', 'bold', 'FontSize', 9);
colorbar; colormap(gca, 'parula');
xlabel('Cosecha Solar H [Wh/ciclo] [SINTETICO]');
ylabel('Esfuerzo Maximo d_{max} [-]');
title('Varianza Estacionaria v* [\mug^2/m^6]');

nexttile;
imagesc(H_vec, dmax_vec, lyap_map); set(gca, 'YDir', 'normal');
hold on;
xline(T_c*p0, '--k', 'LineWidth', 1.3);
plot(H_sat_curve, dmax_vec, 'k--', 'LineWidth', 1.4);
colorbar; colormap(gca, 'turbo');
xlabel('Cosecha Solar H [Wh/ciclo] [SINTETICO]');
ylabel('Esfuerzo Maximo d_{max} [-]');
title('Exponente de Lyapunov Maximo \lambda_{max}');

sgtitle('Atlas V0 — A3: Mapa Codimension 2 Suave (150\times150 en H \times d_{max})', 'FontSize', 13, 'FontWeight', 'bold');
exportgraphics(figA3, fullfile(figDir, 'A3_codim2_suave.png'), 'Resolution', 300);
close(figA3);

%% ========================================================================
%  PARTE 2: A4 — CODIMENSION 2 NO SUAVE (MALLA 120x120 EN RH_max x theta)
%  ========================================================================
N2 = 120;
RHmax_vec = linspace(60, 96, N2);
theta_vec = linspace(20, 65, N2);
[RR, TT]  = meshgrid(RHmax_vec, theta_vec);

dt = 0.05;
T_total = 168.0; % 7 dias [h]
N_steps = round(T_total / dt);
tail_idx = round(72.0 / dt); % Ultimos 4 dias

akd = p_cal.akd; P = 0.90;
Qmax = 3.5; c = 0.65; k = 0.25;
C  = w_real.pm25(1) * ones(N2, N2);
q1 = c*0.70*Qmax * ones(N2, N2);
q2 = (1-c)*0.70*Qmax * ones(N2, N2);
ell    = ones(N2, N2);
alerta = zeros(N2, N2);

V_min_map = 4.20 * ones(N2, N2);
sw_sum  = zeros(N2, N2);
rh_real_max = max(w_real.rh_pct);
rh_real_min = min(w_real.rh_pct);

for step = 1:N_steps
    ti    = (step - 1) * dt;
    C_out = interp1(w_real.t_h, w_real.pm25, ti);
    G     = 0.55 * interp1(w_real.t_h, w_real.rglobal_wm2, ti);
    RH_base = interp1(w_real.t_h, w_real.rh_pct, ti);
    % Escalar perfil real de humedad para barrer RH_max en [60, 96]%
    RH_norm = (RH_base - rh_real_min) / max(rh_real_max - rh_real_min, 1e-3);
    RH_cur  = min(max((RR - 25.0) + 25.0 * RH_norm, 35), 97);
    aw = min(max(RH_cur/100, 0), 0.97);
    g = zeros(N2, N2);
    mask_lo = RH_cur < 85.0;
    g(mask_lo)  = 1.0 + 0.15 * aw(mask_lo);
    g(~mask_lo) = 1.0 + (1.0/1.65)*0.38*aw(~mask_lo)./(1.0 - aw(~mask_lo));

    y = g .* max(C, 0);
    V = 3.0 + 1.2 * min(max((q1+q2)/Qmax, 0), 1);

    % Histeresis BMS
    ell(ell == 1 & V <= 3.30) = 0;
    ell(ell == 0 & V >= 3.65) = 1;

    % Histeresis LoRaWAN
    al_prev = alerta;
    alerta(alerta == 0 & y >= TT) = 1;
    alerta(alerta == 1 & y <= (TT - 3.0)) = 0;

    if step >= tail_idx
        V_min_map = min(V_min_map, V);
        sw_sum  = sw_sum + double(alerta ~= al_prev);
    end

    I_harv = 0.28 * G / (G + 250.0);
    I_load = 0.0005 * ones(N2, N2);
    act = (ell == 1);
    I_load(act) = 0.012 + 0.100 * alerta(act);

    I_net = I_harv - I_load;
    q_tot = q1 + q2;
    I_net(q_tot >= Qmax & I_net > 0) = 0;
    I_net(q_tot <= 0 & I_net < 0)    = 0;

    dC  = -akd*C + P*akd*C_out;
    dq1 = -(k/c)*q1 + (k/(1-c))*q2 + I_net;
    dq2 =  (k/c)*q1 - (k/(1-c))*q2;

    C  = C  + dt*dC;
    q1 = q1 + dt*dq1;
    q2 = q2 + dt*dq2;
end

sw_day    = sw_sum / 4.0;

figA4 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1280, 560]);
try theme(figA4, 'light'); catch; end
tiledlayout(1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
imagesc(RHmax_vec, theta_vec, V_min_map); set(gca, 'YDir', 'normal');
hold on;
xline(85, '--w', 'RH=85% (corte optico)', 'LineWidth', 1.6, 'LabelVerticalAlignment', 'bottom');
colorbar; colormap(gca, 'parula');
xlabel('Humedad Relativa Maxima RH_{max} [%]');
ylabel('Umbral Alerta LoRaWAN \theta_{alerta} [\mug/m^3]');
title('Voltaje Minimo de Bateria V_{min} [V]');

nexttile;
imagesc(RHmax_vec, theta_vec, sw_day); set(gca, 'YDir', 'normal');
hold on;
xline(85, '--w', 'RH=85%', 'LineWidth', 1.6);
colorbar; colormap(gca, 'hot');
xlabel('Humedad Relativa Maxima RH_{max} [%] [SINTETICO]');
ylabel('Umbral Alerta LoRaWAN \theta_{alerta} [\mug/m^3]');
title('Conmutaciones LoRaWAN / dia (Chattering)');

sgtitle('Atlas V0 — A4: Mapa Codimension 2 No Suave (120\times120 en RH_{max} \times \theta_{alerta})', 'FontSize', 13, 'FontWeight', 'bold');
exportgraphics(figA4, fullfile(figDir, 'A4_codim2_nosuave.png'), 'Resolution', 300);
close(figA4);
fprintf('Script 04 (A3, A4) completado con exito.\n');
