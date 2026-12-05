// SPDX-License-Identifier: Apache-2.0
// Cross-references of contracts/modules.yaml that a JSON schema cannot express:
// - module ids are unique, as are the ids of the other readers;
// - a module calls or reads only known modules of a lower level, never itself, so the graph of
//   synchronous dependencies has no cycle;
// - no module calls or reads a cross-cutting module, and a module of the base never calls nor
//   reads a module of a derived product;
// - views are published by their module; `api_views` are among the module's views; a view granted
//   through the `api_views` of a called module is not repeated in `reads_views`;
// - an other reader whose role is that of a module is checked as that module.
// The schema rule reports a malformed file: a module whose id is repeated, or whose level is not
// an integer, is left out here, so that one fault gives one result.

function list(value) {
  return Array.isArray(value) ? value : [];
}

// Levels outside the bounds of the schema are reported by it.
function hasLevel(module) {
  return Number.isInteger(module?.level) && module.level >= 0 && module.level <= 20;
}

function duplicates(items, key, path, label) {
  const seen = new Set();
  const repeated = new Set();
  const results = [];
  items.forEach((item, index) => {
    const value = item?.[key];
    if (typeof value !== 'string') return;
    if (seen.has(value)) {
      repeated.add(index);
      results.push({ message: `Duplicate ${label} "${value}".`, path: [...path, index, key] });
    }
    seen.add(value);
  });
  return { results, repeated };
}

// Checks that `reader` may depend on `target`; returns a message, or null when it may.
function dependencyFault(reader, target, what) {
  if (target.id === reader.id) return `Module "${reader.id}" ${what} itself.`;
  if (target.cross_cutting === true) {
    return `Module "${reader.id}" ${what} "${target.id}", a cross-cutting module that no module depends on.`;
  }
  if (reader.base === true && target.base === false) {
    return `Module "${reader.id}" of the base ${what} "${target.id}", a module of a derived product.`;
  }
  if (hasLevel(reader) && hasLevel(target) && !(target.level < reader.level)) {
    return `Module "${reader.id}" (level ${reader.level}) ${what} "${target.id}" (level ${target.level}): only lower levels.`;
  }
  return null;
}

function checkViews(refs, reader, byId, declared, implied, path) {
  const results = [];
  list(refs).forEach((ref, index) => {
    if (typeof ref !== 'string' || !ref.includes('_api.')) return;
    const [schemaName, view] = ref.split('.');
    const owner = schemaName.slice(0, -'_api'.length);
    const publisher = byId.get(owner);
    const at = [...path, index];
    if (!publisher) {
      // A declared module left out (repeated id, invalid level) is already reported.
      if (!declared.has(owner)) results.push({ message: `View "${ref}" belongs to no declared module.`, path: at });
    } else if (!list(publisher.views).includes(view)) {
      results.push({ message: `Module "${owner}" publishes no view "${view}".`, path: at });
    } else if (implied.has(ref)) {
      results.push({ message: `"${ref}" is already granted through the module API "${implied.get(ref)}" that this module calls.`, path: at });
    } else if (reader) {
      const fault = dependencyFault(reader, publisher, `reads "${ref}" of`);
      if (fault) results.push({ message: fault, path: at });
    }
  });
  return results;
}

export default function moduleGraph(input) {
  const modules = list(input?.modules);
  const readers = list(input?.other_readers);
  const ids = duplicates(modules, 'id', ['modules'], 'module id');
  const readerIds = duplicates(readers, 'id', ['other_readers'], 'reader id');
  const results = [...ids.results, ...readerIds.results];

  const checked = modules
    .map((module, index) => ({ module, index }))
    .filter(({ module, index }) => module && typeof module.id === 'string' && hasLevel(module) && !ids.repeated.has(index));
  const byId = new Map(checked.map(({ module }) => [module.id, module]));
  const declared = new Set(modules.map((m) => m?.id).filter((id) => typeof id === 'string'));

  for (const { module, index } of checked) {
    list(module.api_views).forEach((view, viewIndex) => {
      if (!list(module.views).includes(view)) {
        results.push({ message: `Module "${module.id}" reads "${view}" in its API without publishing it.`, path: ['modules', index, 'api_views', viewIndex] });
      }
    });

    const implied = new Map();
    list(module.calls).forEach((target, callIndex) => {
      const callee = byId.get(target);
      const at = ['modules', index, 'calls', callIndex];
      if (!callee) {
        if (!declared.has(target)) {
          results.push({ message: `Module "${module.id}" calls an undeclared module "${target}".`, path: at });
        }
        return;
      }
      const fault = dependencyFault(module, callee, 'calls');
      if (fault) {
        results.push({ message: fault, path: at });
        return;
      }
      list(callee.api_views).forEach((view) => implied.set(`${target}_api.${view}`, target));
    });
    results.push(...checkViews(module.reads_views, module, byId, declared, implied, ['modules', index, 'reads_views']));
  }

  readers.forEach((reader, index) => {
    // A role app_<id> is that of the module <id>: its reads obey the rules of that module.
    const asModule = typeof reader?.role === 'string' ? byId.get(reader.role.slice('app_'.length)) : undefined;
    results.push(...checkViews(reader?.reads_views, asModule ?? null, byId, declared, new Map(), ['other_readers', index, 'reads_views']));
  });
  return results;
}
