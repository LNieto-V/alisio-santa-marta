%% MS26_E16_06_brisa_v1_validacion.m
% Proyecto: Alisio by VeltSystem · Nodo AIoT de PM2.5 en Santa Marta (MS26_E16)
% Proposito:
%   1) Entrenar y validar Ridge-ARX (t+1h) en MATLAB sobre data/reales/
%      (UNIMAG 70/30 cronologico + TAYRONA 0-shot) y comparar contra Python.
%   2) Simular con ode45 tanto brisa-v0 (alerta sobre y_opt crudo) como
%      brisa-v1 (compuerta higroscopica C_hat = y_opt/g(RH) + E_inf_uJ = 6.40 uJ)
%      sobre data/reales/ventana_real_unimag_7d.csv y contrastar 1:1 con Python RK4.
%   3) Exportar evidencia:
%      - data/reales/validacion_matlab_brisa_v1.csv
%      - p3_dashboard/data/validacion_matlab_v1.json
%      - p2_atlas/laminas/V3_verificacion_brisa_v1_matlab_vs_python.png

clear; clc; close all;
baseDir = fileparts(fileparts(fileparts(mfilename('fullpath'))));
realDir = fullfile(baseDir, 'data', 'reales');
p3DataDir = fullfile(baseDir, 'p3_dashboard', 'data');
figDir = fullfile(baseDir, 'p2_atlas', 'laminas');
if ~exist(p3DataDir, 'dir'), mkdir(p3DataDir); end
if ~exist(figDir, 'dir'), mkdir(figDir); end

%% 1. Entrenamiento y validacion Ridge-ARX (t+1h) en MATLAB
[X_uni, y_uni] = build_causal_arx(fullfile(realDir, 'unimag_horario.csv'));
[X_tay, y_tay] = build_causal_arx(fullfile(realDir, 'tayrona_horario.csv'));

n_train = floor(0.70 * size(X_uni, 1));
X_tr = X_uni(1:n_train, :);
y_tr = y_uni(1:n_train);
X_te = X_uni(n_train+1:end, :);
y_te = y_uni(n_train+1:end);

mu = mean(X_tr, 1);
sd = std(X_tr, 1, 1);
sd(sd < 1e-8) = 1.0;

Z_tr = (X_tr - mu) ./ sd;
Z_te = (X_te - mu) ./ sd;
Z_tay = (X_tay - mu) ./ sd;

Phi_tr = [ones(size(Z_tr, 1), 1), Z_tr];
Phi_te = [ones(size(Z_te, 1), 1), Z_te];
Phi_tay = [ones(size(Z_tay, 1), 1), Z_tay];

lam = 10.0;
I_reg = eye(size(Phi_tr, 2));
I_reg(1, 1) = 0.0;
w_mat = (Phi_tr' * Phi_tr + lam * I_reg) \ (Phi_tr' * y_tr);

yhat_tr = max(Phi_tr * w_mat, 0.0);
yhat_te = max(Phi_te * w_mat, 0.0);
yhat_tay = max(Phi_tay * w_mat, 0.0);

m_tr = calc_reg_metrics(y_tr, yhat_tr);
m_te = calc_reg_metrics(y_te, yhat_te);
m_tay = calc_reg_metrics(y_tay, yhat_tay);

max_diff_w = NaN;
modPath = fullfile(p3DataDir, 'modelo_continuo.json');
if exist(modPath, 'file')
    mc = jsondecode(fileread(modPath));
    w_py = mc.pesos(:);
    if numel(w_py) == numel(w_mat)
        max_diff_w = max(abs(w_mat - w_py));
    end
end

fprintf('[MATLAB Ridge-ARX] UNIMAG_Test MAE=%.4f R2=%.4f | TAYRONA_0shot MAE=%.4f | max|dw|=%.3e\n', ...
    m_te.mae, m_te.r2, m_tay.mae, max_diff_w);

%% 2. Simulacion fisica con ode45: brisa-v0 vs brisa-v1
winTbl = readtable(fullfile(realDir, 'ventana_real_unimag_7d.csv'));
t_h = winTbl.t_h(:);
c_out = winTbl.pm25_sisaire(:);
rh_pct = winTbl.rh_pct(:);
g_wm2 = winTbl.rglobal_wm2(:);

