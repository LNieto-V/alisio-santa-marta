%% MS26_E16_03_Atlas_codim1.m
% Proyecto: Sistema de Inteligencia Artificial Embebida para la Prediccion
%           Temprana de PM2.5 en Nodos Sensores Autonomos (MS26_E16)
% Proposito: Generar laminas de codimension 1 del Atlas V0:
%            - A1_codim1_suave.png: Barrido ida/vuelta + exponente de Lyapunov
%              en el mapa discreto energia-varianza (E_n, v_n).
%            - A2_codim1_nosuave.png: Barrido en umbral LoRaWAN theta_alerta
%              mostrando colision con el borde (BMS V_low) y comparacion
%              modelo a trozos (RH=85%) vs suavizado.
%            Incluye pruebas de artefacto numerico (2x transitorio y paso/2).
% Nota: Todos los parametros son [SUPUESTO] / [SINTETICO].

clear; clc; close all;
baseDir = fileparts(fileparts(fileparts(mfilename('fullpath'))));
figDir  = fullfile(baseDir, 'p2_atlas', 'laminas');
realDir = fullfile(baseDir, 'data', 'reales');
if ~exist(figDir, 'dir'), mkdir(figDir); end

load(fullfile(realDir, 'datos_calibrados_MS26_E16.mat'), 'p_cal', 'ventanas');
w_real = ventanas{2}; % R2: UNIMAG Humeda Costera

%% ========================================================================
%  PARTE 1: A1 — BIFURCACION SUAVE CODIM-1 (MAPA DISCRETO E_n, v_n)
%  ========================================================================
p.d_max  = 0.65;
p.E_half = 0.50;
p.v_half = 25.0;
p.T_c    = 1.0;
p.p0     = 0.05;
p.pd     = 0.25;
p.rho    = p_cal.rho_ar1;
p.q_w    = p_cal.qw_ar1;
p.r      = 15.0;
p.E_max  = 3.5;

H_vec   = linspace(0.03, 0.22, 240);
N_trans = 1200;
N_keep  = 80;

% Barrido ida (H creciente)
E_fwd = nan(length(H_vec), N_keep);
v_fwd = nan(length(H_vec), N_keep);
lyap_fwd = nan(size(H_vec));

E_cur = 0.5; v_cur = 8.0;
for i = 1:length(H_vec)
    [E_hist, v_hist, lyap_fwd(i), E_cur, v_cur] = sim_discrete_map(H_vec(i), E_cur, v_cur, p, N_trans, N_keep);
    E_fwd(i, :) = E_hist;
    v_fwd(i, :) = v_hist;
end

% Barrido vuelta (H decreciente)
E_bwd = nan(length(H_vec), N_keep);
v_bwd = nan(length(H_vec), N_keep);
E_cur = 3.0; v_cur = 5.0;
for i = length(H_vec):-1:1
    [E_hist, v_hist, ~, E_cur, v_cur] = sim_discrete_map(H_vec(i), E_cur, v_cur, p, N_trans, N_keep);
    E_bwd(i, :) = E_hist;
    v_bwd(i, :) = v_hist;
end

% Prueba de artefacto numerico: 2x transitorio (2400 pasos)
v_check = nan(size(H_vec));
E_c2 = 0.5; v_c2 = 8.0;
for i = 1:length(H_vec)
    [~, vh2, ~, E_c2, v_c2] = sim_discrete_map(H_vec(i), E_c2, v_c2, p, 2*N_trans, N_keep);
    v_check(i) = mean(vh2);
