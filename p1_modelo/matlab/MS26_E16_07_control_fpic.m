%% MS26_E16_07_control_fpic.m
% Verificacion cruzada Python <-> MATLAB R2026b para control adaptativo FPIC (brisa-v1.2).
% Replica el mapa diario de Poincare q(k+1) = P(q(k), T(k)) para FPIC fijo y FPIC-A (S6).

clear; clc;
scriptDir = fileparts(mfilename('fullpath'));
repoRoot = fullfile(scriptDir, '..', '..');
jsonPath = fullfile(repoRoot, 'p3_dashboard', 'data', 'control_fpic.json');
outPath = fullfile(repoRoot, 'p3_dashboard', 'data', 'validacion_matlab_fpic.json');

data = jsondecode(fileread(jsonPath));
cfg = data.config;
days = data.horizonte_dias;
dropStart = data.perturbacion_dias(1); % 0-indexado en Python (10)
dropEnd = data.perturbacion_dias(2);   % 0-indexado en Python (14)
dropFactor = data.perturbacion_factor;
soc0 = data.soc0_pct / 100.0;

[socFpic, tFpic, ~] = simFpicMatlab(cfg, days, soc0, 1.0, false, dropStart, dropEnd, dropFactor, 0.25);
[socAdapt, tAdapt, ~] = simFpicMatlab(cfg, days, soc0, 1.0, true, dropStart, dropEnd, dropFactor, 0.25);

[~, ~, cortesS6Fpic] = simFpicMatlab(cfg, days, soc0, 0.8, false, dropStart, dropEnd, dropFactor, 0.25);
[~, ~, cortesS6Adapt] = simFpicMatlab(cfg, days, soc0, 0.8, true, dropStart, dropEnd, dropFactor, 0.25);

pySocFpic = data.series.fpic.soc_pct(:);
pyTFpic = data.series.fpic.T_min(:);
pySocAdapt = data.series.fpic_adaptativo.soc_pct(:);
pyTAdapt = data.series.fpic_adaptativo.T_min(:);

res = struct();
res.fecha = char(datetime('now', 'Format', 'yyyy-MM-dd'));
res.motor = ['MATLAB ' version('-release') ' (mapa diario Poincare)'];
res.max_abs_diff_soc_fpic = round(max(abs(socFpic(:) - pySocFpic)), 6);
res.max_abs_diff_T_fpic = round(max(abs(tFpic(:) - pyTFpic)), 6);
res.max_abs_diff_soc_adapt = round(max(abs(socAdapt(:) - pySocAdapt)), 6);
res.max_abs_diff_T_adapt = round(max(abs(tAdapt(:) - pyTAdapt)), 6);
res.cortes_s6_fpic_matlab = cortesS6Fpic;
res.cortes_s6_adapt_matlab = cortesS6Adapt;
res.ok = (res.max_abs_diff_soc_fpic < 0.02) && (res.max_abs_diff_soc_adapt < 0.02) && (cortesS6Adapt == 0);

fid = fopen(outPath, 'w', 'n', 'UTF-8');
fprintf(fid, '%s\n', jsonencode(res, 'PrettyPrint', true));
fclose(fid);

fprintf('[MATLAB FPIC] diff_soc_fpic=%.6f%% diff_soc_adapt=%.6f%% cortes_s6=(%d -> %d)\n', ...
    res.max_abs_diff_soc_fpic, res.max_abs_diff_soc_adapt, cortesS6Fpic, cortesS6Adapt);

function [socPct, tHist, cortesBms] = simFpicMatlab(cfg, days, soc0, solarScale, isAdapt, dropStart, dropEnd, dropFactor, alpha)
    q = soc0 * cfg.Q_max;
    bmsOn = true;
    qHarvEst = cfg.Q_harv_nom;
    socPct = zeros(days, 1);
    tHist = zeros(days, 1);
    cortesBms = 0;

    for k = 0:(days - 1)
        soc = q / cfg.Q_max;
        vCur = cfg.V_min + (cfg.V_max - cfg.V_min) * soc;

        if isAdapt
            qBud = max(qHarvEst - cfg.Q_base_day - cfg.gamma * cfg.q_star, 1e-3);
            tStarK = min(max(1440.0 * cfg.Q_tx_pkt / qBud, cfg.T_min_min), cfg.T_max_min);
        else
            tStarK = cfg.T_star_min;
        end

        tHat = min(max(tStarK - cfg.K_T * (q - cfg.q_star), cfg.T_min_min), cfg.T_max_min);
        tK = min(max((tHat + cfg.N_default * tStarK) / (cfg.N_default + 1.0), cfg.T_min_min), cfg.T_max_min);

        qHarvK = cfg.Q_harv_nom * solarScale;
        if k >= dropStart && k <= dropEnd
            qHarvK = qHarvK * dropFactor;
        end

        socPct(k + 1) = round(soc * 100.0, 2);
        tHist(k + 1) = round(tK, 2);

        bmsNext = bmsOn;
        if bmsOn && vCur <= cfg.V_low
            bmsNext = false;
        elseif ~bmsOn && vCur >= cfg.V_high
            bmsNext = true;
        end

        if bmsNext
            qTxDay = (1440.0 / max(tK, 1e-6)) * cfg.Q_tx_pkt;
            qLoad = cfg.Q_base_day + qTxDay;
        else
            qLoad = cfg.Q_sleep_day;
        end

        if bmsOn && ~bmsNext
            cortesBms = cortesBms + 1;
        end

        q = min(max((1.0 - cfg.gamma) * q + qHarvK - qLoad, 0.0), cfg.Q_max);
        bmsOn = bmsNext;
        qHarvEst = (1.0 - alpha) * qHarvEst + alpha * qHarvK;
    end
end
