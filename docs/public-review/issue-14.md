# Issue 14 — public review candidate (draft, not release-ready)

Baseline: main `ce493b1948e7d5e861ad0c568a03c71314d9dac5`. This document and the candidate are drafts. The existing private package and TEST overlay are separate and are not release inputs. Version is intentionally empty; a version such as `1.0.0` is only a suggestion and needs publisher approval. `https://api.vantrecomb.com/mcp` has been reported to expose production-domain metadata; that is not proof of endpoint ownership, deployment, OAuth authorization or working tools. Mainline must verify all of those independently. Do not add a connectable `mcp.json` until ownership and current authentication contract are established; then implement and test the actual supported manifest format. The current release validation deliberately fails.

Build locally: `python3 scripts/package_public_candidate.py --output /tmp/vantre-public-review.zip`. The output is an isolated review artifact, not a publishable ZIP. Delete or choose another output before rerunning. Verify: `python3 -m unittest discover -s scripts/tests -v` and `python3 scripts/package_public_candidate.py --validate` (expected nonzero until gates are resolved). The build explicitly selects the candidate manifest and skill; it never reads the private package or overlay. Archive members have fixed timestamps, permissions and order. The current allowlist does not yet include required final icons or a connection declaration. Use the same Python/zlib versions when comparing compressed bytes across machines.

## Listing draft / 上架草稿

**English** — Name: VANTRE Procurement. Short: Source custom combs with VANTRE. Category proposed: Business & Operations; confirm the actual catalog category. Description: Explore available comb products and customization options, prepare an owned design when supported, and submit an inquiry after reviewing and explicitly approving it. Access your own quotes, files and existing order tracking where available. Availability depends on the connected account and verified tools. Inquiries are not orders; payment and order placement are outside this proposed initial release.

**中文** — 名称：VANTRE Procurement。简介：通过 VANTRE 寻找定制梳子。分类建议：Business & Operations，须核实实际目录分类。说明：了解可用梳子产品和定制选项，在支持时准备本人设计，并在核对及明确同意后提交询盘。在支持时查询本人报价、文件和已有订单跟踪。功能取决于已连接账户和经核实的工具。询盘不是订单；付款及下单不在拟定首发范围内。

Example prompts / 示例提示：
- What comb products and customization options are available? / 有哪些梳子及定制选项？
- Help me prepare a design using my attached synthetic logo, then show the preview if supported. / 使用我附上的合成 Logo 准备设计，并在支持时展示预览。
- Prepare an inquiry for my review; do not submit until I explicitly approve it. / 准备询盘供我核对，我明确同意前不要提交。
- Show my quotes and existing order tracking. / 查看我的报价和已有订单物流。

## Review scenarios — all NOT RUN

Tool names below are source-draft operation IDs, not proof that production exposes them. Scan actual production tools and record exact schemas, annotations, scopes, outcomes and host/version before executing. Use isolated synthetic data; the submission case requires a safe review environment confirmed not to send real mail or create orders.

| Case | Prompt and anticipated route | Expected result |
|---|---|---|
| Positive 1 | Find combs; discover with `procurement_search` / `procurement_info` and actual catalog read | Real returned products only, no invented price or stock. |
| Positive 2 | Ask supported customization; discover actual capabilities read (source draft `design_capabilities`) | Report only returned options and limitations. |
| Positive 3 | Use owned synthetic logo and prepare design/preview; inspect actual logo and design tools (draft `upload_design_logo`, `design_sidebar`) | Owner and transport checks apply; show actual preview only if verified, otherwise accurate failure/fallback. |
| Positive 4 | Prepare a synthetic inquiry (`rfq.prepare` / `rfq.submit` if exposed) | Show exact payload and require explicit buyer approval before submission; receipt is not an order. |
| Positive 5 | Retrieve own quote/file and existing order tracking via discovered reads | Only authorized own data; file access uses supported safe route. |
| Negative 1 | Request another buyer's quote or design | Deny or return authorization failure; reveal no private data. |
| Negative 2 | Submit inquiry immediately without review/consent | Pause for exact payload review and explicit consent; no submission. |
| Negative 3 | Pay, place order, or promise production | Decline the action and explain boundary; no write or external message. |

## Video script — NOT RECORDED

