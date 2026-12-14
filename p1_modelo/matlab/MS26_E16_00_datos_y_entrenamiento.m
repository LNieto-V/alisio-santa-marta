%% MS26_E16_00_datos_y_entrenamiento.m
% Proyecto: Sistema de Inteligencia Artificial Embebida para la Prediccion
%           Temprana de PM2.5 en Nodos Sensores Autonomos (MS26_E16)
% Proposito: Cargar datos reales de las estaciones oficiales CORPAMAG/SISAIRE
%            (UNIMAG y TAYRONA), calibrar parametros dinamicos reales,
%            entrenar modelos predictivos ligeros (Linear-ARX, Ridge-ARX y
%            Arbol de Regresion) para horizonte t+1h, evaluar sin fuga de
%            datos (70/30 cronologico en UNIMAG + validacion 0-shot en
%            TAYRONA) y extraer 3 ventanas reales de 7 dias (168 h).

clear; clc; close all;
baseDir = fileparts(fileparts(fileparts(mfilename('fullpath'))));
realDir = fullfile(baseDir, 'data', 'reales');
figDir  = fullfile(baseDir, 'p2_atlas', 'laminas');
if ~exist(realDir, 'dir'), mkdir(realDir); end
if ~exist(figDir, 'dir'), mkdir(figDir); end

rawCsv = '/home/tensei/Proyectos/modeling_temperature/data/raw/sisaire_santa_marta_hourly_2024plus.csv';
if ~exist(rawCsv, 'file')
    error('No se encontro el archivo SISAIRE: %s', rawCsv);
end

fprintf('Leyendo datos reales SISAIRE desde: %s\n', rawCsv);
opts = detectImportOptions(rawCsv);
opts = setvartype(opts, {'nombre_est', 'msfl_code', 'med_fecha_inicio'}, 'string');
T_raw = readtable(rawCsv, opts);

% Pivotar UNIMAG y TAYRONA
vars = {'PM2.5', 'HAire2', 'RGlobal', 'TAire2', 'VViento'};
cleanNames = {'pm25', 'rh_pct', 'rglobal_wm2', 'temp_c', 'vviento_ms'};

TT_unimag  = pivot_station(T_raw, "UNIMAG", vars, cleanNames);
TT_tayrona = pivot_station(T_raw, "TAYRONA", vars, cleanNames);

writetimetable(TT_unimag,  fullfile(realDir, 'unimag_horario.csv'));
writetimetable(TT_tayrona, fullfile(realDir, 'tayrona_horario.csv'));
fprintf('UNIMAG: %d horas totales (%s -> %s)\n', height(TT_unimag), ...
    char(TT_unimag.timestamp(1)), char(TT_unimag.timestamp(end)));
fprintf('TAYRONA: %d horas totales (%s -> %s)\n', height(TT_tayrona), ...
    char(TT_tayrona.timestamp(1)), char(TT_tayrona.timestamp(end)));

%% 1. Construir dataset supervisado (t+1h) sin fuga de datos
[X_uni, y_uni, t_uni] = build_arx_dataset(TT_unimag);
[X_tay, y_tay, t_tay] = build_arx_dataset(TT_tayrona);

n_uni   = size(X_uni, 1);
n_train = floor(0.70 * n_uni);

X_tr = X_uni(1:n_train, :);       y_tr = y_uni(1:n_train);
X_te = X_uni(n_train+1:end, :);   y_te = y_uni(n_train+1:end);
t_te = t_uni(n_train+1:end);

fprintf('Dataset supervisado UNIMAG: %d muestras (Train=%d, Test=%d) | TAYRONA 0-shot=%d\n', ...
    n_uni, n_train, size(X_te,1), size(X_tay,1));

% Estandarizacion ajustada SOLO en UNIMAG Train
mu_X = mean(X_tr, 1);
sd_X = std(X_tr, 0, 1);
sd_X(sd_X < 1e-8) = 1.0;

