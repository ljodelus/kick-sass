// SPDX-License-Identifier: Apache-2.0
// Tests of the project rules, one suite per ruleset:
// - contract: contracts/.spectral.yaml, documents in valid/ and invalid/;
// - modules: contracts/.spectral-modules.yaml, documents in modules/valid/ and modules/invalid/.
// valid/*.yaml must produce no result at all. Each invalid/*.yaml declares its expected results on
// a line "# expect: …", as rule codes ("rule-a") or as rule codes at a path ("rule-a@modules.2.calls.1").
// In the contract suite, every expected result must be among the results; in the modules suite,
// the results must be exactly the expected ones, each at its path.
// A document is linted in a temporary directory, under the name its rules expect, next to copies
// of the files those rules read. Any failure of Spectral other than "results found" fails the test.
// Last, contracts/modules.yaml declares the modules of the base.
import { spawnSync } from 'node:child_process';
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
    label: '',
    dir: here,
    ruleset: join(contracts, '.spectral.yaml'),
    name: 'document.yaml',
    copies: { 'envelope.json': 'events/envelope.json', 'modules.yaml': 'modules.yaml' },
    exact: false,
  },
  {
    label: 'modules/',
    dir: join(here, 'modules'),
    ruleset: join(contracts, '.spectral-modules.yaml'),
    name: 'modules.yaml',
    copies: { 'schemas/modules.schema.json': 'schemas/modules.schema.json' },
    exact: true,
  },
];

// Modules of the base. A derived product may remove the optional ones, never the others.
const baseModules = [
  'identity', 'organizations', 'instance', 'authorization', 'subscriptions', 'consents', 'payments', 'documents',
  'notifications', 'integrations', 'crm', 'esignature', 'sales', 'einvoicing', 'appointments', 'campaigns',
  'helpdesk', 'compliance', 'assistant', 'analytics', 'dataexchange', 'demo',
];
const optionalModules = new Set(['campaigns', 'demo']);

// Lints a document; returns its results, or throws when Spectral fails for another reason.
function lint(suite, file) {
  // Long path: a Windows short name ("~1") would be read as a JSON Pointer escape.
  const work = mkdtempSync(join(realpathSync.native(tmpdir()), 'kicksaas-rules-'));
  try {
    for (const [target, source] of Object.entries(suite.copies)) {
      mkdirSync(dirname(join(work, target)), { recursive: true });
      copyFileSync(join(contracts, source), join(work, target));
    }
    const target = join(work, suite.name);
    copyFileSync(file, target);
    const run = spawnSync(process.execPath, [spectral, 'lint', target, '--ruleset', suite.ruleset, '--format', 'json', '--quiet'], { encoding: 'utf8' });
    // Spectral exits with 0 without results, 1 with results, 2 when it fails.
    if (run.status !== 0 && run.status !== 1) {
      throw new Error(`Spectral failed (exit ${run.status}): ${(run.stderr || run.stdout || '').trim().split('\n')[0]}`);
    }
    try {
      return JSON.parse(run.stdout || '[]');
    } catch {
      throw new Error(`Spectral output is not JSON: ${run.stdout.slice(0, 200)}`);
    }
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

const key = (result) => `${result.code}@${result.path.join('.')}`;

function expectations(file) {
  const line = readFileSync(file, 'utf8').split('\n').find((l) => l.startsWith('# expect:'));
  return line ? line.slice('# expect:'.length).split(',').map((s) => s.trim()).filter(Boolean) : [];
}

// Returns the faults of an invalid document, or an empty list.
function compare(suite, expected, results) {
  if (expected.length === 0) return ['no expectation declared'];
  const found = new Set(results.map(key));
  const codes = new Set(results.map((r) => r.code));
  const missing = expected.filter((e) => (e.includes('@') ? !found.has(e) : !codes.has(e)));
  const faults = missing.length > 0 ? [`not triggered: ${missing.join(', ')}`] : [];
  if (suite.exact) {
    const extra = [...found].filter((k) => !expected.includes(k));
    if (extra.length > 0) faults.push(`unexpected: ${extra.join(', ')}`);
  }
  return faults;
}

let failures = 0;
function report(label, faults) {
  if (faults.length > 0) {
    failures += 1;
    console.error(`FAIL ${label}: ${faults.join('; ')}`);
  } else {
    console.log(`ok   ${label}`);
  }
}

function yamlFiles(dir) {
  return readdirSync(dir).filter((n) => n.endsWith('.yaml'));
}

for (const suite of suites) {
  for (const kind of ['valid', 'invalid']) {
    for (const name of yamlFiles(join(suite.dir, kind))) {
      const file = join(suite.dir, kind, name);
      let faults;
      try {
        const results = lint(suite, file);
        faults = kind === 'valid' ? results.map(key) : compare(suite, expectations(file), results);
      } catch (error) {
        faults = [error.message];
      }
      report(`${suite.label}${kind}/${name}`, faults);
    }
  }
}

const declared = parse(readFileSync(join(contracts, 'modules.yaml'), 'utf8')).modules ?? [];
const base = new Set(declared.filter((m) => m.base === true).map((m) => m.id));
report('modules.yaml declares the modules of the base', [
  ...baseModules.filter((id) => !optionalModules.has(id) && !base.has(id)).map((id) => `missing module "${id}"`),
  ...[...base].filter((id) => !baseModules.includes(id)).map((id) => `"${id}" is not a module of the base`),
]);

process.exit(failures === 0 ? 0 : 1);