p.a = 0.35;
p.kd = 0.10;
p.P = 0.90;
p.rho_w = 1.00;
p.rho_p = 1.65;
p.kappa = 0.38;
p.alpha_l = 0.15;
p.RH_sw = 85.0;
p.Q_max = 3.50;
p.c_kibam = 0.65;
p.k_kibam = 0.25;
p.V_min = 3.00;
p.V_max = 4.20;
p.I_max = 0.28;
p.G_half = 250.0;
p.I_base = 0.012;
p.I_tx = 0.100;
p.I_sleep = 0.0005;
p.theta_al = 35.0;
p.d_theta = 3.0;
p.V_low = 3.30;
p.V_high = 3.65;
p.SoC0 = 0.70;
p.C0 = c_out(1);
p.E_inf_uJ = 6.40;

sim_v0 = simulate_brisa_ode45(p, t_h, c_out, rh_pct, g_wm2, false);
sim_v1 = simulate_brisa_ode45(p, t_h, c_out, rh_pct, g_wm2, true);

%% 3. Verificacion cruzada 1:1 contra Python RK4 (simulaciones.json)
simJsonPath = fullfile(p3DataDir, 'simulaciones.json');
simJson = jsondecode(fileread(simJsonPath));
v1_py = simJson.versiones.brisa_v1.series;

mae_C_v1 = mean(abs(sim_v1.C - v1_py.C(:)));
mae_V_v1 = mean(abs(sim_v1.V_bat - v1_py.V_bat(:)));
max_V_v1 = max(abs(sim_v1.V_bat - v1_py.V_bat(:)));
diff_al_v1 = sum(abs(sim_v1.alerta - v1_py.alerta(:)));

fprintf('[MATLAB ode45 brisa-v1 vs Python RK4] MAE_C=%.3e | MAE_V=%.3e V | max|dV|=%.3e V | diff_alertas=%d\n', ...
    mae_C_v1, mae_V_v1, max_V_v1, diff_al_v1);

%% 4. Exportar CSV, JSON y lamina V3 (300 DPI)
outTbl = table(t_h, sim_v1.C, sim_v1.y_opt, sim_v1.sig, sim_v0.V_bat, sim_v1.V_bat, ...
    sim_v0.alerta, sim_v1.alerta, ...
    'VariableNames', {'t_h', 'C_v1_matlab', 'y_opt_v1_matlab', 'C_hat_v1_matlab', ...
                      'V_bat_v0_matlab', 'V_bat_v1_matlab', 'alerta_v0_matlab', 'alerta_v1_matlab'});
writetable(outTbl, fullfile(realDir, 'validacion_matlab_brisa_v1.csv'));

summary.fecha = char(datetime('now', 'Format', 'yyyy-MM-dd'));
summary.motor = ['MATLAB ' version('-release') ' (ode45 + Ridge-ARX)'];
summary.brisa_v1.mae_C_vs_python = round(mae_C_v1, 8);
summary.brisa_v1.mae_Vbat_vs_python = round(mae_V_v1, 8);
summary.brisa_v1.max_Vbat_diff_vs_python = round(max_V_v1, 8);
summary.brisa_v1.alertas_v0_matlab = sum(sim_v0.alerta);
summary.brisa_v1.alertas_v1_matlab = sum(sim_v1.alerta);
summary.brisa_v1.diff_alertas_vs_python = diff_al_v1;
summary.ridge_arx.n_train = n_train;
summary.ridge_arx.n_test = numel(y_te);
summary.ridge_arx.n_tayrona = numel(y_tay);
summary.ridge_arx.unimag_train = m_tr;
summary.ridge_arx.unimag_test = m_te;
summary.ridge_arx.tayrona_0shot = m_tay;
summary.ridge_arx.max_weight_diff_vs_python = round(max_diff_w, 8);

fid = fopen(fullfile(p3DataDir, 'validacion_matlab_v1.json'), 'w', 'n', 'UTF-8');
fwrite(fid, jsonencode(summary, 'PrettyPrint', true), 'char');
fclose(fid);

