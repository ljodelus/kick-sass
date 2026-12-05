// SPDX-License-Identifier: Apache-2.0
// Tests of the project rules, one suite per ruleset:
// - contract: contracts/.spectral.yaml, documents in valid/ and invalid/;
// - modules: contracts/.spectral-modules.yaml, documents in modules/valid/ and modules/invalid/.
// In each suite, valid/*.yaml must produce no result at all, and each invalid/*.yaml declares, on a
// line "# expect: rule-a, rule-b", the rules it must trigger.
// A document is linted in a temporary directory, under the name its rules expect, next to copies
// of the files those rules read.
// Last, the base itself declares every bounded context as a module.
import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, realpathSync, rmSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const contracts = join(here, '..');
const spectral = join(contracts, 'node_modules', '@stoplight', 'spectral-cli', 'dist', 'index.js');
const { parse } = createRequire(join(contracts, 'package.json'))('@stoplight/yaml');

const suites = [
  {
    dir: here,
    ruleset: join(contracts, '.spectral.yaml'),
    name: 'document.yaml',
    copies: ['events/envelope.json', 'modules.yaml'],
  },
  {
    dir: join(here, 'modules'),
    ruleset: join(contracts, '.spectral-modules.yaml'),
    name: 'modules.yaml',
    copies: ['schemas/modules.schema.json'],
  },
];

// Bounded contexts of the base: BC-01 to BC-23, BC-05 having been merged into BC-07.
const baseContexts = Array.from({ length: 23 }, (_, i) => `BC-${String(i + 1).padStart(2, '0')}`).filter((c) => c !== 'BC-05');

function lint(suite, file) {
  // Long path: a Windows short name ("~1") would be read as a JSON Pointer escape.
  const work = mkdtempSync(join(realpathSync.native(tmpdir()), 'kicksaas-rules-'));
  try {
    for (const copy of suite.copies) {
      // Shared files sit at the root of the temporary directory, except the schemas, which keep their folder.
      const target = copy.startsWith('schemas/') ? join(work, copy) : join(work, copy.split('/').pop());
      mkdirSync(dirname(target), { recursive: true });
      copyFileSync(join(contracts, copy), target);
    }
    const target = join(work, suite.name);
    copyFileSync(file, target);
    let out;
    try {
      out = execFileSync(process.execPath, [spectral, 'lint', target, '--ruleset', suite.ruleset, '--format', 'json', '--quiet'], { encoding: 'utf8' });
    } catch (error) {
      out = error.stdout; // Spectral exits with 1 when it finds results.
    }
    return JSON.parse(out || '[]');
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

function yamlFiles(dir) {
  return readdirSync(dir).filter((n) => n.endsWith('.yaml'));
}

let failures = 0;
function fail(message) {
  failures += 1;
  console.error(`FAIL ${message}`);
}

for (const suite of suites) {
  const label = (kind, name) => `${suite.dir === here ? '' : 'modules/'}${kind}/${name}`;
  for (const name of yamlFiles(join(suite.dir, 'valid'))) {
    const results = lint(suite, join(suite.dir, 'valid', name));
    if (results.length > 0) {
      fail(`${label('valid', name)}: ${results.map((r) => `${r.code} at ${r.path.join('.')}`).join('; ')}`);
    } else {
      console.log(`ok   ${label('valid', name)}`);
    }
  }
  for (const name of yamlFiles(join(suite.dir, 'invalid'))) {
    const file = join(suite.dir, 'invalid', name);
    const line = readFileSync(file, 'utf8').split('\n').find((l) => l.startsWith('# expect:'));
    const expected = line ? line.slice('# expect:'.length).split(',').map((s) => s.trim()).filter(Boolean) : [];
    const codes = new Set(lint(suite, file).map((r) => r.code));
    const missing = expected.filter((code) => !codes.has(code));
    if (expected.length === 0 || missing.length > 0) {
      fail(`${label('invalid', name)}: not triggered: ${missing.join(', ') || '(no expectation declared)'}`);
    } else {
      console.log(`ok   ${label('invalid', name)}`);
    }
  }
}

const declared = new Set((parse(readFileSync(join(contracts, 'modules.yaml'), 'utf8')).modules ?? []).map((m) => m.context));
const absent = baseContexts.filter((c) => !declared.has(c));
if (absent.length > 0) {
  fail(`modules.yaml: no module for ${absent.join(', ')}`);
} else {
  console.log(`ok   modules.yaml declares the ${baseContexts.length} bounded contexts of the base`);
}

process.exit(failures === 0 ? 0 : 1);
