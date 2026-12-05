// SPDX-License-Identifier: Apache-2.0
// Validates the whole document against a JSON schema file.
// Spectral ignores a $ref to a file in the options of its `schema` function, so the schema is
// read here and handed to that function. `path` is relative to the linted document.
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { schema } from '@stoplight/spectral-functions';

export default function fileSchema(input, options, context) {
  const file = resolve(dirname(context.document.source), options.path);
  const loaded = JSON.parse(readFileSync(file, 'utf8'));
  return schema(input, { schema: loaded, dialect: 'draft7', allErrors: true }, context);
}