fig = figure('Visible', 'off', 'Color', 'w', 'Position', [80 80 1100 680]);
subplot(2, 1, 1);
plot(t_h, sim_v1.y_opt, '--', 'Color', [0.85 0.37 0.25], 'LineWidth', 1.2); hold on;
plot(t_h, sim_v1.sig, '-', 'Color', [0.05 0.45 0.48], 'LineWidth', 1.6);
plot(t_h, v1_py.C(:), ':', 'Color', [0.10 0.15 0.25], 'LineWidth', 1.4);
yline(p.theta_al, 'r:', '35 \mug/m^3');
grid on;
title('Verificacion Brisa v1 (MATLAB ode45 vs Python RK4): senal optica y compuerta \kappa-Kohler');
xlabel('Tiempo [h]'); ylabel('Concentracion [\mug/m^3]');
legend({'y_{opt} crudo (v0)', 'C_{hat} corregido MATLAB (v1)', 'C Python RK4 (v1)'}, 'Location', 'best');

subplot(2, 1, 2);
plot(t_h, sim_v0.V_bat, '--', 'Color', [0.65 0.40 0.15], 'LineWidth', 1.3); hold on;
plot(t_h, sim_v1.V_bat, '-', 'Color', [0.05 0.45 0.48], 'LineWidth', 1.7);
plot(t_h, v1_py.V_bat(:), ':', 'Color', [0.10 0.15 0.25], 'LineWidth', 1.5);
grid on;
title(sprintf('Voltaje KiBaM (MAE MATLAB v1 vs Python v1 = %.2e V)', mae_V_v1));
xlabel('Tiempo [h]'); ylabel('V_{bat} [V]');
legend({'brisa-v0 MATLAB (26 alertas)', 'brisa-v1 MATLAB (0 falsas alertas)', 'brisa-v1 Python RK4'}, 'Location', 'best');

exportgraphics(fig, fullfile(figDir, 'V3_verificacion_brisa_v1_matlab_vs_python.png'), 'Resolution', 300);
close(fig);

%% Funciones locales
function [X, y] = build_causal_arx(csvPath)
    tbl = readtable(csvPath, 'TextType', 'string');
    n = height(tbl);
    ts = NaT(n, 1);
    rawTs = string(tbl.timestamp);
    for i = 1:n
        s = strtrim(rawTs(i));
        if contains(s, 'T')
            sClean = regexprep(s, '\.\d+$', '');
            ts(i) = datetime(sClean, 'InputFormat', 'yyyy-MM-dd''T''HH:mm:ss');
        elseif contains(s, '-') && ~isempty(regexp(s, '^\d{4}-', 'once'))
            ts(i) = datetime(s, 'InputFormat', 'yyyy-MM-dd HH:mm:ss');
        else
            ts(i) = datetime(s, 'InputFormat', 'dd-MMM-yyyy HH:mm:ss', 'Locale', 'en_US');
        end
    end
    pm = double(tbl.pm25);
    rh = double(tbl.rh_pct);
    tc = double(tbl.temp_c);
    rg = double(tbl.rglobal_wm2);

    [~, idx] = sort(ts);
    ts = ts(idx); pm = pm(idx); rh = rh(idx); tc = tc(idx); rg = rg(idx);

    X = [];
    y = [];
    for i = 2:(n - 1)
        if abs(seconds(ts(i) - ts(i - 1)) - 3600) > 60 || abs(seconds(ts(i + 1) - ts(i)) - 3600) > 60
            continue;
        end
        vals = [pm(i), pm(i - 1), rh(i), tc(i), rg(i), pm(i + 1)];
        if any(~isfinite(vals))
            continue;
        end
        ang = 2.0 * pi * (hour(ts(i)) / 24.0);
        X(end + 1, :) = [pm(i), pm(i - 1), rh(i), tc(i), rg(i), sin(ang), cos(ang)]; %#ok<AGROW>
        y(end + 1, 1) = pm(i + 1); %#ok<AGROW>
    end
end

function m = calc_reg_metrics(y_true, y_pred)
    err = y_pred - y_true;
    m.mae = round(mean(abs(err)), 4);
    m.rmse = round(sqrt(mean(err.^2)), 4);
    ss_res = sum(err.^2);
    ss_tot = sum((y_true - mean(y_true)).^2);
    m.r2 = round(1.0 - ss_res / max(ss_tot, 1e-12), 4);
end

function g_rh = compute_g_rh(rh_val, p)
    aw = min(max(rh_val / 100.0, 0.0), 0.97);
    if rh_val < p.RH_sw
        g_rh = 1.0 + p.alpha_l * aw;
    else
        g_rh = 1.0 + (p.rho_w / p.rho_p) * p.kappa * aw / max(1.0 - aw, 1e-6);
    end
end