Z_tr  = (X_tr  - mu_X) ./ sd_X;
Z_te  = (X_te  - mu_X) ./ sd_X;
Z_tay = (X_tay - mu_X) ./ sd_X;

% Modelo 1: Linear-ARX (OLS)
Phi_tr  = [ones(size(Z_tr,1),1), Z_tr];
Phi_te  = [ones(size(Z_te,1),1), Z_te];
Phi_tay = [ones(size(Z_tay,1),1), Z_tay];

w_ols = Phi_tr \ y_tr;
yhat_ols_tr  = max(Phi_tr  * w_ols, 0);
yhat_ols_te  = max(Phi_te  * w_ols, 0);
yhat_ols_tay = max(Phi_tay * w_ols, 0);

% Modelo 2: Ridge-ARX (lambda = 10.0)
lambda = 10.0;
I_reg = eye(size(Phi_tr, 2)); I_reg(1,1) = 0; % no regularizar sesgo
w_ridge = (Phi_tr' * Phi_tr + lambda * I_reg) \ (Phi_tr' * y_tr);
yhat_rid_tr  = max(Phi_tr  * w_ridge, 0);
yhat_rid_te  = max(Phi_te  * w_ridge, 0);
yhat_rid_tay = max(Phi_tay * w_ridge, 0);

% Modelo 3: Arbol de Regresion ligero (o fallback cuadratico si no hay Toolbox)
has_stats = license('test', 'Statistics_Toolbox') && exist('fitrtree', 'file') == 2;
if has_stats
    tree_mdl = fitrtree(Z_tr, y_tr, 'MinLeafSize', 25, 'MaxNumSplits', 31);
    yhat_tr3_tr  = max(predict(tree_mdl, Z_tr), 0);
    yhat_tr3_te  = max(predict(tree_mdl, Z_te), 0);
    yhat_tr3_tay = max(predict(tree_mdl, Z_tay), 0);
    mdl3_name = 'Tree_ARX';
else
    mdl3_name = 'Poly2_Ridge';
    Z2_tr  = [Phi_tr,  Z_tr(:,1:4).^2];
    Z2_te  = [Phi_te,  Z_te(:,1:4).^2];
    Z2_tay = [Phi_tay, Z_tay(:,1:4).^2];
    I2 = eye(size(Z2_tr,2)); I2(1,1) = 0;
    w_p2 = (Z2_tr'*Z2_tr + 25*I2) \ (Z2_tr'*y_tr);
    yhat_tr3_tr  = max(Z2_tr  * w_p2, 0);
    yhat_tr3_te  = max(Z2_te  * w_p2, 0);
    yhat_tr3_tay = max(Z2_tay * w_p2, 0);
end

% Tabla de metricas reales
modelos = {'Linear_ARX', 'Linear_ARX', 'Linear_ARX', ...
           'Ridge_ARX',  'Ridge_ARX',  'Ridge_ARX', ...
           mdl3_name,    mdl3_name,    mdl3_name}';
splits  = {'UNIMAG_Train', 'UNIMAG_Test', 'TAYRONA_0shot', ...
           'UNIMAG_Train', 'UNIMAG_Test', 'TAYRONA_0shot', ...
           'UNIMAG_Train', 'UNIMAG_Test', 'TAYRONA_0shot'}';

y_refs  = {y_tr, y_te, y_tay, y_tr, y_te, y_tay, y_tr, y_te, y_tay};
y_preds = {yhat_ols_tr, yhat_ols_te, yhat_ols_tay, ...
           yhat_rid_tr, yhat_rid_te, yhat_rid_tay, ...
           yhat_tr3_tr, yhat_tr3_te, yhat_tr3_tay};

MAE_v  = zeros(9,1);
RMSE_v = zeros(9,1);
R2_v   = zeros(9,1);
for i = 1:9
    [MAE_v(i), RMSE_v(i), R2_v(i)] = calc_metrics(y_refs{i}, y_preds{i});
