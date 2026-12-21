import { copyFileSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const webRoot = resolve(__dirname, '..');
const repoRoot = resolve(webRoot, '..');

const dataOutDir = resolve(webRoot, 'src/data');
const stylesOutDir = resolve(webRoot, 'src/styles');
mkdirSync(dataOutDir, { recursive: true });
mkdirSync(stylesOutDir, { recursive: true });

const jsonFiles = [
  'identidad.json',
  'metricas.json',
  'trl.json',
  'simulaciones.json',
  'modelo_continuo.json',
  'pipeline_status.json',
  'validacion_campo_trl5.json',
  'gemelo_trl6.json',
  'control_fpic.json',
  'validacion_matlab_fpic.json',
];

for (const file of jsonFiles) {
  const src = resolve(repoRoot, 'p3_dashboard/data', file);
  const dst = resolve(dataOutDir, file);
  if (existsSync(src)) {
    copyFileSync(src, dst);
  }
}

const tokensSrc = resolve(repoRoot, 'design-system/tokens.css');
if (existsSync(tokensSrc)) {
  copyFileSync(tokensSrc, resolve(stylesOutDir, 'tokens.css'));
}

console.log('[sync-data] Datos P3 y Design System sincronizados en alisio-web/src/');
