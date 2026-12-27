import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const LAB_ROOT = path.resolve(__dirname, '../..');
const PORT = '18087';
const BASE_URL = `http://127.0.0.1:${PORT}`;
const HEALTH_URL = `${BASE_URL}/api/health`;
const DB_FILE = path.join(LAB_ROOT, 'reports', 'k6_load.db');
const SUMMARY_JSON = path.join(LAB_ROOT, 'reports', 'k6-summary.json');

function resolveK6Binary() {
  const candidates = [
    process.env.K6_BIN,
    path.join(LAB_ROOT, '.tools', 'k6', 'k6.exe'),
    'C:\\Program Files\\k6\\k6.exe',
    'k6',
  ].filter(Boolean);
  for (const bin of candidates) {
    if (bin === 'k6' || fs.existsSync(bin)) return bin;
  }
  return 'k6';
}

async function waitForHealth(timeoutMs = 15_000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(HEALTH_URL);
      if (res.ok) return;
    } catch {
      // Server masih startup
    }
    await new Promise((r) => setTimeout(r, 200));
  }
  throw new Error(`Inventra Lab tidak siap di ${HEALTH_URL}`);
}

fs.mkdirSync(path.dirname(DB_FILE), { recursive: true });
if (fs.existsSync(DB_FILE)) fs.rmSync(DB_FILE, { force: true });

const serverProc = spawn('python', [path.join(LAB_ROOT, 'backend', 'server.py')], {
  env: { ...process.env, PORT, INVENTRA_DB_PATH: DB_FILE },
  stdio: 'ignore',
});

let exitCode = 0;
try {
  await waitForHealth();
  const k6Bin = resolveK6Binary();
  exitCode = await new Promise((resolve, reject) => {
    const proc = spawn(
      k6Bin,
      ['run', '--summary-export', SUMMARY_JSON, path.join(__dirname, 'order-load-test.js')],
      {
        env: { ...process.env, BASE_URL },
        stdio: 'inherit',
      }
    );
    proc.on('error', reject);
    proc.on('close', (code) => resolve(code ?? 1));
  });
} catch (err) {
  console.error(err);
  exitCode = 1;
} finally {
  serverProc.kill();
}

process.exit(exitCode);
