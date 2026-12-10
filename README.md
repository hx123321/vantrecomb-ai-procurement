# VANTRE buyer procurement MCP

[中文说明](README.zh-CN.md)

The buyer MCP connects an authorized buyer to VANTRE product information and, where available to that account, their own designs, inquiries, quotations and order tracking. Its production server URL is:

```text
https://api.vantrecomb.com/mcp
```

This is the buyer service, separate from the employee ERP and TEST systems. A remote MCP connection and an optional [buyer workflow skill](skills/vantrecomb-buyer/SKILL.md) are different things: **the skill is not required to connect**, does not configure OAuth, and grants no access.

**Connection availability is not yet verified end to end.** Public discovery metadata has been observed for this domain, but that does not establish a working login or available client registration. The inspected SITE source implements dynamic client registration only when explicitly enabled; its default is disabled. Production enablement, a usable public registered client, and successful authorization from ChatGPT have not been established. If your host cannot obtain an accepted OAuth client, ask VANTRE support for the supported connection path; do not guess a client ID, redirect URL, or credentials. CIMD and DCR support in ChatGPT does not establish either mode is enabled by VANTRE. See [evidence and remaining checks](docs/installation/verification.md).

## Connect from ChatGPT on the web

These are the documented ChatGPT controls, subject to your account, workspace permissions and security restrictions; labels and availability may change. Follow [OpenAI's current custom MCP guide](https://developers.openai.com/api/docs/guides/custom-mcp-server).

1. Open ChatGPT on the web and go to **Plugins → + → Add custom MCP server**.
2. Enter a name such as “VANTRE Buyer” and the server URL above. Select the supported OAuth authentication path for your account. If an accepted client is unavailable, stop and contact VANTRE support.
3. Review the connection warning and create the plugin. Install it in the relevant personal or permitted workspace. Complete the ordinary VANTRE buyer login and consent flow when prompted, and review the requested permissions before approving.
4. In a conversation, select the installed connection with `@` and start with a read-only prompt below. Actual tools and access depend on the deployed server, your host and granted account permissions.

Normal website login can require human verification. Complete it only in the official website flow; never share passwords, one-time codes, tokens, client secrets or private callback URLs in chat or repository files. Never use staff or TEST identities to access buyer data.

## Try three reads

Use only data returned for your connected account; these prompts do not request a write:

1. “Using VANTRE Buyer, find available comb products and show their published details.”
2. “Using VANTRE Buyer, what customization capabilities are available for a product? Do not create a design.”
3. “Using VANTRE Buyer, list my quotations and their current status. Do not change them.”

Tool availability and results must be observed in the connected host. Do not assume prices, stock, certifications or delivery dates. A request to create or preview a design may involve a write or queued work; it is not one of the read-only examples above.

## Optional reusable skill

The standalone [`skills/vantrecomb-buyer`](skills/vantrecomb-buyer/SKILL.md) folder contains only workflow instructions and no connection configuration. Review it before use. For a Codex project that supports local skills, copy that folder into the project's `.agents/skills/` directory, avoiding overwriting an existing skill, and start a new session. For example, from a checkout in a shell with the target project as the current directory:

```sh
mkdir -p .agents/skills
cp -R /path/to/vantrecomb-ai-procurement/skills/vantrecomb-buyer .agents/skills/
```

Replace the source path with your checkout. If the destination already exists, review it first instead of running the copy. Skill installation and MCP setup are separate; connecting and authorizing the buyer service remains necessary for live data. This copy procedure is for Codex local skills; no ChatGPT web skill installation is asserted here. See the [OpenAI skills documentation](https://developers.openai.com/plugins/concepts/skills).

## Privacy and actions

Only use a buyer account and files you are authorized to use. Share a Logo through the host's supported attachment flow only after reviewing its recipient and the applicable VANTRE and host privacy terms; it may be private commercial artwork. Never paste a signed download URL or share another buyer's quote, file or order. A file selection, design save, rendered preview and inquiry submission are separate outcomes; report only what actually succeeded.

Before any inquiry submission, review the exact product, quantity, design version, contact and other supplied details, and explicitly approve that submission. **An inquiry is not an order.** Quote acceptance, an order request, payment, production and shipment are separate matters with their own effects and permissions; do not infer approval from an inquiry or tool output. If the actual connected server offers a quote decision, inspect the exact action and consequences and explicitly authorize it before execution. Do not make payment or external messages on the buyer's behalf without authorization.

## Common problems

- **No custom MCP option:** check that you are on ChatGPT web and that your account, workspace administrator and security policy permit custom MCP servers.
- **OAuth client, login or permissions error:** confirm the official endpoint and buyer identity, then use the host's normal reconnect flow. A usable client/registration path may not yet be available; contact VANTRE support. Do not copy credentials or switch to TEST/employee access.
- **403, unavailable tool, or no result:** stop the dependent action and report the actual error. A web security challenge is handled through the normal website flow; it is not permission to bypass it. A listed tool or metadata response does not prove an authenticated action will succeed.

Support: [VANTRE support](https://www.vantrecomb.com/support). Use the official support channel for account and connectivity help; do not send secrets or one-time codes.