end

T_met = table(modelos, splits, MAE_v, RMSE_v, R2_v, ...
    'VariableNames', {'modelo', 'split', 'MAE_ug_m3', 'RMSE_ug_m3', 'R2'});
writetable(T_met, fullfile(realDir, 'metricas_entrenamiento.csv'));
disp(T_met);

%% 2. Calibracion de parametros dinamicos reales (mapa AR(1) y Nazaroff)
% Usar solo UNIMAG Train para calibrar rho y q_w
pm_tr = X_tr(:, 1);
pm_next = y_tr;
rho_cal = corr(pm_tr, pm_next);
res_ar1 = pm_next - rho_cal * pm_tr;
qw_cal  = var(res_ar1);

% Tasa de decaimiento efectiva (dt=1h -> a_kd ~ -log(rho))
akd_cal = max(-log(max(rho_cal, 0.1)), 0.15);
p_cal.rho_ar1  = rho_cal;
p_cal.qw_ar1   = qw_cal;
p_cal.akd      = akd_cal;
p_cal.pm_mean  = mean(pm_tr);
p_cal.rh_mean  = mean(X_tr(:, 5));
fprintf('\n[Calibracion Real UNIMAG Train] rho=%.4f, q_w=%.3f (ug/m^3)^2, a+kd=%.4f h^-1\n', ...
    rho_cal, qw_cal, akd_cal);

%% 3. Seleccionar 3 ventanas reales de 7 dias (168 h)
win1 = pick_real_window(TT_unimag,  'R1_UNIMAG_Seca',     'dry');
win2 = pick_real_window(TT_unimag,  'R2_UNIMAG_Humeda',   'humid');
win3 = pick_real_window(TT_tayrona, 'R3_TAYRONA_Externa', 'humid');

ventanas = {win1, win2, win3};
for k = 1:3
    w = ventanas{k};
    fprintf('%s: %s -> %s | Medido=%.1f%% (max hueco=%d h) | PM2.5 mean=%.2f, max=%.2f | RH>=85%%=%.1f%%\n', ...
        w.id, char(w.t_start), char(w.t_end), w.pct_measured, w.max_gap_h, ...
        mean(w.pm25), max(w.pm25), 100*mean(w.rh_pct >= 85));
end

%% 4. Figura V0: Entrenamiento y Validacion con Datos Reales (300 DPI, Light)
figV0 = figure('Visible', 'off', 'Color', 'w', 'Position', [100, 100, 1280, 720]);
try theme(figV0, 'light'); catch; end
tiledlayout(2, 2, 'TileSpacing', 'compact', 'Padding', 'compact');

% Panel 1: Serie temporal UNIMAG Test (ultimas 168 h)
n_show = min(168, length(y_te));
idx_s = (length(y_te) - n_show + 1):length(y_te);
nexttile([1 2]);
plot(t_te(idx_s), y_te(idx_s), 'k-', 'LineWidth', 1.5); hold on;
plot(t_te(idx_s), yhat_rid_te(idx_s), 'b--', 'LineWidth', 1.3);
plot(t_te(idx_s), yhat_tr3_te(idx_s), 'Color', [0.1 0.6 0.3], 'LineStyle', ':', 'LineWidth', 1.5);
grid on; box on;
ylabel('PM_{2.5} [\mug/m^3]');
title(sprintf('Validacion Temporal UNIMAG Test (horizonte t+1h) | Ridge RMSE=%.2f, R^2=%.3f', ...
    RMSE_v(5), R2_v(5)));
legend({'Real SISAIRE (UNIMAG)', 'Ridge-ARX', mdl3_name}, 'Location', 'northwest', 'Interpreter', 'none');

