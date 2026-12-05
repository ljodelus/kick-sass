// SPDX-License-Identifier: Apache-2.0
// Cross-references of contracts/modules.yaml that a JSON schema cannot express:
// - module ids and contexts are unique, as are the ids of the other readers;
// - a module calls only known modules of a lower level, never itself;
// - a granted view is published by a known module of a lower level than its reader.
// Lower levels only means the graph of synchronous dependencies has no cycle.

// The schema rule reports a malformed file; this rule only skips what it cannot read.
function list(value) {
  return Array.isArray(value) ? value : [];
}

function moduleOfView(ref) {
  const [schemaName, view] = ref.split('.');
  return { owner: schemaName.slice(0, -'_api'.length), view };
}

function checkDuplicates(items, key, path, label) {
  const seen = new Set();
  const results = [];
  items.forEach((item, index) => {
    const value = item?.[key];
    if (value === undefined) return;
    if (seen.has(value)) {
      results.push({ message: `Duplicate ${label} "${value}".`, path: [...path, index, key] });
    }
    seen.add(value);
  });
  return results;
}

function checkViews(refs, reader, byId, path) {
  const results = [];
  list(refs).forEach((ref, index) => {
    if (typeof ref !== 'string' || !ref.includes('_api.')) return;
    const { owner, view } = moduleOfView(ref);
    const publisher = byId.get(owner);
    const at = [...path, index];
    if (!publisher) {
      results.push({ message: `View "${ref}" belongs to no declared module.`, path: at });
    } else if (!list(publisher.views).includes(view)) {
      results.push({ message: `Module "${owner}" publishes no view "${view}".`, path: at });
    } else if (reader && owner === reader.id) {
      results.push({ message: `Module "${reader.id}" reads its own tables, not its own view "${ref}".`, path: at });
    } else if (reader && !(publisher.level < reader.level)) {
      results.push({
        message: `Module "${reader.id}" (level ${reader.level}) may not read "${ref}": "${owner}" is not of a lower level (${publisher.level}).`,
        path: at,
      });
    }
  });
  return results;
}

export default function moduleGraph(input) {
  const modules = list(input?.modules);
  const readers = list(input?.other_readers);
  const byId = new Map(modules.filter((m) => m && typeof m.id === 'string').map((m) => [m.id, m]));
  const results = [
    ...checkDuplicates(modules, 'id', ['modules'], 'module id'),
    ...checkDuplicates(modules, 'context', ['modules'], 'context'),
    ...checkDuplicates(readers, 'id', ['other_readers'], 'reader id'),
  ];

  modules.forEach((module, index) => {
    if (!module) return;
    list(module.calls).forEach((target, callIndex) => {
      const callee = byId.get(target);
      const at = ['modules', index, 'calls', callIndex];
      if (!callee) {
        results.push({ message: `Module "${module.id}" calls an undeclared module "${target}".`, path: at });
      } else if (target === module.id) {
        results.push({ message: `Module "${module.id}" calls itself.`, path: at });
      } else if (!(callee.level < module.level)) {
        results.push({
          message: `Module "${module.id}" (level ${module.level}) may not call "${target}" (level ${callee.level}): only lower levels.`,
          path: at,
        });
      }
    });
    results.push(...checkViews(module.reads_views, module, byId, ['modules', index, 'reads_views']));
  });

  readers.forEach((reader, index) => {
    results.push(...checkViews(reader?.reads_views, null, byId, ['other_readers', index, 'reads_views']));
  });
  return results;
}
