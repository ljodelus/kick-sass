// SPDX-License-Identifier: Apache-2.0
// Tests of the code generation (npm run test:generators):
// - the generators run on sample.yaml merged into openapi.yaml, twice, with the same result;
// - the Spring, Pydantic and TypeScript outputs have the expected form (records, closed requests,
//   clients that throw), and the acceptance client compiles;
// - the FastAPI comparison finds no difference for equal_app.py and finds the faults of
//   faulty_app.py; on the sample, it finds only the known gaps listed below;
// - the generated folders of the repository are those of the contract (no forgotten generation);
// - the Spring template override still names the pinned openapi-generator version.
import { readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { compare } from '../fastapi/compare.mjs';
import { generate, targets } from '../generate.mjs';
import { contracts, execute, temporaryDirectory, tools } from '../tools.mjs';
import { sampleContract } from './merge.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const repository = join(contracts, '..');
const { parse } = createRequire(join(contracts, 'package.json'))('@stoplight/yaml');

// Differences between the FastAPI specification of the sample and the sample contract that are
// still expected: each one waits for a decision of the project (see contracts/generators/README.md).
const knownGaps = new Set(['created_at', 'email', 'errors', 'instance', 'lifetime_value', 'status', 'type']);

let failures = 0;
function report(label, faults) {
  if (faults.length > 0) {
    failures += 1;
    console.error(`FAIL ${label}: ${faults.join('; ')}`);
  } else {
    console.log(`ok   ${label}`);
  }
}

function files(dir) {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (name === '__pycache__') return [];
    return statSync(path).isDirectory() ? files(path) : [path];
  });
}

// Maps each file of a folder (relative path) to its content.
function tree(dir) {
  return new Map(files(dir).map((f) => [relative(dir, f).replaceAll('\\', '/'), readFileSync(f, 'utf8')]));
}

function sameTree(a, b) {
  const left = tree(a);
  const right = tree(b);
  const names = new Set([...left.keys(), ...right.keys()]);
  return [...names].filter((n) => left.get(n) !== right.get(n)).map((n) => `differs: ${n}`);
}

const missing = (text, needles) => needles.filter((n) => !text.includes(n)).map((n) => `missing "${n}"`);
const present = (text, needles) => needles.filter((n) => text.includes(n)).map((n) => `unexpected "${n}"`);

