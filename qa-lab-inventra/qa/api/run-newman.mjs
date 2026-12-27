import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import newman from 'newman';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const LAB_ROOT = path.resolve(__dirname, '../..');
const PORT = '18086';
const HEALTH_URL = `http://127.0.0.1:${PORT}/api/health`;
const DB_FILE = path.join(LAB_ROOT, 'reports', 'newman_api.db');
const REPORT_HTML = path.join(LAB_ROOT, 'reports', 'newman-report.html');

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
  await new Promise((resolve, reject) => {
    newman.run(
      {
        collection: path.join(__dirname, 'inventra-collection.json'),
        environment: path.join(__dirname, 'staging.env.json'),
        reporters: ['cli', 'htmlextra'],
        reporter: {
          htmlextra: {
            export: REPORT_HTML,
            title: 'Inventra Lab - Newman API Regression Report',
          },
        },
      },
      (err, summary) => {
        if (err) return reject(err);
        if (summary.run.failures && summary.run.failures.length > 0) {
          exitCode = 1;
        }
        resolve(summary);
      }
    );
  });
} catch (err) {
  console.error(err);
  exitCode = 1;
} finally {
  serverProc.kill();
}

process.exit(exitCode);
