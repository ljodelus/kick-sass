// SPDX-License-Identifier: Apache-2.0
// Generates, from the contract, the code that depends on it, and replaces each "generated" folder:
// - Spring: controller interfaces and DTOs (openapi-generator, spring.yaml);
// - FastAPI: Pydantic models (datamodel-code-generator, pydantic.yaml) and a copy of the contract,
//   which the backend serves at /openapi.yaml; the routes are written by hand and their
//   specification is compared with the contract (fastapi/compare.mjs);
// - Angular, React and the acceptance suite: TypeScript clients (Hey API, hey-api.mjs).
// Usage: node generators/generate.mjs [--input <contract>] [--root <folder>] [--only <a,b>]
// Defaults: contracts/openapi.yaml, the root of the repository, every generator.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, relative, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { createRequire } from 'node:module';
import { createClient } from '@hey-api/openapi-ts';
import { heyApiJobs, heyApiTargets } from './hey-api.mjs';
import { contracts, execute, run, temporaryDirectory, tools } from './tools.mjs';

const here = join(contracts, 'generators');
const { parse } = createRequire(join(contracts, 'package.json'))('@stoplight/yaml');
const notice = 'Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".';

export const targets = {
  spring: 'kicksaas-api-spring/src/main/java/com/afrixsolution/kicksaas/generated',
  pydantic: 'kicksaas-api-fastapi/src/kicksaas/generated',
  ...heyApiTargets,
};

// Files of a folder, recursively.
function files(dir) {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    return statSync(path).isDirectory() ? files(path) : [path];
  });
}

// Replaces a generated folder by a new content; refuses any folder not named "generated".
function replace(target, source) {
  if (basename(target) !== 'generated') throw new Error(`Refused to replace ${target}: not a "generated" folder`);
  rmSync(target, { recursive: true, force: true });
  mkdirSync(target, { recursive: true });
  cpSync(source, target, { recursive: true });
}

// Line feeds only, and one final line feed, whatever the platform of the generator.
function normalize(dir) {
  for (const file of files(dir)) {
    const text = readFileSync(file, 'utf8');
    const normal = `${text.replace(/\r\n/g, '\n').replace(/\s+$/, '')}\n`;
    if (normal !== text) writeFileSync(file, normal);
  }
}

// Marker of an optional property that is not nullable, written on it by the record template.
const nullRejected = (pkg) => `package ${pkg};

import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * Marks an optional property that is not nullable in the contract: when it is absent, the record
 * component is null; when the request sets it to null, the backend's JSON mapper refuses the request.
 */
@Documented
@Retention(RetentionPolicy.RUNTIME)
@Target({ElementType.RECORD_COMPONENT, ElementType.PARAMETER, ElementType.FIELD, ElementType.METHOD})
public @interface NullRejected {}
`;

