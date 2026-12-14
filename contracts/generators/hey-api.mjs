// SPDX-License-Identifier: Apache-2.0
// Hey API (@hey-api/openapi-ts): TypeScript clients of the fronts and of the acceptance suite, one
// job each, run by generate.mjs. Every client throws on an error response (throwOnError), so the
// fronts turn it into their typed ProblemError in an interceptor, outside the generated code.
// No post-processor runs (postProcess: []): the output is not formatted by an external command.
import { join } from 'node:path';

const header = [
  '// SPDX-License-Identifier: Apache-2.0',
  '// Generated from contracts/openapi.yaml by Hey API. Do not edit: run "npm run --prefix contracts generate".',
];

// Output folder of each client, relative to the root of the repository.
export const heyApiTargets = {
  angular: 'kicksaas-web-angular/projects/shared/src/api/generated',
  react: 'kicksaas-web-react/packages/shared/src/api/generated',
  acceptance: 'acceptance/src/clients/generated',
};

const output = (root, target) => ({ path: join(root, heyApiTargets[target]), header, postProcess: [], clean: true });

// Returns the jobs for the given contract file and output root.
export function heyApiJobs(input, root) {
  return [
    {
      // Angular: httpResource for reads, SDK functions for writes (one client, HttpClient underneath).
      input,
      output: output(root, 'angular'),
      plugins: [
        { name: '@hey-api/client-angular', throwOnError: true },
        '@hey-api/typescript',
        '@hey-api/sdk',
        { name: '@angular/common', httpRequests: true, httpResources: true },
      ],
    },
    {
      // React: fetch client, SDK functions and TanStack Query options and keys.
      input,
      output: output(root, 'react'),
      plugins: [
        { name: '@hey-api/client-fetch', throwOnError: true },
        '@hey-api/typescript',
        '@hey-api/sdk',
        '@tanstack/react-query',
      ],
    },
    {
      // Acceptance suite: fetch client, given a fetch that goes through Playwright's request context.
      input,
      output: output(root, 'acceptance'),
      plugins: [
        { name: '@hey-api/client-fetch', throwOnError: true },
        '@hey-api/typescript',
        '@hey-api/sdk',
      ],
    },
  ];
}
