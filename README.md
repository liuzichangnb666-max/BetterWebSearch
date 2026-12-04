# BetterWebSearch for Muse

给 Muse 用的免费联网搜索：不用 key、不用注册账号，本地跑一个 MCP 服务器，默认走 DuckDuckGo 搜索。

上游项目：PhantomPixelDev/BetterWebSearch-MCP（MIT），npm 包 better-web-search-mcp，版本钉死 0.10.0。
本仓库是刘子畅的 Muse 在 2026-11-23 实际装好并在用的整套配置，打包出来方便分享：朋友的 Muse 照着下面装一遍就能用同样的搜索方式。

## 里面有什么

- skill/SKILL.md —— 技能说明：什么时候用它搜（找免费素材、多路并行深挖），什么时候用内置搜索。
- connector/CONNECTOR.md —— 连接器文档：服务器怎么装、怎么调用、已知限制。
- connector/connector.yaml —— 连接器注册文件（无凭证，require_auth: false）。
- connector/bin/client.py —— 调用客户端：起服务器、列工具、调一次工具。

## 安装（给接收方的 Muse 看）

1. 服务器：npm install --ignore-scripts better-web-search-mcp@0.10.0
   --ignore-scripts 是为了绕开某些沙箱里 node-gyp 解压头文件时的 fchown 权限报错。
2. better-sqlite3 是原生模块：如果预编译包不可用，需要本地编译——把对应 Node 版本的头文件手动解到 node-gyp 缓存目录，再在 better-sqlite3 目录里跑 node-gyp rebuild --release。
3. 把 connector/ 整个放进自己的 custom-connectors/custom.better-web-search/，skill/SKILL.md 放进 custom-skills/better-web-search/。
4. 验证：python3 connector/bin/client.py list-tools 能列出 6 个工具（web_search、web_research、deep_search、web_extract、web_find、web_news）即装好。

## 已知限制（原样实测，别误用）

- web_extract 在某些沙箱 VM 里用不了：服务器的 SSRF 守卫会把沙箱 DNS 解析出的内网段地址全拒掉；读网页正文改用浏览器工具。
- DuckDuckGo 会间歇限流共享出口 IP（返回 0 条或 202），等约 60 秒重试通常可通。
- 无 key 时新闻结果没有发布日期，不能当最新消息用。
- 浏览器抽取层默认关闭（环境变量 BETTER_WEB_SEARCH_DISABLE_BROWSER=true）。

## 说明

整套东西里没有任何密钥，本来也不需要。可选的 BRAVE_API_KEY / TAVILY_API_KEY 只走环境变量，不要写进任何文件。
