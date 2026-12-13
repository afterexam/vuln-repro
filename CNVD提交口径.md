# CNVD 提交口径（由 Fo 代拟，供手动提交）

- 2026-12-13 · CVE-2026-150705（GHSA-3q39-wmcx-q397）· goshs bulkDownload fail-open 未授权越权下载（本地复现 2.1.9 畸形+不可读 ACL 两场景，main 2dc4a11 修复编译对照通过；v2.2.0 尚未发布）· 待提交 · 细节见 cve-2026-150705-goshs-bulkdownload/README.md
- 2026-12-12 · CVE-2026-140097（GHSA-p4f5-76q4-ffq7）· Vite dev server 文件读取（本地复现 6.4.5，6.4.6 已修复；RCE 未复现已说明原因）· 待提交（KEV due 2026-12-14，宜尽快）· 细节见 cve-2026-140097-vite-dev-server/README.md

**漏洞标题**：CircleCI MCP Server（@circleci/mcp-server-circleci）run_evaluation_tests 未授权 OS 命令注入漏洞

**CVE 编号**：CVE-2026-95856（GHSA-m9x7-h9px-p447）

**漏洞类型**：操作系统命令注入（CWE-78）

**CVSS 评分**：9.5（Critical，CVSS 4.0）

**受影响产品与版本**：npm 包 `@circleci/mcp-server-circleci` < 0.16.1（官方 README "Shared token (interim)" 远端部署形态下无鉴权可达；stdio/每用户令牌模式下的任意调用者同样可达注入点）

**修复版本**：0.16.1（PR #169，commit a06e26c0）

**漏洞描述**：
run_evaluation_tests 工具根据调用方输入生成 CircleCI 流水线配置并提交执行。promptFiles[].fileName 为无约束字符串，未加引号即插值进生成的 shell 命令（sudo tee 写入段与 python eval.py 执行段两处），调用方可注入任意 shell 命令，在 CircleCI runner 的 job 内以服务器持有的 $CIRCLE_TOKEN 身份执行，可窃取项目 context/环境密钥并获得项目 CI/CD 完全控制面。官方文档的共享令牌远端部署形态下，受影响版本默认不要求请求鉴权（REQUIRE_REQUEST_TOKEN 未设置即关闭鉴权），未鉴权网络调用者可直接利用。

**复现步骤**（本地隔离靶场，未接触任何真实第三方资产）：
1. 安装 @circleci/mcp-server-circleci@0.16.0（Node v22），以远端 HTTP 模式启动（start=remote，REQUIRE_REQUEST_TOKEN 不设置），设置 CIRCLECI_TOKEN 为服务器侧令牌；
2. 将 CIRCLECI_BASE_URL 指向本地 mock CircleCI API（捕获 runPipeline 提交体；真实环境中该步即为真实 API）；
3. 不带任何鉴权头 POST /mcp 调用 run_evaluation_tests，promptFiles[0].fileName 注入 `poc.yml; touch /tmp/foteval_marker; id > /tmp/foteval_whoami #`；
4. 服务端返回成功；捕获的生成配置中出现未转义注入命令；将该 run 块按 runner 语义本地执行，/tmp/foteval_marker 被创建、whoami 写入执行者身份，证明注入命令被 shell 解释执行；
5. 对照组：0.16.1 下同一无鉴权调用返回 401；带鉴权传入元字符 fileName 被 inputSchema 白名单（/^[A-Za-z0-9._-]+$/）拒绝，无执行残留。

**危害说明**：注入命令在 CI job 内执行，可读取 job 与 context 全部密钥（云凭证、registry 凭据、OIDC 身份），并以项目令牌触发/回滚任意流水线。

**修复建议**：升级至 0.16.1；无法立即升级时远端部署显式设置 REQUIRE_REQUEST_TOKEN=true（0.16.1 默认 fail-closed，属破坏性变更）；入口 TLS 不构成缓解。

**参考**：
- https://github.com/CircleCI-Public/mcp-server-circleci/security/advisories/GHSA-m9x7-h9px-p447
- https://github.com/CircleCI-Public/mcp-server-circleci/pull/169

---

# （二）SQLite MCP Server create_table 多语句走私 SQL 注入漏洞

**漏洞标题**：SQLite MCP Server（isaacgounton/sqlite-mcp-server）create_table 工具多语句走私 SQL 注入漏洞

**CVE 编号**：CVE-2026-77631（GHSA-459m-cfmm-c26v）

**漏洞类型**：SQL 注入（CWE-89）

**CVSS 评分**：9.3（Critical）

**受影响产品与版本**：isaacgounton/sqlite-mcp-server < 1.1.0（npm 包 sqlite-mcp-server；stdio 与 Streamable HTTP 双传输均经同一 create_table 入口）

**修复版本**：1.1.0（commit 5e5d8d7，PR #3；1.1.1 另引入 HTTP 鉴权 fail-closed）

