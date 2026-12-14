%% MS26_E16_01_analisis_simbolico.m
% Proyecto: Sistema de Inteligencia Artificial Embebida para la Prediccion
%           Temprana de PM2.5 en Nodos Sensores Autonomos (MS26_E16)
% Proposito: Analisis simbolico de equilibrios, jacobianos, valores propios,
%            sensibilidad kappa-Kohler y condiciones de bifurcacion del
%            mapa discreto energia-varianza (E_n, v_n) con parametros
%            calibrados a partir de datos reales SISAIRE (UNIMAG).

clear; clc;
baseDir = fileparts(fileparts(fileparts(mfilename('fullpath'))));
realDir = fullfile(baseDir, 'data', 'reales');
outDir  = fullfile(baseDir, 'data', 'sinteticos');
if ~exist(outDir, 'dir'), mkdir(outDir); end

load(fullfile(realDir, 'datos_calibrados_MS26_E16.mat'), 'p_cal');

diaryFile = fullfile(outDir, 'analisis_simbolico.txt');
if exist(diaryFile, 'file'), delete(diaryFile); end
diary(diaryFile);

fprintf('=== MS26_E16: ANALISIS SIMBOLICO DEL MODELO SEMILLA V0 ===\n');
fprintf('Fecha: %s\n\n', char(datetime('now', 'Format', 'yyyy-MM-dd HH:mm:ss')));

%% 1. Microambiente continuo (Nazaroff, 2004)
syms C a kd P C_out s real positive
f_C = -(a + kd)*C + P*a*C_out + s;
C_star = simplify(solve(f_C == 0, C));
J_C = diff(f_C, C);

fprintf('--- 1. Subsistema Microambiente (Nazaroff, 2004) ---\n');
fprintf('dC/dt = %s\n', char(f_C));
fprintf('Equilibrio C* = %s\n', char(C_star));
fprintf('Jacobiano (valor propio) lambda_C = %s (< 0 siempre para a, kd > 0)\n\n', char(J_C));

%% 2. Observacion optica higroscopica (kappa-Kohler, Crilley et al., 2018)
syms aw rho_w rho_p kappa real positive
g_aw = 1 + (rho_w/rho_p)*kappa*aw/(1 - aw);
dg_daw = simplify(diff(g_aw, aw));
d2g_daw2 = simplify(diff(dg_daw, aw));

fprintf('--- 2. Observacion Optica kappa-Kohler (Crilley et al., 2018) ---\n');
fprintf('g(aw) = %s\n', char(g_aw));
fprintf('dg/daw = %s\n', char(dg_daw));
fprintf('d2g/daw2 = %s\n', char(d2g_daw2));

% Evaluacion numerica [SUPUESTO: rho_w=1.0, rho_p=1.65, kappa=0.38]
rh_vals = [50, 75, 85, 92, 97];
for rh = rh_vals
    aw_val = rh/100;
    g_val = double(subs(g_aw, {aw, rho_w, rho_p, kappa}, {aw_val, 1.0, 1.65, 0.38}));
    dg_val = double(subs(dg_daw, {aw, rho_w, rho_p, kappa}, {aw_val, 1.0, 1.65, 0.38}));
    fprintf('  RH = %2d%% (aw=%.2f) -> g = %.4f, dg/daw = %.4f\n', rh, aw_val, g_val, dg_val);
end
fprintf('\n');

%% 3. Bateria KiBaM (Manwell & McGowan, 1993)
syms q1 q2 k c I_net real
assume([k c], 'positive');
dq1 = -(k/c)*q1 + (k/(1 - c))*q2 + I_net;
dq2 = (k/c)*q1 - (k/(1 - c))*q2;
J_kibam = jacobian([dq1; dq2], [q1; q2]);
eig_kibam = simplify(eig(J_kibam));

fprintf('--- 3. Subsistema Bateria KiBaM ---\n');
fprintf('J_kibam =\n');
disp(J_kibam);
fprintf('Valores propios de J_kibam:\n');
disp(eig_kibam);
fprintf('Nota: lambda_1 = 0 (conservacion de carga total q1+q2 cuando I_net=0),\n');
fprintf('      lambda_2 = -k/(c*(1-c)) < 0 (relajacion interna entre pozos).\n\n');