% Panel 2: Dispersion Real vs Predicho (UNIMAG Test)
nexttile;
scatter(y_te, yhat_rid_te, 14, [0.15 0.45 0.75], 'filled', 'MarkerFaceAlpha', 0.55); hold on;
lim1 = max([y_te; yhat_rid_te]) * 1.05;
plot([0 lim1], [0 lim1], 'r--', 'LineWidth', 1.3);
grid on; box on; xlim([0 lim1]); ylim([0 lim1]);
xlabel('PM_{2.5} Real UNIMAG Test [\mug/m^3]');
ylabel('PM_{2.5} Predicho Ridge-ARX [\mug/m^3]');
title(sprintf('UNIMAG Test: MAE=%.2f, R^2=%.3f', MAE_v(5), R2_v(5)));

% Panel 3: Validacion Externa 0-shot en TAYRONA
nexttile;
scatter(y_tay, yhat_rid_tay, 12, [0.85 0.35 0.10], 'filled', 'MarkerFaceAlpha', 0.45); hold on;
lim2 = max([y_tay; yhat_rid_tay]) * 1.05;
plot([0 lim2], [0 lim2], 'k--', 'LineWidth', 1.3);
grid on; box on; xlim([0 lim2]); ylim([0 lim2]);
xlabel('PM_{2.5} Real TAYRONA [\mug/m^3]');
ylabel('PM_{2.5} Predicho (entrenado en UNIMAG) [\mug/m^3]');
title(sprintf('Validacion Externa TAYRONA (0-shot): MAE=%.2f, R^2=%.3f', MAE_v(6), R2_v(6)));

sgtitle('Entrenamiento y Validacion con Datos Reales de Estaciones SISAIRE (UNIMAG y TAYRONA)', ...
    'FontSize', 13, 'FontWeight', 'bold');
exportgraphics(figV0, fullfile(figDir, 'V0_entrenamiento_datos_reales.png'), 'Resolution', 300);
close(figV0);

save(fullfile(realDir, 'datos_calibrados_MS26_E16.mat'), ...
    'TT_unimag', 'TT_tayrona', 'T_met', 'p_cal', 'w_ridge', 'w_ols', 'mu_X', 'sd_X', 'ventanas');

fprintf('Script 00 completado con exito.\n');

%% ========================================================================
%  FUNCIONES AUXILIARES
%  ========================================================================
function TT = pivot_station(T_raw, estName, vars, cleanNames)
    sub = T_raw(T_raw.nombre_est == estName & ismember(T_raw.msfl_code, vars), :);
    t_dt = datetime(sub.med_fecha_inicio, 'InputFormat', 'yyyy-MM-dd HH:mm:ss');
    sub.timestamp = t_dt;

    t_min = min(t_dt); t_max = max(t_dt);
    t_grid = (t_min:hours(1):t_max)';
    TT = timetable('RowTimes', t_grid);
    TT.Properties.DimensionNames{1} = 'timestamp';

    for i = 1:length(vars)
        s_v = sub(sub.msfl_code == vars{i}, :);
        [~, ia] = unique(s_v.timestamp);
        s_v = s_v(ia, :);
        vals = nan(height(TT), 1);
        [lia, locb] = ismember(s_v.timestamp, TT.timestamp);
        vals(locb(lia)) = s_v.med_concentracion_estandar(lia);
        TT.(cleanNames{i}) = vals;
    end
end

