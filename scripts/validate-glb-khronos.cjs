#!/usr/bin/env node
/** Strict Khronos glTF 2.0 conformance gate for one or more GLB files. */
const fs = require('node:fs');
const path = require('node:path');
const validator = require('../tooling/gltf-validator/node_modules/gltf-validator');

async function main() {
  const files = process.argv.slice(2);
  if (!files.length) {
    console.error('Usage: node scripts/validate-glb-khronos.cjs <file.glb> [...]');
    process.exitCode = 2;
    return;
  }
  let failed = false;
  for (const file of files) {
    try {
      const bytes = new Uint8Array(fs.readFileSync(file));
      const report = await validator.validateBytes(bytes, {
        uri: path.basename(file), maxIssues: 1000,
      });
      const errors = report.issues.numErrors;
      const result = {
        file, status: errors === 0 ? 'PASS' : 'FAIL',
        errors, warnings: report.issues.numWarnings,
        infos: report.issues.numInfos,
        messages: report.issues.messages,
      };
      console.log(JSON.stringify(result));
      if (errors) failed = true;
    } catch (error) {
      console.log(JSON.stringify({file, status: 'FAIL', error: String(error)}));
      failed = true;
    }
  }
  if (failed) process.exitCode = 1;
}
main().catch(error => { console.error(error); process.exitCode = 1; });
