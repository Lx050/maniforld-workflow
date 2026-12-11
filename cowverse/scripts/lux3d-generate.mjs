#!/usr/bin/env node
/**
 * COWVERSE · Aholo Lux3D asset pipeline
 *
 * Reads scripts/lux3d-jobs.json, creates Lux3D generation tasks, polls them,
 * downloads the GLB results into public/assets and appends a provenance record
 * to docs/lux3d-log.json (used by docs/ASSETS.md and the asset manifest).
 *
 * Usage:
 *   node scripts/lux3d-generate.mjs                # run every job whose output file is missing
 *   node scripts/lux3d-generate.mjs yak_base ...   # run only the named jobs (re-generates)
 *
 * Auth: set LUX3D_API_KEY (sent as `Authorization: <key>`, no Bearer prefix).
 * Region: LUX3D_BASE_URL defaults to the China station; use
 *   https://api.aholo.ai/global for the international station.
 */
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { readFile, writeFile, mkdir, stat } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const run = promisify(execFile);
const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const BASE = (process.env.LUX3D_BASE_URL ?? "https://api.aholo3d.cn").replace(/\/$/, "");
const KEY = process.env.LUX3D_API_KEY ?? "proxy-injected";
const LOG = resolve(root, "docs/lux3d-log.json");
const POLL_MS = 15000;
const MAX_POLLS = 120;

// curl honours HTTPS_PROXY / CA bundles in sandboxed environments, node's fetch does not.
async function http(method, url, body) {
  const args = ["-sS", "-m", "60", "-X", method, "-H", `Authorization: ${KEY}`, "-H", "Content-Type: application/json"];
  if (body) args.push("-d", JSON.stringify(body));
  args.push(url);
  const { stdout } = await run("curl", args, { maxBuffer: 16 * 1024 * 1024 });
  try {
    return JSON.parse(stdout);
  } catch {
    throw new Error(`Unexpected response from ${url}: ${stdout.slice(0, 300)}`);
  }
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const exists = (p) => stat(p).then(() => true, () => false);

async function readLog() {
  try { return JSON.parse(await readFile(LOG, "utf8")); } catch { return []; }
}
async function appendLog(entry) {
  const log = await readLog();
  log.push(entry);
  await mkdir(dirname(LOG), { recursive: true });
  await writeFile(LOG, JSON.stringify(log, null, 2) + "\n");
}

async function createTask(job, defaults) {
  const params = { ...defaults, ...(job.params ?? {}) };
  const path = job.mode === "img-to-3d" ? "img-to-3d" : "text-to-3d";
  const body = job.mode === "img-to-3d"
    ? { img: job.img, version: params.version, faceCount: params.faceCount, outputFormat: params.outputFormat }
    : { prompt: job.prompt, style: params.style, version: params.version, faceCount: params.faceCount, outputFormat: params.outputFormat };
  for (;;) {
    const res = await http("POST", `${BASE}/lux3d/v1/generate/${path}/task/create`, body);
    if (res.c === "0" && res.d) return { taskId: res.d, request: body };
    if (/CONCURRENCY/i.test(`${res.c} ${res.m}`)) {
      console.log(`[${job.id}] concurrency limit reached, waiting…`);
      await sleep(POLL_MS * 2);
      continue;
    }
    throw new Error(`[${job.id}] create failed: ${JSON.stringify(res)}`);
  }
}

async function waitTask(job, taskId) {
  for (let i = 0; i < MAX_POLLS; i++) {
    const res = await http("GET", `${BASE}/lux3d/v1/generate/task/get?taskid=${taskId}`);
    const status = res?.d?.status;
    if (status === 3) return res.d.outputs ?? [];
    if (status === 4 || status === 6) throw new Error(`[${job.id}] task ${taskId} ended with status ${status}: ${JSON.stringify(res)}`);
    console.log(`[${job.id}] task ${taskId} status=${status} (${i + 1}/${MAX_POLLS})`);
    await sleep(POLL_MS);
  }
  throw new Error(`[${job.id}] task ${taskId} timed out`);
}

async function runJob(job, defaults) {
  const out = resolve(root, job.out);
  const startedAt = new Date().toISOString();
  const { taskId, request } = job.taskId ? { taskId: job.taskId, request: null } : await createTask(job, defaults);
  console.log(`[${job.id}] task ${taskId} created`);
  const outputs = await waitTask(job, taskId);
  const urls = outputs.map((o) => o.content).filter((u) => typeof u === "string");
  const glb = urls.find((u) => /\.glb(\?|$)/i.test(u)) ?? urls[urls.length - 1];
  if (!glb) throw new Error(`[${job.id}] no GLB url in outputs: ${JSON.stringify(outputs)}`);
  await mkdir(dirname(out), { recursive: true });
  await run("curl", ["-sSL", "-m", "600", "-o", out, glb]);
  const size = (await stat(out)).size;
  await appendLog({
    id: job.id, type: job.type, sourceTool: "Aholo Lux3D", generationMode: job.mode,
    taskId, request, sourcePrompt: job.prompt ?? null, sourceReference: job.img ?? null,
    file: job.out, bytes: size, startedAt, finishedAt: new Date().toISOString(),
  });
  console.log(`[${job.id}] saved ${job.out} (${(size / 1e6).toFixed(1)} MB)`);
}

const { defaults, jobs } = JSON.parse(await readFile(resolve(root, "scripts/lux3d-jobs.json"), "utf8"));
const wanted = process.argv.slice(2);
const selected = [];
for (const job of jobs) {
  if (wanted.length ? wanted.includes(job.id) : !(await exists(resolve(root, job.out)))) selected.push(job);
}
if (!selected.length) { console.log("Nothing to generate."); process.exit(0); }
const results = await Promise.allSettled(selected.map((j) => runJob(j, defaults)));
let failed = 0;
results.forEach((r, i) => { if (r.status === "rejected") { failed++; console.error(`FAILED ${selected[i].id}: ${r.reason?.message}`); } });
process.exit(failed ? 1 : 0);