const work = temporaryDirectory('tests');
try {
  const installed = await tools();
  const sample = join(work, 'sample.json');
  writeFileSync(sample, JSON.stringify(sampleContract(), null, 2));
  const first = join(work, 'first');
  const second = join(work, 'second');
  await generate({ input: sample, root: first });
  await generate({ input: sample, root: second });
  report('generation is reproducible', sameTree(first, second));

  // Spring: interfaces by tag, DTOs as records, no @Email, no @Pattern on a date-time.
  const spring = join(first, targets.spring, 'http');
  const crm = readFileSync(join(spring, 'CrmApi.java'), 'utf8');
  const contact = readFileSync(join(spring, 'model', 'Contact.java'), 'utf8');
  const javaFiles = files(spring).filter((f) => f.endsWith('.java'));
  report('spring: controller interfaces and records', [
    ...missing(crm, ['public interface CrmApi', 'ResponseEntity<ContactPage> listContacts(', 'createContact(',
      'getContact(', 'updateContact(', '@RequestHeader(value = "Idempotency-Key", required = true)']),
    ...missing(contact, ['public record Contact(', '@JsonProperty("display_name")', '@Nullable String displayName']),
    ...missing(readFileSync(join(spring, 'DemoApi.java'), 'utf8'), ['signUpForDemo(']),
    ...javaFiles.flatMap((f) => present(readFileSync(f, 'utf8'), ['constraints.Email', '@Pattern(regexp = "Z$")'])),
    ...javaFiles.filter((f) => !readFileSync(f, 'utf8').startsWith('// SPDX-License-Identifier: Apache-2.0\n'))
      .map((f) => `no licence header: ${relative(spring, f)}`),
  ]);

  // Pydantic: closed requests, tolerant responses.
  const check = `
import sys
sys.path.insert(0, sys.argv[1])
from enum import StrEnum
from pydantic import ValidationError
from kicksaas.generated.http import models as m
faults = []
try:
    m.ContactCreate.model_validate({"email": "jane@example.org", "unknown": 1})
    faults.append("ContactCreate accepts an unknown property")
except ValidationError:
    pass
m.Contact.model_validate({"id": "0192f0c1-7c8e-7d3a-9b1e-3f2a1c4d5e6f", "email": "jane@example.org",
    "status": "ACTIVE", "created_at": "2026-11-20T08:30:00Z", "added_later": True})
if not issubclass(m.ContactStatus, StrEnum):
    faults.append("ContactStatus is not a StrEnum")
try:
    m.ContactPage.model_validate({"items": []})
    faults.append("ContactPage accepts a missing next_cursor")
except ValidationError:
    pass
print("\\n".join(faults))
`;
  const python = execute(installed.python, ['-I', '-c', check, join(first, 'kicksaas-api-fastapi', 'src')]).stdout.trim();
  const models = readFileSync(join(first, targets.pydantic, 'http', 'models.py'), 'utf8');
  report('pydantic: closed requests, tolerant responses', [
    ...python.split('\n').filter(Boolean),
    ...(models.startsWith('# SPDX-License-Identifier: Apache-2.0\n') ? [] : ['no licence header']),
  ]);

  // TypeScript: clients that throw, Angular resources, React queries, acceptance client compiles.
  const typescript = [];
  for (const target of ['angular', 'react', 'acceptance']) {
    const dir = join(first, targets[target]);
    typescript.push(...missing(readFileSync(join(dir, 'client.gen.ts'), 'utf8'), ['throwOnError: true']));
    typescript.push(...missing(readFileSync(join(dir, 'sdk.gen.ts'), 'utf8'), ['export const createContact']));
    typescript.push(...files(dir).filter((f) => !readFileSync(f, 'utf8').startsWith('// SPDX-License-Identifier: Apache-2.0\n'))
      .map((f) => `no licence header: ${relative(first, f)}`));
  }
  typescript.push(...missing(readFileSync(join(first, targets.angular, '@angular', 'common.gen.ts'), 'utf8'), ['listContactsResource']));
  typescript.push(...missing(readFileSync(join(first, targets.react, '@tanstack', 'react-query.gen.ts'), 'utf8'), ['listContactsOptions']));
  // exactOptionalPropertyTypes is left out: the generated client does not compile with it (pending decision).
  const tsconfig = join(work, 'tsconfig.json');
  writeFileSync(tsconfig, JSON.stringify({
    compilerOptions: { strict: true, noUncheckedIndexedAccess: true, noEmit: true, target: 'es2022', module: 'esnext',
      moduleResolution: 'bundler', lib: ['es2022', 'dom', 'dom.iterable'], types: [], verbatimModuleSyntax: true },
    include: [join(first, targets.acceptance, '**', '*.ts').replaceAll('\\', '/')],
  }));
  try {
    execute(process.execPath, [join(contracts, 'node_modules', 'typescript', 'bin', 'tsc'), '-p', tsconfig]);
  } catch (error) {
    typescript.push(`acceptance client does not compile: ${error.message.split('\n').slice(1, 4).join(' ')}`);
  }
  report('typescript: clients of the fronts and of the acceptance suite', typescript);

  // FastAPI comparison: equal, faulty, and the sample with its known gaps.
  const small = join(here, 'fastapi', 'contract.yaml');
  const smallRoot = join(work, 'small');
  await generate({ input: small, root: smallRoot, only: ['pydantic'] });
  const paths = [join(here, 'fastapi'), join(smallRoot, 'kicksaas-api-fastapi', 'src')];
  const equal = await compare({ app: 'equal_app:api', paths, contract: small });
  report('fastapi: equal routes are equal', equal.equal ? [] : [equal.report.slice(0, 500)]);
  const faulty = await compare({ app: 'faulty_app:api', paths, contract: small });
  report('fastapi: faulty routes are reported', faulty.equal ? ['no difference found']
    : missing(faulty.report, ['from: 50', 'to: 500', '- "404"']));
  const sampleRun = await compare({ app: 'sample_app:api', paths: [join(here, 'fastapi'), join(first, 'kicksaas-api-fastapi', 'src')], contract: sample });
  const diff = sampleRun.equal ? {} : parse(sampleRun.report);
  // Names of the properties whose own schema differs, at any depth (a list or an object that only
  // holds a changed property is not itself a difference).
  const changedProperties = (node) => Object.entries(node?.properties?.modified ?? {}).flatMap(([name, d]) => [
    ...(Object.keys(d).some((k) => k !== 'items' && k !== 'properties') ? [name] : []),
    ...changedProperties(d), ...changedProperties(d.items),
  ]);
  const changed = Object.values(diff.components?.schemas?.modified ?? {}).flatMap(changedProperties);
  const operations = Object.values(diff.paths?.modified ?? {}).flatMap((p) => Object.values(p.operations?.modified ?? {}));
  report('fastapi: the sample differs only by the known gaps', [
    ...changed.filter((name) => !knownGaps.has(name)).map((name) => `unexpected difference on ${name}`),
    ...operations.filter((o) => o.parameters || o.securityRequirements || o.responses?.added || o.responses?.deleted)
      .map(() => 'unexpected difference of parameters, security or response codes'),
  ]);

  // The generated folders of the repository are up to date with the contract.
  const current = join(work, 'current');
  await generate({ root: current });
  report('generated folders are up to date (npm run generate)',
    Object.values(targets).flatMap((t) => sameTree(join(current, t), join(repository, t)).map((f) => `${t}: ${f}`)));

  // The template override was copied from the pinned version of openapi-generator.
  const pinned = JSON.parse(readFileSync(join(contracts, 'generators', 'tools.json'), 'utf8')).openapiGenerator.version;
  const template = readFileSync(join(contracts, 'generators', 'templates', 'spring', 'beanValidationCore.mustache'), 'utf8');
  report('spring template matches the pinned openapi-generator', missing(template, [`openapi-generator ${pinned}`]));
} catch (error) {
  failures += 1;
  console.error(`FAIL ${error.stack ?? error.message}`);
} finally {
  rmSync(work, { recursive: true, force: true });
}

process.exit(failures === 0 ? 0 : 1);
