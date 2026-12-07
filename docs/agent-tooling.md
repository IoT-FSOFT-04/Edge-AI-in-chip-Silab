# Agent tooling

## Repository guidance

- `AGENTS.md` points agents to the project architecture and repository-specific
  guardrails.
- `.github/instructions/` contains scoped coding conventions.
- `.github/skills/` contains reusable report and planning workflows. These
  describe how to create deliverables; they do not generate files automatically.

## Silicon Labs Knowledge Base MCP

`.vscode/mcp.json` adds the Silicon Labs documentation MCP endpoint to this
workspace. It provides documentation search; it does not install the Silicon
Labs CLI, build/debug tools, SDK, or firmware components.

Silicon Labs' [VS Code setup guide](https://docs.silabs.com/mcp/latest/mcp-setup/vs-code)
lists VS Code 1.102+ with GitHub Copilot as prerequisites. Confirm the MCP
server appears and can connect in the team's actual Simplicity Studio 6
environment before relying on it; a VS Code workspace config alone does not
prove that a particular Studio installation loads it.

Use the official MCP endpoint and complete any authentication prompt in the
client. Do not put credentials, SDK installation paths, or machine-specific
commands in this workspace file.

## Other tools

- Spec Kit 1.4.8's Copilot SDD scaffold is in `.specify/` and its
  `/speckit-*` workflows are under `.github/skills/`. The scaffold was generated
  with `uvx`; the CLI was not installed globally. The project constitution is
  explicitly a draft; review and ratify it with the team before treating it as
  policy. Start a feature with `/speckit-specify`, then review the generated
  spec, plan, and tasks before implementation.
- Several projects use the name CodeGraph. The reviewed candidate,
  [`isink17/codegraph`](https://github.com/isink17/codegraph), is a local MCP
  indexer and supports C/C++, but its FSL-1.1 license restricts making the
  software available as a commercial product/service primarily derived from
  it. Its README says Go 1.23+, while its `go.mod` declares Go 1.26.0; Go is not
  installed in the current environment. Its documented `codegraph install`
  auto-configuration does not list VS Code Copilot, so that client would need
  separately verified MCP configuration. It has not been installed or
  configured. Confirm the intended usage/license and runtime before adopting
  it; do not assume GitHub itself installs a local MCP server.
