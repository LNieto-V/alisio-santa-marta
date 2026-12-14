/**
 * Auto-entrenador causal Ridge-ARX (horizonte t+1h) en TypeScript puro.
 * Se ejecuta directamente en el navegador sobre series reales de SISAIRE.
 */

import type { HourlyPoint } from './sisaire';

export interface RidgeTrainResult {
  nTrain: number;
  nTest: number;
  maeTrain: number;
  maeTest: number;
  rmseTest: number;
  r2Test: number;
  weights: number[];
  nextPredPm25: number | null;
  lastObservedPm25: number | null;
  lastTimestamp: string | null;
  decision: 'promovido' | 'retenido_anterior';
}

function solveLinearSystem(A: number[][], b: number[]): number[] {
  const n = b.length;
  const M = A.map((row, i) => [...row, b[i]]);

  for (let col = 0; col < n; col++) {
    let pivot = col;
    for (let r = col + 1; r < n; r++) {
      if (Math.abs(M[r][col]) > Math.abs(M[pivot][col])) pivot = r;
    }
    [M[col], M[pivot]] = [M[pivot], M[col]];
    const diag = Math.abs(M[col][col]) < 1e-12 ? 1e-12 : M[col][col];
    for (let c = col; c <= n; c++) M[col][c] /= diag;
    for (let r = 0; r < n; r++) {
      if (r === col) continue;
      const f = M[r][col];
      for (let c = col; c <= n; c++) M[r][c] -= f * M[col][c];
    }
  }
  return M.map((row) => row[n]);
}

function calcMetrics(yTrue: number[], yPred: number[]) {
  const n = yTrue.length;
  let sumAbs = 0;
  let sumSq = 0;
  const meanY = yTrue.reduce((s, v) => s + v, 0) / Math.max(n, 1);
  let ssTot = 0;
  for (let i = 0; i < n; i++) {
    const e = yPred[i] - yTrue[i];
    sumAbs += Math.abs(e);
    sumSq += e * e;
    ssTot += (yTrue[i] - meanY) ** 2;
  }
  return {
    mae: sumAbs / Math.max(n, 1),
    rmse: Math.sqrt(sumSq / Math.max(n, 1)),
    r2: 1 - sumSq / Math.max(ssTot, 1e-12),
  };
}

export function trainRidgeArxLive(
  points: HourlyPoint[],
  prevBestMae: number | null = null,
  lambda = 10.0
): RidgeTrainResult {
  const X: number[][] = [];
  const y: number[] = [];

  for (let i = 1; i < points.length - 1; i++) {
    const prev = points[i - 1];
    const curr = points[i];
    const next = points[i + 1];
    if (
      curr.pm25 === null ||
      prev.pm25 === null ||
      curr.rh_pct === null ||
      curr.temp_c === null ||
      next.pm25 === null
    ) {
      continue;
    }
    const hour = Number(curr.timestamp.slice(11, 13)) || 0;
    const ang = (2 * Math.PI * hour) / 24;
    const rg = curr.rglobal_wm2 ?? 0;
    X.push([curr.pm25, prev.pm25, curr.rh_pct, curr.temp_c, rg, Math.sin(ang), Math.cos(ang)]);
    y.push(next.pm25);
  }

  if (X.length < 15) {
    throw new Error(`Muestras válidas insuficientes (${X.length}) para entrenar Ridge-ARX.`);
  }

  const nTrain = Math.floor(0.7 * X.length);
  const Xtr = X.slice(0, nTrain);
  const ytr = y.slice(0, nTrain);
  const Xte = X.slice(nTrain);
  const yte = y.slice(nTrain);

  const d = Xtr[0].length;
  const mu = Array(d).fill(0);
  const sd = Array(d).fill(0);
  for (let j = 0; j < d; j++) {
    mu[j] = Xtr.reduce((s, r) => s + r[j], 0) / nTrain;
    const v = Xtr.reduce((s, r) => s + (r[j] - mu[j]) ** 2, 0) / nTrain;
    sd[j] = Math.sqrt(v) < 1e-8 ? 1 : Math.sqrt(v);
  }

  const toPhi = (rows: number[][]) =>
    rows.map((r) => [1, ...r.map((val, j) => (val - mu[j]) / sd[j])]);

  const PhiTr = toPhi(Xtr);
  const PhiTe = toPhi(Xte);
  const p = d + 1;

  const A = Array.from({ length: p }, () => Array(p).fill(0));
  const b = Array(p).fill(0);
  for (let i = 0; i < PhiTr.length; i++) {
    for (let j = 0; j < p; j++) {
      b[j] += PhiTr[i][j] * ytr[i];
      for (let k = 0; k < p; k++) {
        A[j][k] += PhiTr[i][j] * PhiTr[i][k];
      }
    }
  }
  for (let j = 1; j < p; j++) A[j][j] += lambda;

  const w = solveLinearSystem(A, b);
  const predict = (Phi: number[][]) =>
    Phi.map((row) => Math.max(0, row.reduce((s, v, j) => s + v * w[j], 0)));

  const mTr = calcMetrics(ytr, predict(PhiTr));
  const mTe = calcMetrics(yte, predict(PhiTe));

  // Predicción t+1h para la última observación completa disponible
  let nextPredPm25: number | null = null;
  let lastObservedPm25: number | null = null;
  let lastTimestamp: string | null = null;
  for (let i = points.length - 1; i >= 1; i--) {
    const curr = points[i];
    const prev = points[i - 1];
    if (curr.pm25 !== null && prev.pm25 !== null && curr.rh_pct !== null && curr.temp_c !== null) {
      const hour = Number(curr.timestamp.slice(11, 13)) || 0;
      const ang = (2 * Math.PI * hour) / 24;
      const feat = [curr.pm25, prev.pm25, curr.rh_pct, curr.temp_c, curr.rglobal_wm2 ?? 0, Math.sin(ang), Math.cos(ang)];
      const phiLast = [1, ...feat.map((val, j) => (val - mu[j]) / sd[j])];
      nextPredPm25 = Math.max(0, phiLast.reduce((s, v, j) => s + v * w[j], 0));
      lastObservedPm25 = curr.pm25;
      lastTimestamp = curr.timestamp;
      break;
    }
  }

  const decision = prevBestMae === null || mTe.mae <= prevBestMae + 1e-6 ? 'promovido' : 'retenido_anterior';

  return {
    nTrain,
    nTest: Xte.length,
    maeTrain: Math.round(mTr.mae * 1000) / 1000,
    maeTest: Math.round(mTe.mae * 1000) / 1000,
    rmseTest: Math.round(mTe.rmse * 1000) / 1000,
    r2Test: Math.round(mTe.r2 * 1000) / 1000,
    weights: w.map((v) => Math.round(v * 1e5) / 1e5),
    nextPredPm25: nextPredPm25 !== null ? Math.round(nextPredPm25 * 100) / 100 : null,
    lastObservedPm25,
    lastTimestamp,
    decision,
  };
}
