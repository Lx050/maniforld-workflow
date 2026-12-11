#!/usr/bin/env node
/**
 * COWVERSE asset normaliser / optimiser.
 * assets-src/lux3d/<id>.glb  →  public/assets/<out>
 *  - yaw so the head faces +Z, feet on y=0, centred on x/z, uniform scale to target size
 *  - textures → WebP (max 2048 animals / 1024 props), meshopt geometry compression
 * Usage: node scripts/optimize-assets.mjs [id ...]
 */
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, prune, textureCompress, meshopt, getBounds, transformMesh, weld } from "@gltf-transform/functions";
import { MeshoptEncoder } from "meshoptimizer";
import sharp from "sharp";
import { readFile, stat, mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const { assets } = JSON.parse(await readFile(resolve(root, "scripts/asset-normalize.json"), "utf8"));
const wanted = process.argv.slice(2);
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder });

const exists = (p) => stat(p).then(() => true, () => false);

for (const a of assets) {
  if (wanted.length && !wanted.includes(a.id)) continue;
  const src = resolve(root, `assets-src/lux3d/${a.id}.glb`);
  if (!(await exists(src))) { console.log(`skip ${a.id} (no source yet)`); continue; }
  const doc = await io.read(src);
  const scene = doc.getRoot().getDefaultScene() ?? doc.getRoot().listScenes()[0];

  // 1) bake node transforms + yaw into the mesh
  const yaw = (a.yawDeg * Math.PI) / 180;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const rot = [c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1];
  for (const node of doc.getRoot().listNodes()) {
    const mesh = node.getMesh();
    if (!mesh) continue;
    const m = node.getWorldMatrix();
    transformMesh(mesh, mul(rot, m));
    node.setTranslation([0, 0, 0]).setRotation([0, 0, 0, 1]).setScale([1, 1, 1]);
  }
  // 1b) PCA: align the body's long axis with Z (Lux3D poses are sometimes diagonal).
  //      The smallest correction is taken, so yawDeg only needs to be right within ±90°.
  if (a.autoAlign !== false) {
    let n = 0, mx = 0, mz = 0;
    const pts = [];
    const v = [0, 0, 0];
    for (const mesh of doc.getRoot().listMeshes())
      for (const prim of mesh.listPrimitives()) {
        const pos = prim.getAttribute("POSITION");
        for (let i = 0; i < pos.getCount(); i += 3) { pos.getElement(i, v); pts.push(v[0], v[2]); mx += v[0]; mz += v[2]; n++; }
      }
    mx /= n; mz /= n;
    let cxx = 0, czz = 0, cxz = 0;
    for (let i = 0; i < pts.length; i += 2) { const dx = pts[i] - mx, dz = pts[i + 1] - mz; cxx += dx * dx; czz += dz * dz; cxz += dx * dz; }
    const theta = 0.5 * Math.atan2(2 * cxz, cxx - czz); // principal axis angle from +X (in x/z)
    let ang = Math.atan2(-Math.cos(theta), Math.sin(theta));
    while (ang > Math.PI / 2) ang -= Math.PI;
    while (ang <= -Math.PI / 2) ang += Math.PI;
    const ca = Math.cos(ang), sa = Math.sin(ang);
    // (x,z) -> (x ca + z sa, -x sa + z ca)
    const r2 = [ca, 0, -sa, 0, 0, 1, 0, 0, sa, 0, ca, 0, 0, 0, 0, 1];
    for (const mesh of doc.getRoot().listMeshes()) transformMesh(mesh, r2);
    console.log(`${a.id}: PCA correction ${(ang * 180 / Math.PI).toFixed(1)}°`);
  }
  // 2) ground, centre, scale
  let b = getBounds(scene);
  const size = b.max.map((v, i) => v - b.min[i]);
  const fit = a.fit ?? "length";
  const ref = fit === "height" ? size[1] : fit === "width" ? Math.max(size[0], size[2]) : size[2];
  const k = (a.length ?? a.size) / ref;
  const cx = (b.min[0] + b.max[0]) / 2, cz = (b.min[2] + b.max[2]) / 2;
  const fix = [k, 0, 0, 0, 0, k, 0, 0, 0, 0, k, 0, -cx * k, -b.min[1] * k, -cz * k, 1];
  for (const mesh of doc.getRoot().listMeshes()) transformMesh(mesh, fix);
  b = getBounds(scene);

  await doc.transform(
    weld(),
    dedup(),
    prune(),
    textureCompress({ encoder: sharp, targetFormat: "webp", resize: [a.texture ?? 2048, a.texture ?? 2048], quality: 82 }),
    meshopt({ encoder: MeshoptEncoder, level: "medium" }),
  );
  const out = resolve(root, "public/assets", a.out);
  await mkdir(dirname(out), { recursive: true });
  await io.write(out, doc);
  const bytes = (await stat(out)).size;
  console.log(`${a.id} → ${a.out}  ${(bytes / 1e6).toFixed(2)} MB  bbox [${b.min.map((v) => v.toFixed(2))}]→[${b.max.map((v) => v.toFixed(2))}]`);
}

// column-major 4x4 multiply
function mul(a, b) {
  const o = new Array(16).fill(0);
  for (let r = 0; r < 4; r++) for (let col = 0; col < 4; col++) for (let k = 0; k < 4; k++) o[col * 4 + r] += a[k * 4 + r] * b[col * 4 + k];
  return o;
}
