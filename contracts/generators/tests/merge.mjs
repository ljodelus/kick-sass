// SPDX-License-Identifier: Apache-2.0
// Merges the sample operations of sample.yaml into a copy of openapi.yaml; prints it as JSON.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const contracts = join(here, '..', '..');
const { parse } = createRequire(join(contracts, 'package.json'))('@stoplight/yaml');

export function sampleContract() {
  const contract = parse(readFileSync(join(contracts, 'openapi.yaml'), 'utf8'));
  const sample = parse(readFileSync(join(here, 'sample.yaml'), 'utf8'));
  const tags = new Set((contract.tags ?? []).map((t) => t.name));
  contract.tags = [...(contract.tags ?? []), ...sample.tags.filter((t) => !tags.has(t.name))];
  contract.paths = { ...contract.paths, ...sample.paths };
  contract.components.schemas = { ...contract.components.schemas, ...sample.schemas };
  return contract;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  process.stdout.write(JSON.stringify(sampleContract(), null, 2));
}