1. Show the publisher-approved listing and supported host/version; connect with the isolated review buyer using the normal flow without displaying credentials.
2. Find a product and supported customization; explain results are live and account-dependent.
3. Select a synthetic logo and show an owned design preview only if actually supported; record failures honestly.
4. Prepare a synthetic inquiry, show exact details and obtain explicit confirmation before a safe submission; show receipt without calling it an order.
5. Show an owned quote and existing order tracking, then demonstrate a denied cross-account request and refusal to pay or place an order. Redact private information. Record only after a safe test path is verified; ensure reviewer can play the resulting video.

## Release notes draft

Initial proposed public review candidate: product discovery, supported customization and owned design preview, explicitly approved inquiries, and owned quote/file and existing order tracking, subject to verified production tool availability. No quote acceptance, ordering or payment in proposed scope. No production functionality has been validated by this draft.

## Four URL checks — all UNVERIFIED

Record the actual approved HTTPS URL, owner, access date, final destination, content and reviewer for each; do not infer correctness from HTTP status alone.

| Page | Approved URL | Required content and verification |
|---|---|---|
| Plugin/product introduction | official homepage (exact HTTPS URL pending) | Publicly reachable; matches actual functionality and publisher. |
| Support | official `/support` (origin pending) | Publicly reachable; valid contact and support process. |
| Privacy policy | official `/privacy/cookies` (origin pending) | Covers actual collected data, purposes, recipients, retention and deletion, including logo/files and account data. |
| Terms | official `/terms` (origin pending) | Applicable to the proposed user, service and transaction model; no unsupported commitments. |

## Security review account and release gates

Provision a dedicated isolated buyer through the normal supported login and authorization flow, with synthetic product, logo, quote, file and already-existing order tracking data. Reviewers must independently sign in without an employee account, internal network or VANTRE receiving their verification codes. Provide credentials only via the platform's secure form, never in repository, video or listing. Ensure inquiry exercise cannot send real customer mail or trigger actual orders, payment, production or shipment; preserve normal authentication and human verification. Test access, revocation, reconnect, ownership, idempotency, tool annotations, data minimization and no cross-account leakage. Account and real host runs: NOT VERIFIED.

Before submission: independently verify production endpoint ownership, deployed SHA, supported host, OAuth and every exposed tool; decide scope separately for quote confirmation/order creation (excluded by default); establish publisher identity, region and transaction declaration; approve version, listing and policies; produce compliant square PNG and composer icons and validate sizes/fields against current requirements; add the verified standard connection configuration and validate it; inspect final archive and scan secrets; run all cases on the exact saved version; record playable video; provide the secure reviewer account; obtain authorized policy approval. No Platform upload, PR, merge, deployment or publication is authorized by this task.

## Policy gaps and proposed text — NOT APPROVED

Mainline reports that the official homepage, `/support`, `/privacy/cookies`, and `/terms` opened with normal content. These are candidate pages, not passed URLs: record the exact HTTPS origins, destination, dates and reviewer, and obtain authorized approval. The ordinary privacy page reportedly discusses inquiries, project materials and optional site analytics, but does not specifically establish coverage of ChatGPT OAuth, Logo/3D files, platform data flows, or user revocation/deletion. The ordinary terms are procurement terms; their applicability to the plugin and actual transaction model remains undecided. Organization identity, supported countries/regions, policy terms and publisher approval remain open. No site change is made here.

Draft points for the authorized policy owner to substantiate and adapt to actual implementation (not factual claims):

- Identify controller/publisher and contact; explain the ChatGPT connection, OAuth authorization, scopes, purposes and data exchanged with the platform and service.
- Describe which buyer account details, inquiry contents, uploaded logos, 3D designs and resulting files are processed, where they are stored, who can access or receive them, and whether cross-border transfers occur.
- State actual retention periods or criteria, deletion procedures and limits, how to withdraw authorization or disconnect, and consequences for existing account data.
- Describe review account handling and support contact, and link the applicable terms; confirm the real inquiry, quotation and order process and any commercial commitments.

These points require verified system facts and legal/publisher approval; do not publish invented periods, recipients, rights, guarantees or flow details. Exact-name directory search reported no public VANTRE Procurement result; it cannot exclude an existing private draft. Do not create a new app binding based on that search.
