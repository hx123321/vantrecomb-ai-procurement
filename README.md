# VANTRE buyer procurement MCP

[中文说明](README.zh-CN.md)

The buyer MCP connects an authorized buyer to VANTRE product information and, where available to that account, their own designs, inquiries, quotations and order tracking. Its production server URL is:

```text
https://api.vantrecomb.com/mcp
```

This is the buyer service, separate from the employee ERP and TEST systems. A remote MCP connection and an optional [buyer workflow skill](skills/vantrecomb-buyer/SKILL.md) are different things: **the skill is not required to connect**, does not configure OAuth, and grants no access.

## Connect an MCP client

**Private-data access is not yet verified end to end.** Production OAuth discovery has not advertised dynamic client registration (DCR) or Client ID Metadata Documents (CIMD). The inspected source enables DCR only when explicitly configured; this does not establish the production setting. A client needs a VANTRE-supported OAuth registration and callback accepted by the service, plus a compatible MCP transport and buyer authorization. A usable public client and a successful buyer sign-in have not been established. Contact [VANTRE support](https://www.vantrecomb.com/support) for the supported client and registration path; do not guess a client ID, callback, or credentials. See [evidence and remaining checks](docs/installation/verification.md).

1. In a compatible MCP client's connection settings, enter the server URL above. Use the client's documented remote MCP and OAuth flow, with a client registration accepted by VANTRE.
2. Review the requested permissions, then complete the normal VANTRE buyer login and consent flow. Website human verification, if requested, belongs to that normal flow.
3. Select the connected buyer service in your client and begin with a read-only prompt below. Available tools depend on the actual deployment and your account's permissions. If the client registration or authorization fails, stop and contact support.

Never share passwords, one-time codes, tokens, client secrets or private callback URLs in chat or repository files. Never use staff or TEST identities to access buyer data.

## Try three reads

Use only data returned for your connected account; these prompts do not request a write:

1. “Using VANTRE Buyer, find available comb products and show their published details.”
2. “Using VANTRE Buyer, what customization capabilities are available for a product? Do not create a design.”
3. “Using VANTRE Buyer, list my quotations and their current status. Do not change them.”

Tool availability and results must be observed in the connected host. Do not assume prices, stock, certifications or delivery dates. A request to create or preview a design may involve a write or queued work; it is not one of the read-only examples above.

## Optional reusable skill

The standalone [`skills/vantrecomb-buyer`](skills/vantrecomb-buyer/SKILL.md) folder contains workflow instructions only, with no connection configuration. Review the file and copy the entire folder into the skills location supported by your chosen client, following that client's own installation instructions. Avoid overwriting an existing skill. Skill installation and MCP setup are separate; connecting and authorizing the buyer service remains necessary for live data. Skill discovery and installation support vary by client.

## Privacy and actions

Only use a buyer account and files you are authorized to use. Share a Logo through the host's supported attachment flow only after reviewing its recipient and the applicable VANTRE and host privacy terms; it may be private commercial artwork. Never paste a signed download URL or share another buyer's quote, file or order. A file selection, design save, rendered preview and inquiry submission are separate outcomes; report only what actually succeeded.

Before any inquiry submission, review the exact product, quantity, design version, contact and other supplied details, and explicitly approve that submission. **An inquiry is not an order.** Quote acceptance, an order request, payment, production and shipment are separate matters with their own effects and permissions; do not infer approval from an inquiry or tool output. If the actual connected server offers a quote decision, inspect the exact action and consequences and explicitly authorize it before execution. Do not make payment or external messages on the buyer's behalf without authorization.

## Common problems

- **No remote MCP option:** check that your client supports remote MCP connections and that your account, workspace administrator and security policy permit them.
- **OAuth client, login or permissions error:** confirm the official endpoint and buyer identity, then use the host's normal reconnect flow. A usable client/registration path may not yet be available; contact VANTRE support. Do not copy credentials or switch to TEST/employee access.
- **403, unavailable tool, or no result:** stop the dependent action and report the actual error. A web security challenge is handled through the normal website flow; it is not permission to bypass it. A listed tool or metadata response does not prove an authenticated action will succeed.

Support: [VANTRE support](https://www.vantrecomb.com/support). Use the official support channel for account and connectivity help; do not send secrets or one-time codes.
