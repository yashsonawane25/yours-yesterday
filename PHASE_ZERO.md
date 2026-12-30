# Phase 0 · Yours, Yesterday

## What would make someone show this to a friend?

Close a chat mid-fix. Change one of the files. Ask “Where were we?” in a fresh chat. See the last decision, next step and a warning about the changed file, all in a few lines. The agent can check the evidence before following yesterday’s advice.

## What we learned

| Project | Evidence and install shape | Decision |
| --- | --- | --- |
| [Supermemory](https://github.com/supermemoryai/antigravity-supermemory) · MIT | [Node proxy](https://github.com/supermemoryai/antigravity-supermemory/blob/main/scripts/mcp-proxy.js) uses namespaces, authentication and a hosted endpoint. Hooks plus MCP need Node and sign-in. | Separate projects by canonical local root. No sign-in. Copies deliberately stay independent. |
| [Nowledge Mem](https://github.com/nowledge-co/nowledge-mem-google-antigravity) · MIT | Plugin and Mem service. Session start loads working context and recovery can restore it after compaction. | Make reads explicit or intent-triggered. Avoid automatic session injection. |
| [Agent Session Resume](https://github.com/hacktivist123/agent-session-resume) · MIT | Skill or plugin with Python scripts for session discovery and digest generation. | Store the next action explicitly. Skip transcript parsing. |
| [Memori](https://github.com/MemoriLabs/Memori) · Apache 2.0 | [Skill source](https://github.com/MemoriLabs/Memori/blob/main/docs/memori-cloud/mcp/agent-skills.mdx) teaches selective recall and storage alongside MCP. | Skip unrelated prompts. Keep the skill instructions and response small. |

Reviewed upstream docs, proxy source and Memori instructions. No upstream code bundled. No competitor installations or comparative performance claims. License labels describe upstream repositories only. No matching coding tool surfaced in a preliminary name search. This is not trademark clearance.

## Release priorities

1. Local handoff, evidence freshness, independent projects, search and recovery by ID.
2. Bound emitted context in UTF-8 bytes. Expose exact size and a clearly labeled rough token estimate. Test a no-match case.
3. Offer a searchable, offline snapshot on demand. No agents or fabricated activity indicators.
4. Prove installation from a clean ZIP, record reproducible measurements and distinguish host testing from CLI testing.

The user approved a fresh start in an empty directory. The conversation supplies the requirements. There is no prior code or performance baseline here. GitHub popularity is not an acceptance test.
