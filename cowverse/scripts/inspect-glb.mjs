#!/usr/bin/env node
// Prints a compact summary of GLB files: meshes, vertex/triangle counts, bbox, textures.
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { getBounds } from "@gltf-transform/functions";

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
for (const file of process.argv.slice(2)) {
  const doc = await io.read(file);
  const root = doc.getRoot();
  const scene = root.getDefaultScene() ?? root.listScenes()[0];
  const b = getBounds(scene);
  const f = (v) => v.map((x) => x.toFixed(3)).join(", ");
  console.log(`\n== ${file}`);
  console.log(`bbox min [${f(b.min)}] max [${f(b.max)}] size [${f(b.max.map((x, i) => x - b.min[i]))}]`);
  for (const node of root.listNodes()) {
    const mesh = node.getMesh();
    console.log(`node "${node.getName()}" t=[${f(node.getTranslation())}] r=[${f(node.getRotation())}] s=[${f(node.getScale())}] mesh=${mesh ? mesh.getName() : "-"}`);
  }
  for (const mesh of root.listMeshes()) {
    for (const prim of mesh.listPrimitives()) {
      const pos = prim.getAttribute("POSITION");
      const idx = prim.getIndices();
      const mat = prim.getMaterial();
      console.log(`mesh "${mesh.getName()}" verts=${pos.getCount()} tris=${(idx ? idx.getCount() : pos.getCount()) / 3} attrs=${prim.listSemantics().join("|")} mat=${mat?.getName()} rough=${mat?.getRoughnessFactor()} metal=${mat?.getMetallicFactor()} alpha=${mat?.getAlphaMode()} ds=${mat?.getDoubleSided()}`);
    }
  }
  for (const tex of root.listTextures()) {
    const size = tex.getSize();
    console.log(`texture "${tex.getName()}" ${tex.getMimeType()} ${size?.join("x")} ${(tex.getImage().byteLength / 1e6).toFixed(2)}MB`);
  }
  for (const mat of root.listMaterials()) {
    console.log(`material "${mat.getName()}" base=${!!mat.getBaseColorTexture()} normal=${!!mat.getNormalTexture()} mr=${!!mat.getMetallicRoughnessTexture()} occ=${!!mat.getOcclusionTexture()} ext=${mat.listExtensions().map((e) => e.extensionName)}`);
  }
}
