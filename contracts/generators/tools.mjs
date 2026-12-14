// SPDX-License-Identifier: Apache-2.0
// Installs the code generators that are not npm packages into contracts/.tools/ (ignored by Git):
// - the openapi-generator jar and the oasdiff binary, downloaded from the URLs of tools.json and
//   refused unless their SHA-256 is the pinned one;
// - a Python virtual environment with requirements.txt, installed with --require-hashes.
// An installed tool is reused while it still matches its pin. Run alone to install everything:
//   node generators/tools.mjs
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
export const contracts = join(here, '..');
const toolsDir = join(contracts, '.tools');
const pins = JSON.parse(readFileSync(join(here, 'tools.json'), 'utf8'));
const windows = process.platform === 'win32';

const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

// Runs a command; throws with its output when it fails. Returns its standard output and error.
export function execute(command, args, options = {}) {
  const result = spawnSync(command, args, { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, ...options });
  if (result.error) throw new Error(`${command} could not run: ${result.error.message}`);
  if (result.status !== 0) {
    const output = `${result.stdout ?? ''}${result.stderr ?? ''}`.trim();
    throw new Error(`${basename(command)} ${args.slice(0, 2).join(' ')} failed (exit ${result.status}):\n${output}`);
  }
  return { stdout: result.stdout ?? '', stderr: result.stderr ?? '' };
}

// Runs a command; returns its standard output.
export const run = (command, args, options) => execute(command, args, options).stdout;

// Downloads a pinned file and returns its bytes; refuses any other content.
async function download(url, expected) {
  if (!url.startsWith('https://')) throw new Error(`Refused: ${url} is not an HTTPS URL`);
  const response = await fetch(url, { redirect: 'follow' });
  if (!response.ok) throw new Error(`Download failed (${response.status}): ${url}`);
  const bytes = Buffer.from(await response.arrayBuffer());
  const actual = sha256(bytes);
  if (actual !== expected) throw new Error(`Refused: SHA-256 of ${url} is ${actual}, expected ${expected}`);
  return bytes;
}

async function openapiGenerator() {
  const { version, url, sha256: expected } = pins.openapiGenerator;
  const jar = join(toolsDir, `openapi-generator-cli-${version}.jar`);
  if (!existsSync(jar) || sha256(readFileSync(jar)) !== expected) {
    mkdirSync(toolsDir, { recursive: true });
    writeFileSync(`${jar}.part`, await download(url, expected));
    renameSync(`${jar}.part`, jar);
  }
  run('java', ['-version']);
  return jar;
}

async function oasdiff() {
  const { version, assets } = pins.oasdiff;
  const asset = assets[`${process.platform}-${process.arch}`];
  if (!asset) throw new Error(`No oasdiff binary pinned for ${process.platform}-${process.arch}`);
  const dir = join(toolsDir, `oasdiff-${version}`);
  const binary = join(dir, windows ? 'oasdiff.exe' : 'oasdiff');
  const stamp = join(dir, 'archive.sha256');
  if (!existsSync(binary) || !existsSync(stamp) || readFileSync(stamp, 'utf8') !== asset.sha256) {
    rmSync(dir, { recursive: true, force: true });
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, 'archive.tar.gz'), await download(asset.url, asset.sha256));
    // Relative names: a drive letter ("C:") would be read by tar as a remote host.
    run('tar', ['-xzf', 'archive.tar.gz'], { cwd: dir });
    rmSync(join(dir, 'archive.tar.gz'));
    writeFileSync(stamp, asset.sha256);
  }
  return binary;
}

// Finds a Python interpreter of the pinned minor version.
function systemPython() {
  const candidates = [process.env.KICKSAAS_PYTHON, 'python3', 'python'].filter(Boolean);
  for (const candidate of candidates) {
    const result = spawnSync(candidate, ['-c', 'import sys; print("%d.%d" % sys.version_info[:2])'], { encoding: 'utf8' });
    if (result.status === 0 && result.stdout.trim() === pins.python.version) return candidate;
  }
  throw new Error(`Python ${pins.python.version} not found (tried ${candidates.join(', ')}; set KICKSAAS_PYTHON)`);
}

function python() {
  const venv = join(toolsDir, 'venv');
  const bin = join(venv, windows ? 'Scripts' : 'bin');
  const requirements = join(here, pins.python.requirements);
  const expected = sha256(readFileSync(requirements));
  const stamp = join(venv, 'requirements.sha256');
  if (!existsSync(stamp) || readFileSync(stamp, 'utf8') !== expected) {
    rmSync(venv, { recursive: true, force: true });
    run(systemPython(), ['-m', 'venv', venv]);
    run(join(bin, 'python'), ['-m', 'pip', 'install', '--quiet', '--disable-pip-version-check',
      '--require-hashes', '--no-deps', '--only-binary=:all:', '--requirement', requirements]);
    writeFileSync(stamp, expected);
  }
  return { python: join(bin, 'python'), datamodelCodegen: join(bin, 'datamodel-codegen') };
}

const installers = {
  openapiGenerator: async () => ({ openapiGenerator: await openapiGenerator() }),
  oasdiff: async () => ({ oasdiff: await oasdiff() }),
  python: async () => python(),
};

// Installs the named tools that are missing (all of them by default) and returns their paths:
// openapiGenerator, oasdiff, python (with datamodelCodegen).
export async function tools(names = Object.keys(installers)) {
  const installed = {};
  for (const name of names) Object.assign(installed, await installers[name]());
  return installed;
}

// A fresh temporary directory, under its long name (a Windows short name breaks some tools).
export function temporaryDirectory(prefix) {
  mkdirSync(toolsDir, { recursive: true });
  return mkdtempSync(join(toolsDir, `tmp-${prefix}-`));
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const installed = await tools();
  console.log(`openapi-generator ${run('java', ['-jar', installed.openapiGenerator, 'version']).trim()}`);
  console.log(`oasdiff ${run(installed.oasdiff, ['--version']).trim()}`);
  console.log(run(installed.datamodelCodegen, ['--version']).trim().replace(/^/, 'datamodel-code-generator '));
}