end
diff_trans = max(abs(mean(v_fwd, 2)' - v_check));
fprintf('[Verificacion A1] Max diff con 2x transitorio (N=%d vs %d): %.4e\n', N_trans, 2*N_trans, diff_trans);

% Umbral analitico de saturacion energetica (d -> d_max*v*/(v*+v_half), E -> E_max)
% En el limite E = E_max, la cosecha critica H_crit balancea el consumo maximo
v_star_sat = fzero(@(v) p.rho^2*v + p.q_w - p.d_max*(p.E_max/(p.E_max+p.E_half))*(v/(v+p.v_half))*(v^2/(v+p.r)) - v, [5, 150]);
d_sat = p.d_max * (p.E_max/(p.E_max+p.E_half)) * (v_star_sat/(v_star_sat+p.v_half));
H_crit_sat = p.T_c * (p.p0 + p.pd * d_sat);
H_crit_dead = p.T_c * p.p0;
fprintf('[Analitico A1] H_crit_dead = %.4f Wh/ciclo, H_crit_sat = %.4f Wh/ciclo\n', H_crit_dead, H_crit_sat);

% Grafica A1
figA1 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1150, 820]);
try theme(figA1, 'light'); catch; end
tiledlayout(3, 1, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
plot(H_vec, E_fwd(:,1), 'b.', 'MarkerSize', 4); hold on;
plot(H_vec, E_bwd(:,1), 'ro', 'MarkerSize', 3);
xline(H_crit_dead, '--k', 'H_{min}=T_c p_0', 'LabelVerticalAlignment', 'middle', 'FontSize', 9);
xline(H_crit_sat, '--m', 'H_{sat} (colision E_{max})', 'LabelVerticalAlignment', 'middle', 'FontSize', 9);
grid on; box on;
ylabel('Energia E* [Wh]');
title('Diagrama de Bifurcacion Codim-1: Energia Disponible E_n (Ida vs Vuelta)');
legend({'Barrido Ida (H\uparrow)', 'Barrido Vuelta (H\downarrow)'}, 'Location', 'northwest');

nexttile;
plot(H_vec, v_fwd(:,1), 'b.', 'MarkerSize', 4); hold on;
plot(H_vec, v_bwd(:,1), 'ro', 'MarkerSize', 3);
xline(H_crit_dead, '--k', 'LineWidth', 1.0);
xline(H_crit_sat, '--m', 'LineWidth', 1.0);
grid on; box on;
ylabel('Varianza v* [\mug^2/m^6]');
title('Varianza Predictiva Estacionaria v_n frente a Cosecha Solar H');

nexttile;
plot(H_vec, lyap_fwd, 'Color', [0.1 0.55 0.3], 'LineWidth', 1.6); hold on;
yline(0, '--r', '\lambda_{max} = 0', 'FontSize', 9);
xline(H_crit_dead, '--k', 'LineWidth', 1.0);
xline(H_crit_sat, '--m', 'LineWidth', 1.0);
grid on; box on;
xlabel('Cosecha Solar por Ciclo H [Wh/ciclo] [SINTETICO]');
ylabel('\lambda_{max}');
title('Exponente de Lyapunov Maximo \lambda_{max} (Estabilidad del Punto Fijo)');

sgtitle('Atlas V0 — A1: Bifurcacion Suave Codimension 1 (Mapa Discreto E_n, v_n)', 'FontSize', 13, 'FontWeight', 'bold');
exportgraphics(figA1, fullfile(figDir, 'A1_codim1_suave.png'), 'Resolution', 300);
close(figA1);

%% ========================================================================
%  PARTE 2: A2 — BIFURCACION NO SUAVE CODIM-1 (UMBRAL LoRaWAN theta_alerta)
%  ========================================================================
theta_vec = linspace(20, 65, 36);
Vmin_pw   = nan(size(theta_vec));
ell_pw    = nan(size(theta_vec));
sw_pw     = nan(size(theta_vec));

Vmin_sm   = nan(size(theta_vec));
ell_sm    = nan(size(theta_vec));
sw_sm     = nan(size(theta_vec));

% Simulacion con paso dt = 0.02 h vs dt = 0.01 h (artefacto numerico)
for j = 1:length(theta_vec)
    [Vmin_pw(j), ell_pw(j), sw_pw(j)] = sim_daily_hybrid(theta_vec(j), true,  0.02, w_real, p_cal);
    [Vmin_sm(j), ell_sm(j), sw_sm(j)] = sim_daily_hybrid(theta_vec(j), false, 0.02, w_real, p_cal);
end

% Verificacion paso reducido a la mitad (dt = 0.01 h) en submuestra
idx_chk = [1, 10, 20, 30, 36];
max_step_diff = 0;
for idx = idx_chk
    [v_half, ~, ~] = sim_daily_hybrid(theta_vec(idx), true, 0.01, w_real, p_cal);
    max_step_diff = max(max_step_diff, abs(v_half - Vmin_pw(idx)));
end
fprintf('[Verificacion A2] Max diff V_min con dt/2 (0.02h vs 0.01h): %.4e V\n', max_step_diff);

figA2 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1150, 760]);
try theme(figA2, 'light'); catch; end
tiledlayout(2, 1, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
plot(theta_vec, Vmin_pw, 'b-o', 'LineWidth', 1.5, 'MarkerSize', 4); hold on;
plot(theta_vec, Vmin_sm, 'r--s', 'LineWidth', 1.3, 'MarkerSize', 4);
yline(3.30, ':k', 'V_{LOW} = 3.30 V (Colision borde BMS)', 'LineWidth', 1.3, 'LabelHorizontalAlignment', 'center');
grid on; box on;
ylabel('Voltaje Minimo V_{min} [V]');
title('Colision con el Borde BMS (V_{LOW}) segun Umbral de Alerta \theta_{alerta}');
legend({'Modelo a trozos (corte RH=85%)', 'Modelo suave (\kappa-Kohler continuo)'}, 'Location', 'southeast');

nexttile;
yyaxis left;
plot(theta_vec, 100*ell_pw, 'b-o', 'LineWidth', 1.5, 'MarkerSize', 4); hold on;
plot(theta_vec, 100*ell_sm, 'r--s', 'LineWidth', 1.2, 'MarkerSize', 4);
ylabel('Disponibilidad Activa L_{BMS} [%]');
ylim([0 105]);
yyaxis right;
plot(theta_vec, sw_pw, 'Color', [0.1 0.6 0.2], 'LineWidth', 1.4);
ylabel('Conmutaciones LoRaWAN / dia');
grid on; box on;
xlabel('Umbral de Alerta LoRaWAN \theta_{alerta} [\mug/m^3] [SINTETICO]');
title('Disponibilidad Energetica y Frecuencia de Conmutacion (Chattering)');
legend({'Disponibilidad (a trozos)', 'Disponibilidad (suave)', 'Conmutaciones/dia (a trozos)'}, 'Location', 'east');

sgtitle('Atlas V0 — A2: Bifurcacion No Suave Codimension 1 (Humedad Costera RH_{max}=93%)', 'FontSize', 13, 'FontWeight', 'bold');
exportgraphics(figA2, fullfile(figDir, 'A2_codim1_nosuave.png'), 'Resolution', 300);
close(figA2);
fprintf('Script 03 (A1, A2) completado con exito.\n');

%% Funciones auxiliares
function [E_keep, v_keep, lyap_max, E_end, v_end] = sim_discrete_map(H, E0, v0, p, N_trans, N_keep)
    E = E0; v = v0;
    Q = eye(2);
    lyap_sum = [0; 0];
    N_tot = N_trans + N_keep;
    E_keep = zeros(1, N_keep);
    v_keep = zeros(1, N_keep);

    for n = 1:N_tot
        d = p.d_max * (E/(E + p.E_half)) * (v/(v + p.v_half));
        % Jacobiano local antes de saturacion
        dd_dE = p.d_max * (p.E_half/(E + p.E_half)^2) * (v/(v + p.v_half));
        dd_dv = p.d_max * (E/(E + p.E_half)) * (p.v_half/(v + p.v_half)^2);

        E_raw = E + H - p.T_c*(p.p0 + p.pd*d);
        if E_raw >= p.E_max
            E_next = p.E_max;
            dE_dE = 0.0; dE_dv = 0.0;
        elseif E_raw <= 0.0
            E_next = 0.0;
            dE_dE = 0.0; dE_dv = 0.0;
        else
            E_next = E_raw;
            dE_dE = 1.0 - p.T_c*p.pd*dd_dE;
            dE_dv = -p.T_c*p.pd*dd_dv;
        end

        v_next = p.rho^2*v + p.q_w - d*(v^2/(v + p.r));
        dv_dE = -dd_dE * (v^2/(v + p.r));
        dv_dv = p.rho^2 - dd_dv*(v^2/(v + p.r)) - d*(v^2 + 2*p.r*v)/(v + p.r)^2;

        if n > N_trans
            idx = n - N_trans;
            E_keep(idx) = E_next;
            v_keep(idx) = v_next;
            J = [dE_dE, dE_dv; dv_dE, dv_dv];
            [Q, R] = qr(J * Q);
            lyap_sum = lyap_sum + log(max(abs(diag(R)), 1e-12));
        end
        E = E_next;
        v = max(v_next, 1e-6);
    end
    lyap_max = max(lyap_sum / N_keep);
    E_end = E;
    v_end = v;
end

function [V_min_tail, ell_mean_tail, sw_per_day] = sim_daily_hybrid(theta_al, is_piecewise, dt, w_real, p_cal)
    T_total = 240.0; % 10 dias [h]
    N_steps = round(T_total / dt);
    t = (0:N_steps)' * dt;

    % Parametros calibrados UNIMAG
    akd = p_cal.akd; P = 0.90;
    Qmax = 3.5; c = 0.65; k = 0.25;
    C = w_real.pm25(1); q1 = c*0.70*Qmax; q2 = (1-c)*0.70*Qmax;
    ell = 1; alerta = 0;

    V_hist = zeros(N_steps+1, 1);
    ell_hist = zeros(N_steps+1, 1);
    sw_count_tail = 0;
    tail_start = round(168.0 / dt); % Ultimos 3 dias

    % Interpolar serie real de 7 dias en ciclo periodico
    t_mod = mod(t(1:N_steps), 168.0);
    C_out_arr = interp1(w_real.t_h, w_real.pm25, t_mod);
    RH_arr    = interp1(w_real.t_h, w_real.rh_pct, t_mod);
    G_arr     = 0.55 * interp1(w_real.t_h, w_real.rglobal_wm2, t_mod);

    for i = 1:N_steps
        C_out = C_out_arr(i);
        RH    = RH_arr(i);
        G     = G_arr(i);

        aw = min(max(RH/100, 0), 0.97);
        if is_piecewise && RH < 85.0
            g = 1.0 + 0.15*aw;
        else
            g = 1.0 + (1.0/1.65)*0.38*aw/(1.0 - aw);
        end
        y = g * max(C, 0);

        V = 3.0 + 1.2 * min(max((q1+q2)/Qmax, 0), 1);
        V_hist(i) = V;
        ell_hist(i) = ell;

        if ell == 1 && V <= 3.30, ell = 0;
        elseif ell == 0 && V >= 3.65, ell = 1;
        end

        alerta_prev = alerta;
        if alerta == 0 && y >= theta_al, alerta = 1;
        elseif alerta == 1 && y <= (theta_al - 3.0), alerta = 0;
        end
        if i >= tail_start && alerta ~= alerta_prev
            sw_count_tail = sw_count_tail + 1;
        end

        I_harv = 0.28 * G / (G + 250.0);
        if ell == 1
            I_load = 0.012 + 0.100 * alerta;
        else
            I_load = 0.0005;
        end
        I_net = I_harv - I_load;
        q_tot = q1 + q2;
        if q_tot >= Qmax && I_net > 0, I_net = 0; end
        if q_tot <= 0 && I_net < 0, I_net = 0; end

        dC  = -akd*C + P*akd*0.4*C_out + 0.6*akd*C_out; % balance estacionario C* = C_out*(P*a+...)/akd
        dC  = -akd*C + P*akd*C_out;
        dq1 = -(k/c)*q1 + (k/(1-c))*q2 + I_net;
        dq2 =  (k/c)*q1 - (k/(1-c))*q2;

        C  = C  + dt*dC;
        q1 = q1 + dt*dq1;
        q2 = q2 + dt*dq2;
    end
    V_hist(end) = 3.0 + 1.2 * min(max((q1+q2)/Qmax, 0), 1);
    ell_hist(end) = ell;

    V_min_tail    = min(V_hist(tail_start:end));
    ell_mean_tail = mean(ell_hist(tail_start:end));
    sw_per_day    = sw_count_tail / 3.0;
end