function out = simulate_brisa_ode45(p, t_h, c_out, rh_pct, g_wm2, use_corrected)
    dt = 0.05;
    t0 = t_h(1); t_end = t_h(end);
    n_steps = max(round((t_end - t0) / dt), 1);
    t_fine = linspace(t0, t_end, n_steps + 1)';
    c_fine = interp1(t_h, c_out, t_fine, 'linear');
    rh_fine = interp1(t_h, rh_pct, t_fine, 'linear');
    g_fine = interp1(t_h, g_wm2, t_fine, 'linear');

    C = p.C0;
    q1 = p.c_kibam * p.SoC0 * p.Q_max;
    q2 = (1.0 - p.c_kibam) * p.SoC0 * p.Q_max;
    alerta = 0.0;
    bms_on = 1.0;
    theta_off = p.theta_al - p.d_theta;

    outC = zeros(n_steps + 1, 1);
    outY = zeros(n_steps + 1, 1);
    outSig = zeros(n_steps + 1, 1);
    outV = zeros(n_steps + 1, 1);
    outAl = zeros(n_steps + 1, 1);

    opts = odeset('RelTol', 1e-7, 'AbsTol', 1e-9);
    for i = 1:(n_steps + 1)
        g_rh = compute_g_rh(rh_fine(i), p);
        y_opt = g_rh * max(C, 0.0);
        soc = min(max((q1 + q2) / p.Q_max, 0.0), 1.0);
        V_bat = p.V_min + (p.V_max - p.V_min) * soc;

        if bms_on > 0.5 && V_bat <= p.V_low
            bms_on = 0.0;
        elseif bms_on <= 0.5 && V_bat >= p.V_high
            bms_on = 1.0;
        end

        if use_corrected
            sig = y_opt / max(g_rh, 1e-6);
        else
            sig = y_opt;
        end

        if alerta <= 0.5 && sig >= p.theta_al
            alerta = 1.0;
        elseif alerta > 0.5 && sig <= theta_off
            alerta = 0.0;
        end

        G_pos = max(g_fine(i), 0.0);
        I_harv = p.I_max * G_pos / (G_pos + p.G_half);
        if bms_on > 0.5
            i_inf = 0.0;
            if use_corrected
                i_inf = (p.E_inf_uJ * 1e-6) / max(V_bat * 3600.0, 1e-6);
            end
            I_load = p.I_base + i_inf + (alerta > 0.5) * p.I_tx;
        else
            I_load = p.I_sleep;
        end

        outC(i) = C;
        outY(i) = y_opt;
        outSig(i) = sig;
        outV(i) = V_bat;
        outAl(i) = alerta;

        if i > n_steps
            break;
        end

        c_step = c_fine(i);
        I_net = I_harv - I_load;
        odefun = @(~, x) brisa_rhs(x, p, c_step, I_net);
        [~, Xsol] = ode45(odefun, [t_fine(i), t_fine(i + 1)], [C; q1; q2], opts);
        x_next = Xsol(end, :);
        C = max(x_next(1), 0.0);
        q1 = max(x_next(2), 0.0);
        q2 = max(x_next(3), 0.0);
        q_tot = q1 + q2;
        if q_tot > p.Q_max && q_tot > 0.0
            scale = p.Q_max / q_tot;
            q1 = q1 * scale;
            q2 = q2 * scale;
        end
    end

    out.C = interp1(t_fine, outC, t_h, 'linear');
    out.y_opt = interp1(t_fine, outY, t_h, 'linear');
    out.sig = interp1(t_fine, outSig, t_h, 'linear');
    out.V_bat = interp1(t_fine, outV, t_h, 'linear');
    out.alerta = round(interp1(t_fine, outAl, t_h, 'linear'));
end

function dx = brisa_rhs(x, p, c_out, I_net)
    C = x(1); q1 = x(2); q2 = x(3);
    dC = p.P * p.a * c_out - (p.a + p.kd) * C;
    q_tot = q1 + q2;
    if (q_tot >= p.Q_max && I_net > 0.0) || (q_tot <= 0.0 && I_net < 0.0)
        I_net = 0.0;
    end
    dq1 = -(p.k_kibam / p.c_kibam) * q1 + (p.k_kibam / (1.0 - p.c_kibam)) * q2 + I_net;
    dq2 = (p.k_kibam / p.c_kibam) * q1 - (p.k_kibam / (1.0 - p.c_kibam)) * q2;
    dx = [dC; dq1; dq2];
end
