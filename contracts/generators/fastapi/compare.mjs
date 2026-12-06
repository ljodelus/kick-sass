// SPDX-License-Identifier: Apache-2.0
// Compares the specification of the routes of a FastAPI application with the contract: the
// specification is normalized by spec.py, then oasdiff must find no difference at all. Only
// documentation is left out (descriptions, summaries, titles, examples, x- extensions): the backend
// serves the contract file itself, never the specification FastAPI writes.
// spec.py imports the application: it runs with the Python interpreter of the backend (--python),
// whose environment holds the application's dependencies. It needs only FastAPI.
// Usage: node generators/fastapi/compare.mjs --app <module>:<application> [--path <folder>]...
//        [--python <interpreter>]   (default: the interpreter of contracts/.tools/venv)
//        [--contract <file>]        (default: contracts/openapi.yaml)
// Exit code: 0 equal, 1 different, 2 failure.
import { spawnSync } from 'node:child_process';
import { readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { contracts, execute, temporaryDirectory, tools } from '../tools.mjs';

const { parse } = createRequire(join(contracts, 'package.json'))('@stoplight/yaml');

export async function compare({ app, paths = [], python, contract = join(contracts, 'openapi.yaml') }) {
  const installed = await tools(python ? ['oasdiff'] : ['oasdiff', 'python']);
  const work = temporaryDirectory('fastapi');
  try {
    const source = join(work, 'contract.json');
    writeFileSync(source, JSON.stringify(parse(readFileSync(contract, 'utf8'))));
    const spec = join(work, 'fastapi-openapi.normalized.json');
    const base = join(work, 'contract.normalized.json');
    execute(python ?? installed.python, ['-I', join(contracts, 'generators', 'fastapi', 'spec.py'), source, app, spec, base, ...paths]);
    const diff = spawnSync(installed.oasdiff, ['diff', base, spec, '--fail-on-diff', '--format', 'yaml',
      '--exclude-elements', 'description,examples,extensions,summary,title', '--flatten-params',
      '--allow-external-refs=false', '--case-insensitive-headers=false'], { encoding: 'utf8' });
    if (diff.status !== 0 && diff.status !== 1) throw new Error(`oasdiff failed (exit ${diff.status}): ${diff.stderr}`);
    return { equal: diff.status === 0, report: diff.stdout.trim() };
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

if (process.argv[1] && resolve(process.argv[1]) === resolve(contracts, 'generators', 'fastapi', 'compare.mjs')) {
  try {
    const { values } = parseArgs({ options: {
      app: { type: 'string' }, path: { type: 'string', multiple: true }, python: { type: 'string' }, contract: { type: 'string' },
    } });
    if (!values.app) throw new Error('Missing --app <module>:<application>');
    const result = await compare({
      app: values.app,
      paths: (values.path ?? []).map((p) => resolve(p)),
      python: values.python,
      contract: values.contract ? resolve(values.contract) : undefined,
    });
    if (result.equal) {
      console.log('The FastAPI specification is equal to the contract.');
    } else {
      console.error(`The FastAPI specification differs from the contract:\n${result.report}`);
      process.exitCode = 1;
    }
  } catch (error) {
    console.error(error.message);
    process.exitCode = 2;
  }
}
