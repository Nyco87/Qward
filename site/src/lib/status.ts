// Status of a published skill, read from the frontmatter of skills/<name>/SKILL.md:
//   metadata.status       beta | stable | deprecated   (rules: docs/protocol.md of the workspace)
//   metadata.replaced-by  name of the published skill that replaces a deprecated one
// No Astro import here, so tests/status.test.ts can run it with plain Node.

export const STATUSES = ['beta', 'stable', 'deprecated'] as const;
export type Status = (typeof STATUSES)[number];
export interface SkillStatus { status: Status; replacedBy?: string }

/** The `metadata:` keys of a SKILL.md frontmatter (one level, scalar values). */
export function readMetadata(skillMd: string): Record<string, string> {
  const fm = /^---\r?\n([\s\S]*?)\r?\n---/.exec(skillMd);
  if (!fm) return {};
  const block = /^metadata:[ \t]*\r?\n((?:[ \t]+.*(?:\r?\n|$))*)/m.exec(fm[1]);
  if (!block) return {};
  const meta: Record<string, string> = {};
  for (const m of block[1].matchAll(/^[ \t]+([\w-]+):[ \t]*(.*?)[ \t]*$/gm)) {
    meta[m[1]] = m[2].replace(/^(["'])(.*)\1$/, '$2');
  }
  return meta;
}

/**
 * Status of skill `name` from its SKILL.md text. Problems go to `errors` (they fail the build):
 * missing or unknown status, deprecated without replaced-by, replaced-by not published or itself.
 */
export function skillStatus(name: string, skillMd: string, published: readonly string[], errors: string[]): SkillStatus {
  const meta = readMetadata(skillMd);
  const where = `skills/${name}/SKILL.md`;
  const status = meta.status as Status | undefined;
  if (!status) {
    errors.push(`${where}: metadata.status is missing (beta, stable or deprecated)`);
    return { status: 'stable' };
  }
  if (!STATUSES.includes(status)) {
    errors.push(`${where}: unknown metadata.status '${status}' (beta, stable or deprecated)`);
    return { status: 'stable' };
  }
  if (status !== 'deprecated') return { status };

  const replacedBy = meta['replaced-by'];
  if (!replacedBy) errors.push(`${where}: metadata.status is deprecated but metadata.replaced-by is missing`);
  else if (replacedBy === name) errors.push(`${where}: metadata.replaced-by names the skill itself`);
  else if (!published.includes(replacedBy)) errors.push(`${where}: metadata.replaced-by '${replacedBy}' is not a published skill`);
  return { status, replacedBy };
}
