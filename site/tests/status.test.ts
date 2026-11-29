// Status of a skill read from SKILL.md (src/lib/status.ts). Run: npm test (Node >= 22.18, no dependency).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readMetadata, skillStatus } from '../src/lib/status.ts';

const PUBLISHED = ['old-skill', 'new-skill'];
const skillMd = (metadata: string) =>
  `---\nname: old-skill\ndescription: Does things. Use when … Do NOT use for …\nmetadata:\n${metadata}\n---\n\n# Old skill\n\nstatus: not-frontmatter\n`;

function run(metadata: string, name = 'old-skill') {
  const errors: string[] = [];
  return { result: skillStatus(name, skillMd(metadata), PUBLISHED, errors), errors };
}

test('reads the metadata block only, quotes removed, CRLF accepted', () => {
  const md = skillMd('  author: Someone\n  version: "1.0.0"\n  status: beta').replace(/\n/g, '\r\n');
  assert.deepEqual(readMetadata(md), { author: 'Someone', version: '1.0.0', status: 'beta' });
});

test('beta and stable', () => {
  assert.deepEqual(run('  version: "1.0.0"\n  status: beta'), { result: { status: 'beta' }, errors: [] });
  assert.deepEqual(run('  version: "2.0.0"\n  status: stable'), { result: { status: 'stable' }, errors: [] });
});

test('deprecated with a published replaced-by', () => {
  assert.deepEqual(run('  version: "2.3.0"\n  status: deprecated\n  replaced-by: new-skill'), {
    result: { status: 'deprecated', replacedBy: 'new-skill' },
    errors: [],
  });
});

test('deprecated without replaced-by fails', () => {
  const { errors } = run('  version: "2.3.0"\n  status: deprecated');
  assert.match(errors.join('\n'), /replaced-by is missing/);
});

test('deprecated replaced by an unpublished skill, or by itself, fails', () => {
  assert.match(run('  status: deprecated\n  replaced-by: ghost-skill').errors.join('\n'), /'ghost-skill' is not a published skill/);
  assert.match(run('  status: deprecated\n  replaced-by: old-skill').errors.join('\n'), /names the skill itself/);
});

test('missing or unknown status fails', () => {
  assert.match(run('  version: "1.0.0"').errors.join('\n'), /metadata.status is missing/);
  assert.match(run('  version: "1.0.0"\n  status: alpha').errors.join('\n'), /unknown metadata.status 'alpha'/);
});
