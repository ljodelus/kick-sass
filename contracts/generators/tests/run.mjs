// SPDX-License-Identifier: Apache-2.0
// Tests of the code generation (npm run test:generators):
// - the generators run on sample.yaml merged into openapi.yaml, twice, with the same result;
// - the Spring, Pydantic and TypeScript outputs have the expected form (records, closed requests,
//   null refused on an optional property that is not nullable, strict scalars, clients that throw,
//   licence of the copied client runtime), and the acceptance client compiles with a strict setup;
// - the FastAPI comparison finds no difference for equal_app.py and finds the faults of
//   faulty_app.py; the sample application is equal to the sample contract, with no tolerance;
// - the generated folders of the repository are those of the contract (no forgotten generation);
// - each Spring template override differs from the pinned original only by its declared changes;
// - no Hey API job runs a post-processor (an external command).
import { readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { compare } from '../fastapi/compare.mjs';
import { generate, targets } from '../generate.mjs';
import { heyApiJobs } from '../hey-api.mjs';
import { contracts, execute, run, temporaryDirectory, tools } from '../tools.mjs';
import { sampleContract } from './merge.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const repository = join(contracts, '..');
const templates = join(contracts, 'generators', 'templates', 'spring');

// The changes of each Spring template override, as [original text, text of the copy]. The copy is
// the original of the pinned openapi-generator with these replacements, after its header comment.
const templateChanges = {
  'beanValidationCore.mustache': [
    ['{{^isByteArray}}@Pattern(', '{{^isByteArray}}{{^isDate}}{{^isDateTime}}@Pattern('],
    ['{{/vendorExtensions.x-pattern-message}}) {{/isByteArray}}', '{{/vendorExtensions.x-pattern-message}}) {{/isDateTime}}{{/isDate}}{{/isByteArray}}'],
    ['@Email: useBeanValidation\n'
      + '}}{{#isEmail}}{{#useBeanValidation}}@{{javaxPackage}}.validation.constraints.Email {{/useBeanValidation}}{{!\n'
      + '@Email: performBeanValidation exclusive\n'
      + '}}{{^useBeanValidation}}{{#performBeanValidation}}@org.hibernate.validator.constraints.Email {{/performBeanValidation}}{{/useBeanValidation}}{{/isEmail}}{{!\n', ''],
  ],
  'record.mustache': [
    ['    @JsonSetter(nulls = Nulls.SKIP)\n', '    @NullRejected\n'],
  ],
};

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

  // Spring: interfaces by tag, DTOs as records, null refused where the contract does not allow it,
  // no default list, strings for the formats checked by the domain.
  const spring = join(first, targets.spring, 'http');
  const read = (...path) => readFileSync(join(spring, ...path), 'utf8');
  const javaFiles = files(spring).filter((f) => f.endsWith('.java'));
  report('spring: controller interfaces and records', [
    ...missing(read('CrmApi.java'), ['public interface CrmApi', 'ResponseEntity<ContactPage> listContacts(', 'createContact(',
      'getContact(', 'updateContact(', '@RequestHeader(value = "Idempotency-Key", required = true)']),
    ...missing(read('model', 'Contact.java'), ['public record Contact(', '@JsonProperty("display_name")', '@Nullable String displayName']),
    ...missing(read('DemoApi.java'), ['signUpForDemo(']),
    ...missing(read('model', 'ContactUpdate.java'), ['@NullRejected\n    @Valid \n    @JsonProperty("status")']),
    ...missing(read('model', 'ContactCreate.java'), ['@Nullable String website', '@Nullable String followUpAfter',
      '@Pattern(regexp = "^P(?!$)']),
    ...missing(read('model', 'Problem.java'), ['String type,']),
    ...missing(read('model', 'NullRejected.java'), ['public @interface NullRejected']),
    ...javaFiles.flatMap((f) => present(readFileSync(f, 'utf8'), ['constraints.Email', '@Pattern(regexp = "Z$")',
      'Nulls.SKIP)', 'new ArrayList', '    URI ', '@Nullable URI '])),
    ...javaFiles.filter((f) => !readFileSync(f, 'utf8').startsWith('// SPDX-License-Identifier: Apache-2.0\n'))
      .map((f) => `no licence header: ${relative(spring, f)}`),
  ]);

  // Pydantic: closed requests, tolerant responses, null refused where the contract does not allow
  // it, strict scalars, strings for the formats checked by the domain.
  const check = `
import sys
sys.path.insert(0, sys.argv[1])
from enum import StrEnum
from pydantic import ValidationError
from kicksaas.generated.http import models as m
faults = []
def refused(label, model, data):
    try:
        model.model_validate(data)
        faults.append(label)
    except ValidationError:
        pass
refused("ContactCreate accepts an unknown property", m.ContactCreate, {"email": "jane@example.org", "unknown": 1})
refused("ContactCreate accepts a number for a string", m.ContactCreate, {"email": 12})
refused("ContactCreate accepts a duration that is not ISO 8601", m.ContactCreate, {"email": "jane@example.org", "follow_up_after": "banana"})
refused("ContactCreate accepts a number for a duration", m.ContactCreate, {"email": "jane@example.org", "follow_up_after": 1800})
refused("ContactCreate accepts null on an optional property that is not nullable", m.ContactCreate, {"email": "jane@example.org", "website": None})
refused("ContactUpdate accepts null on an optional property that is not nullable", m.ContactUpdate, {"status": None})
refused("ContactPage accepts a missing next_cursor", m.ContactPage, {"items": []})
refused("Problem accepts a string for a number", m.Problem, {"type": "urn:kicksaas:problem:not-found", "title": "Not found",
    "status": "404", "code": "NOT_FOUND", "correlation_id": "4bf92f3577b34da6a3ce929d0e0e4736"})
created = m.ContactCreate.model_validate({"email": "jane@example.org", "website": "https://example.org", "follow_up_after": "PT30M"})
if created.website != "https://example.org" or created.follow_up_after != "PT30M":
    faults.append("ContactCreate does not keep the strings of uri and duration")
update = m.ContactUpdate.model_validate({"display_name": None})
if update.model_fields_set != {"display_name"} or update.model_dump() != {"display_name": None}:
    faults.append("ContactUpdate does not tell an absent property from a null one")
m.Contact.model_validate({"id": "0192f0c1-7c8e-7d3a-9b1e-3f2a1c4d5e6f", "email": "jane@example.org",
    "status": "ACTIVE", "created_at": "2026-11-20T08:30:00Z", "added_later": True})
if not issubclass(m.ContactStatus, StrEnum):
    faults.append("ContactStatus is not a StrEnum")
print("\\n".join(faults))
`;
  const python = execute(installed.python, ['-I', '-c', check, join(first, 'kicksaas-api-fastapi', 'src')]).stdout.trim();
  const models = readFileSync(join(first, targets.pydantic, 'http', 'models.py'), 'utf8');
  report('pydantic: closed requests, null refused, strict scalars', [
    ...python.split('\n').filter(Boolean),
    ...(models.startsWith('# SPDX-License-Identifier: Apache-2.0\n') ? [] : ['no licence header']),
  ]);

  // TypeScript: clients that throw, Angular resources, React queries, licence of the runtime copied
  // from Hey API, and the acceptance client compiles with the strict options of the projects.
  const typescript = [];
  for (const target of ['angular', 'react', 'acceptance']) {
    const dir = join(first, targets[target]);
    typescript.push(...missing(readFileSync(join(dir, 'client.gen.ts'), 'utf8'), ['throwOnError: true']));
    typescript.push(...missing(readFileSync(join(dir, 'sdk.gen.ts'), 'utf8'), ['export const createContact']));
    for (const file of files(dir)) {
      const runtime = ['client', 'core'].includes(basename(dirname(file)));
      const expected = runtime ? '// SPDX-License-Identifier: MIT\n// SPDX-FileCopyrightText: Hey API\n' : '// SPDX-License-Identifier: Apache-2.0\n';
      const text = readFileSync(file, 'utf8');
      if (!text.startsWith(expected)) typescript.push(`wrong licence header: ${relative(first, file)}`);
      if (runtime !== text.includes('\n// @ts-nocheck\n')) typescript.push(`@ts-nocheck ${runtime ? 'missing' : 'unexpected'}: ${relative(first, file)}`);
    }
  }
  typescript.push(...missing(readFileSync(join(first, targets.angular, '@angular', 'common.gen.ts'), 'utf8'), ['listContactsResource']));
  typescript.push(...missing(readFileSync(join(first, targets.react, '@tanstack', 'react-query.gen.ts'), 'utf8'), ['listContactsOptions']));
  const acceptance = join(first, targets.acceptance);
  writeFileSync(join(work, 'usage.ts'), `import { createContact, getContact, listContacts } from './${relative(work, acceptance).replaceAll('\\', '/')}/index';
export async function usage(): Promise<string> {
  const page = await listContacts({ headers: { 'Organization-Id': '0192f0c1-7c8e-7d3a-9b1e-3f2a1c4d5e6f' }, query: { limit: 20 } });
  const created = await createContact({
    headers: { 'Organization-Id': '0192f0c1-7c8e-7d3a-9b1e-3f2a1c4d5e6f', 'Idempotency-Key': '0192f0c1-7c8e-7d3a-9b1e-3f2a1c4d5e70' },
    body: { email: 'jane@example.org', follow_up_after: 'PT30M' },
  });
  const contact = await getContact({ headers: { 'Organization-Id': created.data.id }, path: { contact_id: created.data.id } });
  return \`\${page.data.items.length} \${contact.data.email}\`;
}
`);
  const tsconfig = join(work, 'tsconfig.json');
  writeFileSync(tsconfig, JSON.stringify({
    compilerOptions: { strict: true, noUncheckedIndexedAccess: true, exactOptionalPropertyTypes: true, noEmit: true,
      target: 'es2022', module: 'esnext', moduleResolution: 'bundler', lib: ['es2022', 'dom', 'dom.iterable'], types: [],
      verbatimModuleSyntax: true },
    include: [join(acceptance, '**', '*.ts').replaceAll('\\', '/'), join(work, 'usage.ts').replaceAll('\\', '/')],
  }));
  try {
    execute(process.execPath, [join(contracts, 'node_modules', 'typescript', 'bin', 'tsc'), '-p', tsconfig]);
  } catch (error) {
    typescript.push(`acceptance client does not compile: ${error.message.split('\n').slice(1, 6).join(' ')}`);
  }
  report('typescript: clients of the fronts and of the acceptance suite', typescript);
  report('typescript: no post-processor runs', heyApiJobs('contract.yaml', work)
    .filter((job) => !Array.isArray(job.output.postProcess) || job.output.postProcess.length > 0)
    .map((job) => `post-processor in ${relative(work, job.output.path)}`));

  // FastAPI comparison: equal, faulty, and the sample application equal to the sample contract.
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
  report('fastapi: the sample routes are equal to the sample contract', sampleRun.equal ? [] : [sampleRun.report.slice(0, 1500)]);

  // The generated folders of the repository are up to date with the contract.
  const current = join(work, 'current');
  await generate({ root: current });
  report('generated folders are up to date (npm run generate)',
    Object.values(targets).flatMap((t) => sameTree(join(current, t), join(repository, t)).map((f) => `${t}: ${f}`)));

  // Each template override is the pinned original with its declared changes, and nothing else.
  const pinned = JSON.parse(readFileSync(join(contracts, 'generators', 'tools.json'), 'utf8')).openapiGenerator.version;
  const originals = join(work, 'templates');
  run('java', ['-jar', installed.openapiGenerator, 'author', 'template', '-g', 'spring', '--library', 'spring-boot', '-o', originals]);
  const templateFaults = [];
  for (const name of readdirSync(templates)) {
    const changes = templateChanges[name];
    if (!changes) {
      templateFaults.push(`${name}: override without declared changes`);
      continue;
    }
    const copy = readFileSync(join(templates, name), 'utf8').replace(/\r\n/g, '\n');
    const header = copy.match(/^\{\{!\n[\s\S]*?\n\}\}/)?.[0];
    if (!header?.includes(`openapi-generator ${pinned} (Apache 2.0)`)) templateFaults.push(`${name}: header does not name openapi-generator ${pinned}`);
    let expected = readFileSync(join(originals, name), 'utf8').replace(/\r\n/g, '\n');
    for (const [from, to] of changes) {
      if (expected.split(from).length !== 2) templateFaults.push(`${name}: the original does not hold once "${from.slice(0, 40)}"`);
      expected = expected.replace(from, to);
    }
    if (header && copy.slice(header.length) !== expected) templateFaults.push(`${name}: differs from the original beyond its declared changes`);
  }
  report('spring templates differ from the pinned originals only by their declared changes', templateFaults);
} catch (error) {
  failures += 1;
  console.error(`FAIL ${error.stack ?? error.message}`);
} finally {
  rmSync(work, { recursive: true, force: true });
}

process.exit(failures === 0 ? 0 : 1);
