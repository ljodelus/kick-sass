// SPDX-License-Identifier: Apache-2.0
// The value (a tag of contracts/openapi.yaml) is the id of a module of contracts/modules.yaml.
// `path` locates modules.yaml relative to the linted document.
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { parse } from '@stoplight/yaml';

const cache = new Map();

function moduleIds(file) {
  if (!cache.has(file)) {
    const modules = parse(readFileSync(file, 'utf8'))?.modules;
    cache.set(file, new Set((Array.isArray(modules) ? modules : []).map((m) => m?.id)));
  }
  return cache.get(file);
}

export default function declaredModule(input, options, context) {
  const ids = moduleIds(resolve(dirname(context.document.source), options.path));
  return ids.has(input) ? [] : [{ message: `"${input}" is not a module of ${options.path}.` }];
}
