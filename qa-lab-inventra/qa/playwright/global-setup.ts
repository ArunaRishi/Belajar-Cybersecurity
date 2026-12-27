import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const LAB_ROOT = path.resolve(__dirname, '../..');
const PORT = '18085';
const HEALTH_URL = `http://127.0.0.1:${PORT}/api/health`;
const DB_FILE = path.join(LAB_ROOT, 'reports', 'playwright_e2e.db');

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
  throw new Error(`Inventra Lab tidak siap di ${HEALTH_URL} dalam ${timeoutMs}ms`);
}

export default async function globalSetup() {
  fs.mkdirSync(path.dirname(DB_FILE), { recursive: true });
  if (fs.existsSync(DB_FILE)) {
    fs.rmSync(DB_FILE, { force: true });
  }

  const serverProc = spawn('python', [path.join(LAB_ROOT, 'backend', 'server.py')], {
    env: {
      ...process.env,
      PORT,
      INVENTRA_DB_PATH: DB_FILE,
    },
    stdio: 'ignore',
  });

  await waitForHealth();

  return async () => {
    serverProc.kill();
  };
}