function spring(installed, input, root) {
  const work = temporaryDirectory('spring');
  try {
    run('java', ['-jar', installed.openapiGenerator, 'generate', '--config', join(here, 'spring.yaml'),
      '--template-dir', join(here, 'templates', 'spring'), '--input-spec', input, '--output', work]);
    const config = parse(readFileSync(join(here, 'spring.yaml'), 'utf8'));
    const generated = join(work, 'src/main/java/com/afrixsolution/kicksaas/generated');
    const packages = [config.apiPackage, config.modelPackage];
    for (const name of packages) {
      const what = name === config.apiPackage ? 'Controller interfaces' : 'Request and response bodies';
      writeFileSync(join(work, 'src/main/java', ...name.split('.'), 'package-info.java'),
        `/** ${what} of the HTTP API, generated from the contract. */\n@NullMarked\npackage ${name};\n\nimport org.jspecify.annotations.NullMarked;\n`);
    }
    // The marker written by the record template; the backend's JSON mapper gives it its meaning.
    writeFileSync(join(work, 'src/main/java', ...config.modelPackage.split('.'), 'NullRejected.java'),
      nullRejected(config.modelPackage));
    for (const file of files(generated)) {
      writeFileSync(file, `// SPDX-License-Identifier: Apache-2.0\n// ${notice}\n${readFileSync(file, 'utf8')}`);
    }
    normalize(generated);
    replace(join(root, targets.spring), generated);
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

// Options of pydantic.yaml as command-line arguments.
function pydanticArguments() {
  const options = parse(readFileSync(join(here, 'pydantic.yaml'), 'utf8'));
  return Object.entries(options).flatMap(([key, value]) => {
    if (value === true) return [`--${key}`];
    return [`--${key}`, ...(Array.isArray(value) ? value : [value]).map(String)];
  });
}

function pydantic(installed, input, root) {
  const work = temporaryDirectory('pydantic');
  try {
    const http = join(work, 'generated', 'http');
    mkdirSync(http, { recursive: true });
    const { stderr } = execute(installed.datamodelCodegen, ['--input', input, '--output', join(http, 'models.py'),
      '--custom-file-header', `# SPDX-License-Identifier: Apache-2.0\n# ${notice}`, ...pydanticArguments()]);
    // A constraint that Pydantic cannot carry is dropped with a warning: show it, it is a gap of parity.
    for (const line of stderr.split('\n').filter((l) => l.includes('UserWarning:'))) {
      console.warn(`warning (pydantic): ${line.slice(line.indexOf('UserWarning:') + 'UserWarning:'.length).trim()}`);
    }
    writeFileSync(join(work, 'generated', '__init__.py'), `"""Code generated from the contract. ${notice}"""\n`);
    writeFileSync(join(http, '__init__.py'), `"""Request and response bodies of the HTTP API. ${notice}"""\n`);
    // The contract itself, served at /openapi.yaml (the Spring backend copies it at build time).
    cpSync(input, join(work, 'generated', 'openapi.yaml'));
    normalize(join(work, 'generated'));
    replace(join(root, targets.pydantic), join(work, 'generated'));
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

// The files of client/ and core/ are the runtime of Hey API, copied as they are: they keep its MIT
// licence, and the projects do not type-check them (they do not compile with every option of
// TypeScript; Hey API tests them).
const runtimeFolders = new Set(['client', 'core']);
const heyApiHeader = [
  '// SPDX-License-Identifier: MIT',
  '// SPDX-FileCopyrightText: Hey API',
  '// Runtime of the client, copied from @hey-api/openapi-ts. Do not edit: run "npm run --prefix contracts generate".',
  '// @ts-nocheck',
].join('\n');

function relicenseRuntime(dir) {
  for (const file of files(dir).filter((f) => runtimeFolders.has(basename(dirname(f))))) {
    const lines = readFileSync(file, 'utf8').split('\n');
    if (lines[0] !== '// SPDX-License-Identifier: Apache-2.0') throw new Error(`Unexpected header in ${file}`);
    writeFileSync(file, [heyApiHeader, ...lines.slice(2)].join('\n'));
  }
}

async function typescript(input, root, only) {
  const jobs = heyApiJobs(input, root)
    .filter((job) => only.has(Object.keys(heyApiTargets).find((t) => job.output.path === join(root, heyApiTargets[t]))))
    .map((job) => ({ ...job, logs: { file: false, level: 'silent' } }));
  if (jobs.length > 0) await createClient(jobs);
  for (const job of jobs) {
    relicenseRuntime(job.output.path);
    normalize(job.output.path);
  }
}

export async function generate({ input = join(contracts, 'openapi.yaml'), root = join(contracts, '..'), only = Object.keys(targets) } = {}) {
  const selected = new Set(only);
  const unknown = [...selected].filter((t) => !(t in targets));
  if (unknown.length > 0) throw new Error(`Unknown generator: ${unknown.join(', ')}`);
  if (!existsSync(input)) throw new Error(`Contract not found: ${input}`);
  const installed = await tools([
    ...(selected.has('spring') ? ['openapiGenerator'] : []),
    ...(selected.has('pydantic') ? ['python'] : []),
  ]);
  if (selected.has('spring')) spring(installed, input, root);
  if (selected.has('pydantic')) pydantic(installed, input, root);
  await typescript(input, root, selected);
  return [...selected].map((t) => relative(root, join(root, targets[t])).replaceAll('\\', '/'));
}

if (process.argv[1] && resolve(process.argv[1]) === resolve(here, 'generate.mjs')) {
  const { values } = parseArgs({ options: { input: { type: 'string' }, root: { type: 'string' }, only: { type: 'string' } } });
  const written = await generate({
    input: values.input && resolve(values.input),
    root: values.root && resolve(values.root),
    only: values.only?.split(','),
  });
  for (const folder of written) console.log(`generated ${folder}`);
}
