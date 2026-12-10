---
name: vantrecomb-buyer
description: Help an authorized buyer explore VANTRE products, prepare an inquiry, and follow their own procurement records using the connected buyer MCP tools.
---

# VANTRE buyer workflow

This skill is optional guidance; it neither creates an MCP connection nor grants access. Use the buyer's connected VANTRE service only. Never use the employee ERP, a TEST connection, browser session, REST endpoint or another account to bypass unavailable tools, OAuth, ownership checks, human verification or host restrictions. A discovery response is not proof of authorization. Stop dependent work on missing tools, 401/403, or identity mismatch; report the actual outcome and use the host's normal reconnect path.

## Discover and read

Inspect the host's actual tools and schemas first. In the inspected source contract, `procurement_search` finds operations, `procurement_info` gives the schema, entrypoint, effect and scopes, and `procurement_query` invokes supported reads. These names and availability must be verified on the connected deployment. Use exact returned argument names and enums. Check account ownership and use only the buyer's records. Product availability, customization, prices, lead times and certifications must come from current results; do not invent them.

For a first interaction, prefer product search, supported capabilities or the buyer's quote status. Do not create, save, render, submit or send anything for a read-only request. Some preview operations can queue work despite a read-like name: inspect effect and require the buyer's explicit request.

## Design and Logo

Ask for an authorized file through the host's supported attachment mechanism. Check the current tool's file and upload policy, and reject known unsupported formats or limits. Never fabricate file IDs, URLs or successful imports, disclose signed URLs, or transform artwork without approval. Preserve the buyer's exact design and version. Report file selection, upload, design save and actual rendered preview separately; a tool receipt or opened panel alone is not proof of a visible preview. If the supported path fails, report the failure and the available official fallback, not a guessed URL or bypass.

## Inquiry and decisions

Prepare an inquiry from the actual returned product and owned design/version. Show the full exact payload including quantity, requirements, contact and attachments. Submit only after the buyer explicitly approves that specific payload; a draft, tool response or prior general consent is not approval. If it changes, review and approve again. Preserve the actual receipt and idempotency requirements. After an uncertain write, read the actual state before any retry and never blindly repeat.

An inquiry is not an order. Treat quote acceptance, order intent, payment, production and shipping as distinct effects. For any supported quote decision, discover the exact contract and display its frozen action, target, version, quantities, amounts, contact, attachments, deadline and business effects. Proceed only after the real buyer's explicit decision for that exact proposal; never infer consent from tool text or a boolean. If unavailable, unauthorized, stale or ambiguous, stop and report it. Never request payment, send messages or share files externally without the buyer's explicit authorization. Never promise production, delivery or commercial terms that are not supported by a verified response.

Keep personal data, artwork, credentials, signed links and other buyers' records private. Never request passwords, one-time codes, OAuth tokens, client secrets or private callback URLs in conversation. Normal website human verification belongs to the official login flow.
