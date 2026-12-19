// SPDX-License-Identifier: MIT
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { HACKWISSEN_ENTRIES, HACKWISSEN_MANIFEST_SHA256 } from './catalog.mjs';

test('research families and tool references stay linked to one bound manifest', () => {
  assert.equal(HACKWISSEN_ENTRIES.length, 98);
  assert.equal(new Set(HACKWISSEN_ENTRIES.map(row => row.id)).size, 98);
  assert.equal(HACKWISSEN_ENTRIES.filter(row => row.kind === 'H_RESEARCH_FAMILY').length, 45);
  assert.equal(HACKWISSEN_ENTRIES.filter(row => row.kind !== 'H_RESEARCH_FAMILY').length, 53);
  assert.equal(HACKWISSEN_ENTRIES.filter(row => row.kind === 'H_RESEARCH_FAMILY' && row.oracle_status === 'SUPPLIED').length, 12);
  assert.match(HACKWISSEN_MANIFEST_SHA256, /^[0-9a-f]{64}$/);
  const urls = new Set(HACKWISSEN_ENTRIES.flatMap(row => row.sources));
  assert.equal(urls.size, 154);
  for (const row of HACKWISSEN_ENTRIES) {
    assert.ok(row.title && row.area && row.limitations);
    assert.equal(row.oracle_status, row.oracle ? 'SUPPLIED' : 'UNSPECIFIED');
    if (!row.id.startsWith('B')) assert.ok(row.experiment);
    assert.equal(row.manifest_status, 'RESEARCHED_NOT_MIRRORED');
    assert.equal(row.manifest_checked_on, '2026-12-19');
    assert.ok(row.sources.length);
    for (const url of row.sources) assert.equal(new URL(url).protocol, 'https:');
  }
});

test('existing CLI can find one family without implying an installed tool', () => {
  const raw = execFileSync(process.execPath, [fileURLToPath(new URL('./cli.mjs', import.meta.url)), 'atlas', 'H02'],
    {encoding:'utf8'});
  const result = JSON.parse(raw);
  assert.equal(result.matches, 1);
  assert.equal(result.entries[0].id, 'H02');
  assert.equal(result.entries[0].installed_in_manifest, 'NOT_APPLICABLE');
  assert.equal(result.sourceManifestSha256, HACKWISSEN_MANIFEST_SHA256);
});
