/**
 * Cliente en tiempo real para SISAIRE (datos.gov.co, dataset g4t8-zkc3)
 * Municipio: 47001 (Santa Marta) · Estaciones: UNIMAG, TAYRONA
 */

export type StationId = 'UNIMAG' | 'TAYRONA';

export interface HourlyPoint {
  timestamp: string;
  pm25: number | null;
  rh_pct: number | null;
  temp_c: number | null;
  rglobal_wm2: number | null;
  vviento_ms: number | null;
}

export const SISAIRE_ENDPOINT = 'https://www.datos.gov.co/resource/g4t8-zkc3.json';
const CACHE_TTL_MS = 5 * 60 * 1000;
const memCache = new Map<string, { ts: number; data: HourlyPoint[] }>();

export function getCachedSisaire(station: StationId = 'UNIMAG', hours = 168): HourlyPoint[] | null {
  const key = `${station}:${hours}`;
  const now = Date.now();
  const inMem = memCache.get(key);
  if (inMem && now - inMem.ts < CACHE_TTL_MS) return inMem.data;
  try {
    const raw = sessionStorage.getItem(`alisio_sisaire_${key}`);
    if (raw) {
      const parsed = JSON.parse(raw) as { ts: number; data: HourlyPoint[] };
      if (parsed && now - parsed.ts < CACHE_TTL_MS && Array.isArray(parsed.data)) {
        memCache.set(key, parsed);
        return parsed.data;
      }
    }
  } catch { /* sin sessionStorage */ }
  return null;
}

const BOUNDS: Record<string, [number, number]> = {
  'PM2.5': [0, 250],
  HAire2: [10, 100],
  TAire2: [10, 45],
  RGlobal: [0, 1400],
  VViento: [0, 40],
};

export function gFactor(rhPct: number, kappa = 0.38): number {
  const aw = Math.min(Math.max(rhPct / 100, 0), 0.97);
  if (rhPct < 85) {
    return 1 + 0.15 * aw;
  }
  return 1 + (1 / 1.65) * kappa * aw / Math.max(1 - aw, 1e-6);
}

export async function fetchLiveSisaire(
  station: StationId = 'UNIMAG',
  hours = 168,
  force = false
): Promise<HourlyPoint[]> {
  if (!force) {
    const cached = getCachedSisaire(station, hours);
    if (cached) return cached;
  }
  const limit = Math.min(Math.max(hours * 6, 300), 4000);
  const params = new URLSearchParams({
    $select: 'nombre_est,msfl_code,med_concentracion_estandar,med_fecha_inicio',
    $where: `codigo_municipio='47001' AND nombre_est='${station}' AND duraci_n <= 120`,
    $order: 'med_fecha_inicio DESC',
    $limit: String(limit),
  });

  const resp = await fetch(`${SISAIRE_ENDPOINT}?${params.toString()}`);
  if (!resp.ok) {
    throw new Error(`SISAIRE HTTP ${resp.status}`);
  }
  const raw = (await resp.json()) as Array<{
    msfl_code: string;
    med_concentracion_estandar: string;
    med_fecha_inicio: string;
  }>;

  const buckets = new Map<string, Record<string, number[]>>();
  for (const r of raw) {
    const code = (r.msfl_code || '').trim();
    const b = BOUNDS[code];
    if (!b) continue;
    const val = Number(r.med_concentracion_estandar);
    if (!Number.isFinite(val) || val < b[0] || val > b[1]) continue;
    const tsHour = (r.med_fecha_inicio || '').slice(0, 13) + ':00:00';
    if (tsHour.length < 19) continue;
    if (!buckets.has(tsHour)) buckets.set(tsHour, {});
    const map = buckets.get(tsHour)!;
    if (!map[code]) map[code] = [];
    map[code].push(val);
  }

  const avg = (arr?: number[]) =>
    arr && arr.length ? Math.round((arr.reduce((s, x) => s + x, 0) / arr.length) * 100) / 100 : null;

  const ordered = Array.from(buckets.keys())
    .sort()
    .slice(-hours)
    .map((ts) => {
      const m = buckets.get(ts)!;
      return {
        timestamp: ts,
        pm25: avg(m['PM2.5']),
        rh_pct: avg(m.HAire2),
        temp_c: avg(m.TAire2),
        rglobal_wm2: avg(m.RGlobal),
        vviento_ms: avg(m.VViento),
      };
    });

  const key = `${station}:${hours}`;
  const entry = { ts: Date.now(), data: ordered };
  memCache.set(key, entry);
  try {
    sessionStorage.setItem(`alisio_sisaire_${key}`, JSON.stringify(entry));
  } catch { /* sin cuota */ }

  return ordered;
}
