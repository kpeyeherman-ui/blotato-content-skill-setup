# blotato-content-skill-setup

A Claude plugin for making short videos and posting them to Instagram and Facebook.

- `skills/create-and-post`: makes the video, writes the caption, asks for approval, then publishes. Posts through Composio by default, with Windsor and Blotato as alternatives.
- `skills/product-brain`: the brain for every product test. One brain folder per product, a "feed the brain" checklist, the reference loop (reel links with your notes, downloaded and watched frame by frame), and a main brain that briefs one sub-agent per video. Videos are then made with the A-to-Z skill.
- The other 12 skills are Blotato's official content skills, copied unchanged from [blotato/blotato-mcp](https://github.com/blotato/blotato-mcp) (MIT, see `LICENSE`).
- `.mcp.json`: Blotato's server. Optional; needs a paid Blotato plan.

Brand assets, videos and captions live in a private Google Drive folder named `Content Hub`, not in this repository.

## Quant projects

Separate from the plugin: six Python projects in [`quant-projects`](quant-projects), with results.

## Build the plugin file

```bash
zip -qr blotato-content.plugin .claude-plugin skills .mcp.json LICENSE
```