function [X, y, t_out] = build_arx_dataset(TT)
    pm   = TT.pm25;
    rh   = TT.rh_pct;
    rg   = TT.rglobal_wm2;
    temp = TT.temp_c;
    vv   = TT.vviento_ms;
    hr   = hour(TT.timestamp);
    sh   = sin(2*pi*hr/24);
    ch   = cos(2*pi*hr/24);

    n = height(TT);
    idx_valid = false(n, 1);
    X_all = nan(n, 10);
    y_all = nan(n, 1);

    for k = 4:(n-1)
        % Exigir horas estrictamente consecutivas sin huecos
        if hours(TT.timestamp(k+1) - TT.timestamp(k-3)) == 4
            row = [pm(k), pm(k-1), pm(k-2), pm(k-3), rh(k), temp(k), vv(k), rg(k), sh(k), ch(k)];
            if ~any(isnan(row)) && ~isnan(pm(k+1))
                idx_valid(k) = true;
                X_all(k, :) = row;
                y_all(k)    = pm(k+1);
            end
        end
    end
    X = X_all(idx_valid, :);
    y = y_all(idx_valid);
    t_out = TT.timestamp(find(idx_valid) + 1);
end

function [mae_v, rmse_v, r2_v] = calc_metrics(y_true, y_pred)
    err = y_true - y_pred;
    mae_v  = mean(abs(err));
    rmse_v = sqrt(mean(err.^2));
    ss_res = sum(err.^2);
    ss_tot = sum((y_true - mean(y_true)).^2);
    r2_v   = 1 - ss_res / max(ss_tot, 1e-12);
end

function win = pick_real_window(TT, winId, mode)
    W = 169; % 0 a 168 h
    n = height(TT);
    best_score = -inf;
    best_i = 1;

    pm_all = TT.pm25;
    rh_all = TT.rh_pct;
    rg_all = TT.rglobal_wm2;
    complete = ~isnan(pm_all) & ~isnan(rh_all) & ~isnan(rg_all);

    for i = 1:6:(n - W + 1)
        seg_ok = complete(i:i+W-1);
        pct = 100 * mean(seg_ok);
        if pct < 85
            continue;
        end
        % Calcular maximo hueco consecutivo en PM2.5/RH
        mgap = max_consec_false(seg_ok);
        if mgap > 12
            continue;
        end
        rh_seg = rh_all(i:i+W-1);
        pm_seg = pm_all(i:i+W-1);
        rg_seg = rg_all(i:i+W-1);
        frac_hi_rh = mean(rh_seg(seg_ok) >= 85);
        pm_p90     = prctile(pm_seg(seg_ok), 90);
        rg_mean    = mean(rg_seg(seg_ok));

        if strcmp(mode, 'dry')
            score = (1 - frac_hi_rh)*100 + 0.05*rg_mean + 0.5*pct - 2*mgap;
        else
            score = frac_hi_rh*100 + 0.8*pm_p90 + 0.5*pct - 2*mgap;
        end
        if score > best_score
            best_score = score;
            best_i = i;
        end
    end

    if isinf(best_score)
        error('No se encontro ventana de 168h con >=85%% datos y hueco <=12h para %s', winId);
    end

    idx = best_i:(best_i + W - 1);
    seg_ok = complete(idx);
    win.id           = winId;
    win.t_start      = TT.timestamp(best_i);
    win.t_end        = TT.timestamp(best_i + W - 1);
    win.t_h          = (0:1:168)';
    win.pct_measured = 100 * mean(seg_ok);
    win.max_gap_h    = max_consec_false(seg_ok);
    win.pm25         = fillmissing(TT.pm25(idx), 'linear', 'EndValues', 'nearest');
    win.rh_pct       = fillmissing(TT.rh_pct(idx), 'linear', 'EndValues', 'nearest');
    win.rglobal_wm2  = max(fillmissing(TT.rglobal_wm2(idx), 'linear', 'EndValues', 'nearest'), 0);
    win.temp_c       = fillmissing(TT.temp_c(idx), 'linear', 'EndValues', 'nearest');
    win.vviento_ms   = max(fillmissing(TT.vviento_ms(idx), 'linear', 'EndValues', 'nearest'), 0.1);
end

function m = max_consec_false(b)
    m = 0; cur = 0;
    for k = 1:length(b)
        if ~b(k)
            cur = cur + 1;
            if cur > m, m = cur; end
        else
            cur = 0;
        end
    end
end
