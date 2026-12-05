// SPDX-License-Identifier: Apache-2.0
// The value (a tag of contracts/openapi.yaml) is the id of a module of contracts/modules.yaml.
// `path` locates modules.yaml relative to the linted document. The file is read on each call,
// so a long-running linter never keeps a stale copy; it is small.
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { parse } from '@stoplight/yaml';

export default function declaredModule(input, options, context) {
  const modules = parse(readFileSync(resolve(dirname(context.document.source), options.path), 'utf8'))?.modules;
  const ids = new Set((Array.isArray(modules) ? modules : []).map((m) => m?.id));
  return ids.has(input) ? [] : [{ message: `"${input}" is not a module of ${options.path}.` }];
}