%% 4. Mapa discreto Energia-Varianza (E_n, v_n)
syms E v H d_max E_half v_half T_c p0 pd rho q_w r real positive
d_fb = d_max * (E / (E + E_half)) * (v / (v + v_half));
E_next = E + H - T_c * (p0 + pd * d_fb);
v_next = rho^2 * v + q_w - d_fb * (v^2 / (v + r));

J_map = simplify(jacobian([E_next; v_next], [E; v]));
tr_J = simplify(trace(J_map));
det_J = simplify(det(J_map));

fprintf('--- 4. Mapa Discreto Energia-Varianza (E_n, v_n) ---\n');
fprintf('d(E,v) = %s\n', char(d_fb));
fprintf('Condiciones de bifurcacion locales en punto fijo (E*, v*):\n');
fprintf('  - Fold (Silla-Nodo):   det(I - J) = 1 - tr(J) + det(J) = 0\n');
fprintf('  - Flip (Doblamiento):  det(I + J) = 1 + tr(J) + det(J) = 0\n');
fprintf('  - Neimark-Sacker:      det(J) = 1 y |tr(J)| < 2\n\n');

% Evaluacion numerica con rho y q_w calibrados desde UNIMAG real
p_nom = struct('d_max', 0.65, 'E_half', 0.50, 'v_half', 25.0, ...
               'T_c', 1.0, 'p0', 0.05, 'pd', 0.25, ...
               'rho', p_cal.rho_ar1, 'q_w', p_cal.qw_ar1, 'r', 15.0);

H_grid = linspace(0.06, 0.25, 10);
fprintf('Barrido en H [Wh/ciclo] (rho=%.4f, q_w=%.2f calibrados de UNIMAG):\n', p_nom.rho, p_nom.q_w);
fprintf('   H     |   E*    |   v*    |  |mu_1|  |  |mu_2|  | Regimen\n');
fprintf('---------|---------|---------|----------|----------|---------\n');

for H_val = H_grid
    % Resolver F(E,v) - [E; v] = 0 numericamente desde estimacion inicial
    fun = @(x) [x(1) + H_val - p_nom.T_c*(p_nom.p0 + p_nom.pd*p_nom.d_max*(x(1)/(x(1)+p_nom.E_half))*(x(2)/(x(2)+p_nom.v_half))) - x(1);
                p_nom.rho^2*x(2) + p_nom.q_w - p_nom.d_max*(x(1)/(x(1)+p_nom.E_half))*(x(2)/(x(2)+p_nom.v_half))*(x(2)^2/(x(2)+p_nom.r)) - x(2)];
    opts = optimoptions('fsolve', 'Display', 'off', 'TolFun', 1e-12, 'TolX', 1e-12);
    [x_sol, ~, exitflag] = fsolve(fun, [1.0; 45.0], opts);
    if exitflag > 0 && all(x_sol > 0)
        J_num = double(subs(J_map, ...
            {E, v, H, d_max, E_half, v_half, T_c, p0, pd, rho, q_w, r}, ...
            {x_sol(1), x_sol(2), H_val, p_nom.d_max, p_nom.E_half, p_nom.v_half, ...
             p_nom.T_c, p_nom.p0, p_nom.pd, p_nom.rho, p_nom.q_w, p_nom.r}));
        mu = eig(J_num);
        mags = sort(abs(mu), 'descend');
        if mags(1) < 1
            reg = 'Estable';
        else
            reg = 'Inestable';
        end
        fprintf('  %.4f |  %6.3f |  %6.3f |  %7.4f |  %7.4f | %s\n', ...
            H_val, x_sol(1), x_sol(2), mags(1), mags(2), reg);
    else
        fprintf('  %.4f |    --   |    --   |    --    |    --    | Sin equilibrio interior\n', H_val);
    end
end

diary off;

save(fullfile(outDir, 'analisis_simbolico.mat'), ...
    'C_star', 'J_C', 'g_aw', 'dg_daw', 'J_kibam', 'eig_kibam', ...
    'J_map', 'tr_J', 'det_J', 'p_nom');

fprintf('\nAnalisis simbolico completado y guardado en:\n  %s\n', diaryFile);