**漏洞描述**：
create_table 工具的校验函数 validateCreateTableQuery() 仅检查语句以 "create table" 开头，未调用 queryHasMultipleStatements()（同文件的 read_query/write_query 校验均调用该函数）。调用方在合法 CREATE TABLE 语句后以分号拼接任意 SQL（DROP/DELETE/UPDATE/SELECT），整串通过校验后被 SQL 引擎逐句执行。Streamable HTTP 部署在 1.1.1 之前不强制鉴权，未鉴权远程调用者可对目标数据库任意读、写、删。

**复现步骤**（本地隔离靶场，未接触任何真实第三方资产）：
1. 检出漏洞版 commit bc3207b（v1.0.0）构建，文件库预置 secrets 表 1 行，HTTP 模式启动（端口 8030，无鉴权）；
2. 无鉴权调用 create_table，query 为 "CREATE TABLE poc_notes (id INTEGER PRIMARY KEY); DROP TABLE secrets;"，服务端返回成功；
3. list_tables 确认 secrets 已消失，read_query 读 secrets 报 "no such table: secrets"；外部直读数据库文件确认 secrets 已被 DROP 且破坏持久化落盘；
4. 对照组：修复版 1.1.0（commit 4146b0a）同一载荷被拒（error -32602 "Multiple statements are not allowed"），secrets 表与数据完整。

**危害说明**：未鉴权远程调用者可执行任意 SQL，实现对目标库数据销毁、篡改与窃取；文件库模式下破坏持久化。

**修复建议**：升级至 1.1.0（建议 1.1.1 并启用 MCP_AUTH_TOKEN）；无法升级时将 HTTP 端口置于鉴权代理之后。

**参考**：
- https://github.com/isaacgounton/sqlite-mcp-server/security/advisories/GHSA-459m-cfmm-c26v
- https://github.com/isaacgounton/sqlite-mcp-server/commit/5e5d8d77dc07779710cdb48fff8b2755f7df58b5

**漏洞标题**：goshs bulkDownload 处理器 fail-open 未授权越权下载漏洞（.goshs ACL 不可读或格式错误时绕过鉴权）

**CVE 编号**：CVE-2026-150705（GHSA-3q39-wmcx-q397）

**漏洞类型**：授权绕过 / 未安全失败（CWE-863 Incorrect Authorization / CWE-636 Not Failing Securely）

**CVSS 评分**：5.9（CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:N/A:N，GitHub 官方 advisory 口径；第三方 VulnCheck 定级 8.7 高危）

**受影响产品与版本**：goshs（Go module goshs.de/goshs/v2）2.1.1 – 2.1.9（v2.1.9 为最新 release，2026-12-07）

**修复版本**：v2.2.0（截至 2026-12-13 尚未发版；修复 commit 2dc4a11 已合入 main，PR #384，2026-12-11）

**漏洞描述**：
`findEffectiveACL` 对不可读目录、悬空/不可读的 `.goshs` ACL 文件、JSON 畸形 ACL 返回 `denyAllAuth` + error（fail-closed 设计）。普通文件处理器将 deny ACL 交给 `applyCustomAuth` 正确拒绝（401），但 bulkDownload 处理器（httpserver/updown.go 单文件入队与 zip walker 两处）用 `if aclErr == nil` 包住鉴权检查，错误路径上 deny ACL 被丢弃，文件无任何鉴权判断即写入 zip。匿名攻击者用 `GET /?bulk&file=<路径>` 可下载受目录级 ACL（auth 规则或 block list）保护的任意文件或整个子树。

**复现步骤**（本地隔离靶场，未接触任何真实第三方资产）：
1. goshs v2.1.9（官方 release linux amd64）以 `goshs -d web -p 8080` 启动，无全局凭据；
2. 布置金丝雀：`gated/.goshs` 内容为非法 JSON（`{ this is not valid json`），`gated/secret.txt` 为金丝雀文件；
3. `GET /gated/secret.txt` → 401（正常路径 fail-closed 在位）；
4. `GET /?bulk&file=/gated/secret.txt` → 200，返回 zip 内含 `gated/secret.txt`，金丝雀正文完整可读，越权泄露成立；
5. 场景二：`gated2/.goshs` 为合法 JSON 但 chmod 000 不可读，`GET /gated2/secret2.txt` → 401，`GET /?bulk&file=/gated2/secret2.txt` → 200 且 zip 内含金丝雀；
6. 修复对照：从 main commit 2dc4a11 本地编译（Go 1.26.4），同一套测试中两场景 `?bulk` 均返回 401（fail-closed），公开文件 `?bulk` 仍 200（无功能回归）。

**危害说明**：匿名攻击者可整包读取被目录级 .goshs ACL（auth 或 block list）保护的文件或子树，触发前提恰是该 fail-closed 设计要处置的异常态（ACL 不可读/畸形）。goshs 为单二进制文件服务器，广泛经 Kali、Parrot、Arch AUR 与 Docker 分发，运维侧若存在权限或配置漂移（.goshs 不可读）即落入触发前提，暴露面广。

**修复建议**：升级至 v2.2.0（发布后；紧急可从 main commit 2dc4a11 自行编译）。部署侧保证所有 `.goshs` ACL 文件对服务进程可读且 JSON 合法；无法升级时在反代/ACL 层限制对 `?bulk` 端点的访问。

