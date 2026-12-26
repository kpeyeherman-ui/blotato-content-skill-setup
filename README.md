# blotato-content-skill-setup

A Claude plugin for making short videos and posting them to Instagram and Facebook.

- `skills/create-and-post`: makes the video, writes the caption, asks for approval, then publishes. Posts through Composio by default, with Windsor and Blotato as alternatives.
- The other 12 skills are Blotato's official content skills, copied unchanged from [blotato/blotato-mcp](https://github.com/blotato/blotato-mcp) (MIT, see `LICENSE`).
- `.mcp.json`: Blotato's server. Optional; needs a paid Blotato plan.

Brand assets, videos and captions live in a private Google Drive folder named `Content Hub`, not in this repository.

## Quant projects

Separate from the plugin: six Python projects in [`quant-projects`](quant-projects), with results.

## Build the plugin file

```bash
zip -qr blotato-content.plugin .claude-plugin skills .mcp.json LICENSE
```
