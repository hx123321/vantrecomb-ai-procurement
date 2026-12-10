# VANTRE 买家采购 MCP

[English](README.md)

买家 MCP 可在权限允许时提供 VANTRE 商品信息，以及本人设计、询盘、报价和已有订单跟踪。正式买家服务器地址：

```text
https://api.vantrecomb.com/mcp
```

它与员工 ERP 和 TEST 系统分开。远程 MCP 连接与可选的[买家工作流 skill](skills/vantrecomb-buyer/SKILL.md) 是两回事：**连接不依赖 skill**；skill 只提供工作指引，不配置 OAuth，也不授予权限。

**目前尚未完成端到端连接验证。** 已观察到该域的公开发现元数据，但这不能证明登录成功或公开客户端注册可用。所核对的 SITE 源码仅在明确启用时开放动态客户端注册，默认关闭；生产是否启用、是否存在可用公开注册客户端以及 ChatGPT 是否能成功完成授权，均尚未确证。若宿主无法取得受支持的 OAuth 客户端，请联系 VANTRE 支持确认连接方式；不要猜测客户端 ID、回调或凭据。ChatGPT 支持 CIMD 或 DCR 不代表 VANTRE 已启用其中任何一种。见[证据与待验项目](docs/installation/verification.md)。

## 在 ChatGPT 网页连接

以下是官方记录的界面路径，受账户、工作区权限和安全设置限制，名称也可能变化；请以 [OpenAI 自定义 MCP 指南](https://developers.openai.com/api/docs/guides/custom-mcp-server)为准。

1. 在 ChatGPT 网页打开 **Plugins → + → Add custom MCP server**。
2. 输入名称（例如“VANTRE Buyer”）及上述服务器地址，选择账户实际支持的 OAuth 认证方式。若无法获得受支持的客户端，停止并联系 VANTRE 支持。
3. 阅读连接风险提示并创建插件，在个人空间或允许的工作区安装。出现提示时，通过 VANTRE 买家正常登录及同意流程授权；先核对所请求权限。
4. 在对话中用 `@` 选择已安装的连接，先尝试下列只读提示。实际可用工具和数据取决于部署、宿主及账户授权。

正常网页登录可能要求人机验证；只在官网正常流程中完成，不要在对话或仓库中分享密码、验证码、令牌、客户端密钥或私有回调。不要使用员工或 TEST 身份访问买家数据。

## 三条只读试用

1. “使用 VANTRE Buyer 查找可用梳子，展示已发布的商品详情。”
2. “使用 VANTRE Buyer 查询某个商品支持的定制能力，不要创建设计。”
3. “使用 VANTRE Buyer 列出我的报价及当前状态，不要修改。”

只使用连接实际返回的结果，不推测价格、库存、认证或交期。创建设计或请求预览可能产生写入或排队工作，不属于上述只读试用。

## 可选复用 skill

[`skills/vantrecomb-buyer`](skills/vantrecomb-buyer/SKILL.md) 仅含工作流指引，不带连接配置。使用前请先审阅。对于支持本地 skill 的 Codex 项目，可把该文件夹复制到项目的 `.agents/skills/` 后开启新会话；不要覆盖已有同名 skill。例如在目标项目目录执行：

```sh
mkdir -p .agents/skills
cp -R /path/to/vantrecomb-ai-procurement/skills/vantrecomb-buyer .agents/skills/
```

将来源路径替换为本地检出路径；若目标已存在，先检查，不要执行复制。安装 skill 和连接 MCP 是独立步骤，实时数据仍需完成买家连接和授权。这是 Codex 本地 skill 的说明，未声称 ChatGPT 网页支持此安装方式。参见 [OpenAI skill 说明](https://developers.openai.com/plugins/concepts/skills)。

## 隐私和业务操作

仅使用本人有权使用的买家账户和文件。Logo 可能是私有商业素材；确认接收方及 VANTRE、宿主的适用隐私条款后，才通过宿主支持的附件流程选择文件。不要粘贴签名下载链接或分享其他买家的报价、文件、订单。文件选择、设计保存、预览实际渲染和询盘提交是不同结果，应分别核实。

提交询盘前请核对商品、数量、设计版本、联系资料等完整内容并明确同意该次提交。**询盘不是订单。** 接受报价、请求订单、付款、生产和发货是另行发生的事项，不能从询盘或工具输出推定同意。如果已连接服务提供报价决策，执行前须检查具体动作及后果并明确授权。未经授权不要代付款或对外发送消息。

## 常见问题

- **没有自定义 MCP 入口：**确认使用 ChatGPT 网页，并检查账户、工作区管理员和安全策略是否允许。
- **OAuth 客户端、登录或权限错误：**核对正式地址和买家身份，通过宿主正常重新连接；可用客户端或注册路径可能尚未就绪，联系 VANTRE 支持。不要复制凭据或转用 TEST/员工权限。
- **403、工具不可用或无结果：**停止依赖操作并如实报告。网站安全验证走正常网页流程，不得绕过；发现元数据或列出工具不等于已授权业务操作成功。

支持：[VANTRE 支持页面](https://www.vantrecomb.com/support)。联系支持时不要发送密钥或验证码。
