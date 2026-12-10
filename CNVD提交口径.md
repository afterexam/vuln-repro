# CNVD 提交口径（由 Fo 代拟，供手动提交）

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
