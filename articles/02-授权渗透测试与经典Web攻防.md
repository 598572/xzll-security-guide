# 从网络安全到 AI 安全 · 系列 02｜授权渗透测试全流程与经典 Web 攻防：ESXi 靶机实操、6 类核心漏洞防御与复测闭环

> 📖 **GitHub 仓库免费公开试读（系列 02）** ｜ [返回仓库总目录](../README.md) ｜ [浏览 01～03 试读索引](./README.md) ｜ [⭐ 加入知识星球解锁 04～08 与下卷 AI 安全全量连载](https://t.zsxq.com/Vvopc)


> **合规与授权说明**：
> 本文所有实操演示均部署在**个人自有 ESXi 物理服务器集群内的隔离节点 `vm-200`（`192.168.1.200:28082`，Ubuntu 22.04.5 LTS）**上，并由本机 Mac 终端在家庭局域网内发起验证，不涉及任何公司或第三方真实系统。文中讨论的授权安全测试流程、无害验证思路与修复复测脚本，**仅限用于个人自有环境学习、企业研发上线前自检，以及取得明确书面授权的合法安全评估**。未获书面授权，严禁对任何外部系统开展扫描或探测。

---

## 开篇：接棒系列 01，从“听懂名词”到“跑通一次完整的授权安全评估”

在上一篇《从网络安全到 AI 安全 · 系列 01｜网络安全全景大扫盲》里，我们把 Web 代理、Burp 全家桶、OWASP Top 10、PoC 和内网横向这些基础概念串成了一张地图。

刚合上笔记，咱们新登场的 **「五人天团」提问课代表——小松鼠（囤囤）** 就举着小爪子跑来找小蝎子发问了：

> **🐿️ 小松鼠（囤囤）**（眨眨眼、举起小爪子）：“哈哈，蝎子老师，上一篇大扫盲我全收藏吃灰……啊不，全记好笔记了！可真到自己项目提测上线，或者要走一次正式授权渗透测试时，整个流程到底先干啥后干啥呀？SQL 注入、XSS、SSRF 这些经典 Web 漏洞，代码层面该怎么验证、怎么改才算真修干净？”
>
> **🟣 小蝎子**（尾灯一亮、敲敲黑板）：“嘿嘿，光背名词确实落不了地。今天这篇 **系列 02**，我把五人天团全叫齐，直接在我自己的 ESXi 服务器上搭好对比靶机，带你从签授权书到跑通自动化复测，完整走一遍。”
>
> **🐿️ 小松鼠（囤囤）**（拍拍爪）：“欧耶！笔记本摊开了，老师开讲吧！”

先贴一下整个「从网络安全到 AI 安全」专栏的连载导航表，方便按顺序对照：

| 卷别 / 篇号 | 主题方向 | 核心内容 | 当前状态 |
| :--- | :--- | :--- | :---: |
| **上卷 · 01** | **网络安全全景大扫盲** | Web 代理、Burp 全家桶、OWASP Top 10:2025、PoC、BAS 攻击模拟、内网穿透与纵深防御 | ✅ 已完成 |
| **上卷 · 02（本篇）** | **授权渗透测试全流程与经典 Web 攻防** | 授权边界与资产梳理、SQL 注入 / XSS / SSRF / XXE / 文件上传 / 反序列化原理与防御、ESXi 靶机实测与复测闭环 | 🔥 **本篇** |
| **上卷 · 03** | **Web 攻防与业务逻辑漏洞深水区** | 越权矩阵、HTTP/2 单包竞态与事务锁陷阱、OAuth2（RFC 9700）与 JWT 攻防、全报文加解密与 Burp Montoya 插件 | 📝 粗稿已完成 |
| **上卷 · 04** | **Nginx 网关安全加固与网站入口防线** | Nginx 5 大配置误配漏洞、防 CC 限流、TLS 1.3 与安全响应头、敏感路径与网页防篡改、开源 WAF 与审计日志 | 🚧 筹备中 |
| **上卷 · 05** | **服务器失陷应急：木马、WebShell 与后门排查** | WebShell 查杀、Java 内存马、挖矿木马、Linux 持久化后门排查 30 分钟止血 SOP | 🚧 筹备中 |
| **上卷 · 06** | **云原生与 K8s 安全攻防实录** | 容器逃逸与 User Namespaces、镜像供应链、RBAC 提权、Cilium 微隔离、Falco/Tetragon eBPF 拦截 | 📝 粗稿已完成 |
| **上卷 · 07** | **DevSecOps 安全左移与公有云配置收敛** | Git 防密钥泄露（Gitleaks）、Semgrep / Trivy CI 卡点、公有云 AK/SK、OSS 与 IAM 最小权限收敛 | 🚧 筹备中 |
| **上卷 · 08** | **一线数据安全与密码学工程实战** | 敏感数据分类分级、API 链路脱敏、防拖库与水印溯源、AES/GCM/国密与 KMS 工程实践 | 🚧 筹备中 |
| **下卷 · 09** | **AI 与大模型安全全景实战** | OWASP LLM & Agentic 双榜、Prompt 注入、RAG 越权、MCP 供应链投毒与 Agent 沙箱 | 📝 粗稿已完成 |
| **下卷 · 10～12** | **AI 安全进阶与 Agent 自动化** | MCP/Skills 与 AI 编程供应链、私有大模型部署与线上护栏、AI Agent 自动化安全审查 | 🚧 筹备中 |
| **长期连载 · 13+（不封顶）** | **开放式安全专题与热点复盘** | 网站拨测/黑链/合规监测、API 与零信任 IAM、业务风控、SOC 溯源、多模态与热点 CVE 持续更新 | 🌱 持续更新 |

这篇开始，后面不管是安全系列、AI 实战、IM 架构、GitHub 热门项目分享还是工程思考文章，全号常驻的 **「蝎子莱莱五人天团」** 都会固定出镜陪大家一起啃干货：

- **小蝎子（严师 / 过来人）**：9 年老兵底盘，负责架构拆解、真机实测与冷静兜底；
- **红狐狸（红队 / 毒舌拆台）**：精明狡黠，专找边界漏洞，热点文里负责冷笑拆台；
- **平头哥（莽撞踩坑王）**：生死看淡不服就干，最爱一把梭上线、不加锁硬刚然后踩坑；
- **小松鼠（囤囤 · 提问课代表）**：普通读者嘴替，爱 Star 吃灰，也最爱举爪发问、疯狂记笔记；
- **小鹦鹉（绿豆 · 复读机 / AI 化身）**：盲信厂商 PPT 和扫描器报告，也常客串大模型本身。

这一篇继续上真机实操：我把一套**零第三方依赖的 Python 教学对比靶机**部署到了自己 ESXi 物理服务器集群的 **`vm-200`（`192.168.1.200:28082`）**节点上（每类漏洞都配了 `/v1` 脆弱对照版和 `/v2` 加固版），再从本机 MacBook Pro 终端发起真机请求和自动化复测。所有命令、回包和下方 4 张终端图都是真实 macOS 终端窗口实拍：

| 实测环境项 | 本篇实际配置 | 说明 |
| :--- | :--- | :--- |
| **本机操作端（MacBook Pro）** | `macOS 13.7.8`（`x86_64`） | 本机原生 Terminal.app 运行 `ssh`、`curl` 与复测脚本 |
| **ESXi 靶机节点 `vm-200`** | `192.168.1.200` · `Ubuntu 22.04.5 LTS`（`xzll-ubuntu2204`） | 运行 `lab_server.py`（监听 `28082` 端口，仅限内网可达） |
| **ESXi 同内网参照节点 `vm-130`** | `192.168.1.130` · `CentOS Linux 7` | 作为 SSRF 内网网段拦截验证的靶标地址 |
| **靶机与复测脚本** | `lab_server.py` + `retest_suite.py` | 仅用 Python 3 标准库，零 pip 依赖，可一键复现 |

先通过 SSH 确认 `vm-200` 靶机服务已经在 `28082` 端口正常监听，再从 Mac 终端请求 `/health` 盘点对照接口清单：

```bash
# 1. 确认自有 ESXi 靶机 vm-200 系统信息与 28082 端口监听状态
ssh vm-200 'hostname && uname -r && ss -tlnp | grep 28082'

# 2. 从本机 Mac 盘点 vm-200 暴露的 /v1 脆弱版与 /v2 加固版接口清单
curl -s http://192.168.1.200:28082/health
```

下面这张是本机 Mac 终端的实际启动和接口盘点实拍，后面几章的所有验证都会直接打在 `192.168.1.200:28082` 这台真实内网靶机上：

![图 1 · Mac 终端真机实拍：ESXi 靶机 vm-200 端口核查与接口清单盘点](./images/pentest-web-guide/shot01-lab-setup-and-recon.webp)

靶机跑通了，咱们顺着一次正式授权安全评估的真实顺序往下走。

---

## 一、授权边界与五阶段工作流：为什么“拿到域名就开扫”是外行做法？

> **🦡 平头哥**（拍拍胸脯）：“哼哼，不就是测个漏洞吗？拿到网址直接冲鸭，开个扫描器一把梭扫完多省事！”
>
> **🟣 小蝎子**（咳咳、敲敲黑板）：“慢着！在没有专职安全团队的公司里，很多人真就这么干——拿到网址猛扫一通，导出一份几十页 PDF 甩群里，结果业务先被扫瘫，法律红线也踩了。”

如果把测试比作给大楼做消防验收，不提前划清哪几层能拉警报、哪个时间段不能断电，直接把全楼消防喷淋全触发，业务先瘫痪了，真正的隐患反而没查清。

一次正规的企业授权渗透测试（或研发上线前安全评估），固定按 **5 个阶段闭环** 推进：

![图 2 · 授权渗透测试全流程：5 步闭环，缺一不可](./images/pentest-web-guide/fig01-pentest-5stage-comic.webp)

### 1.1 第一道红线：动键盘之前先签「书面授权书」

不管是外部乙方来做测试，还是公司内部安全团队帮业务线体检，动手前必须落一份白纸黑字的《安全测试授权与边界确认单》（Rules of Engagement，简称 RoE）。缺了这份文件，哪怕你是好心帮合作方查漏洞，一旦触发线上告警或造成数据波动，法律和追责风险都会落到执行人头上。

一份合格的授权确认单，至少要把下面 **5 个要素** 写死：

| 必签要素 | 要写清楚什么 | 常见踩坑 |
| :--- | :--- | :--- |
| **1. 精确目标清单** | 明确的域名、子域名、IP 段、测试环境地址 | 只写“公司官网”，结果连带扫到了托管在第三方云上的 CDN 或其他客户资产 |
| **2. 明确禁区** | 严禁触碰的接口（如真实资金扣款、短信群发、生产删库、核心数据库直连） | 测试账号触发真实批量短信轰炸，把企业短信余额刷空 |
| **3. 测试窗口与频控** | 允许测试的日期时段（通常避开业务高峰），并发上限（如每秒不超过 20 次请求） | 白天大促期间开全速扫描器，把线上 Nginx 连接数打满 |
| **4. 验证尺度约定** | 明确只做无害化验证（Proof of Concept），发现漏洞立即留证上报，严禁横向拖库或留后门 | 测出数据库权限后顺手把全表用户手机号导了出来，直接触碰数据合规红线 |
| **5. 应急联系人与熔断机制** | 业务负责人、SRE 值班电话、测试源固定出口 IP（便于审计日志区分正常演练与真实入侵） | 线上 WAF 疯狂告警，值班运维以为被黑客打了，大半夜拉全员应急拉群 |

### 1.2 黑盒、灰盒、白盒怎么选？

实际工作里，大家经常听到黑盒测试、灰盒测试、白盒审计三个词，其实区别只在“给测试方多少内部信息”：

- 黑盒测试：只给域名或 App 安装包，不给源码也不给内部文档，完全模拟外部陌生攻击者的视角。适合验收公网防线和外部暴露面，缺点是耗时长，容易漏掉藏在深层业务里的权限逻辑问题。
- 灰盒测试：给普通用户/管理员两套测试账号、接口文档（如 OpenAPI / Swagger）和核心业务说明。这是**企业日常上线验收性价比最高的方式**，既能测公网入口，又能快速覆盖登录后的业务接口。
- 白盒代码审计：直接看 Git 仓库源码、框架配置和 SQL 映射文件，配合静态扫描工具（如 Semgrep、CodeQL）排查高危写法。适合核心资金、认证网关和发版前的 MR 安全审查。

很多成熟团队现在都采用 **“白盒静态扫描卡 PR + 灰盒动态验证测核心功能”** 的组合，既省时间，检出率也高。

---

## 二、资产测绘与信息梳理：先看清自家露在外面的 4 扇门

> **🐿️ 小松鼠（囤囤）**（举起小爪子、眨眨眼）：“咦，授权书签完了，下一步是不是就能直接找漏洞啦？”
>
> **🦊 红狐狸**（挑挑眉、嘿嘿嘿）：“急啥？主站防得再像铁桶，往往输在一台两年前忘关的测试机、一个公网裸奔的 Swagger 文档上——先画地图摸清家底，才叫老手。”

签完授权范围，正式进入技术环节的第一步不是直接试漏洞，而是先做资产梳理与信息收集。对防守方来说，**盘不清自己有多少公网资产，就谈不上防御**。

从工程视角看，资产梳理主要摸清露在外面的 **4 扇门**：

![图 3 · 资产测绘与信息梳理：先看清自家的 4 扇门](./images/pentest-web-guide/fig02-recon-surface-comic.webp)

### 2.1 四类常见暴露面与自查重点

1. 域名与子域名：主站 `www.example.com` 通常挂着 WAF 和监控，但 `dev.example.com`、`test-admin.example.com`、`old-api.example.com` 这类子域名往往连登录验证码都没开。企业自查时应直接从自家的 DNS 解析记录（阿里云 DNS / Cloudflare 等）导出全量解析清单，比从外网猜子域准得多，顺手把不再使用的测试解析全部删掉。
2. 开放端口与监听地址：公网服务器除了 `80` / `443` 业务入口，尽量不要暴露任何管理端口。`22`（SSH）、`3306`（MySQL）、`6379`（Redis）、`8848`（Nacos）、`9200`（Elasticsearch）一律收进内网或安全组白名单。就像前面图 1 里咱们用 `ss -tlnp | grep 28082`（在 macOS 上用 `lsof -nP -iTCP -sTCP:LISTEN`）做的那样，发版前随手核对一遍服务绑定的是内网口、`127.0.0.1` 还是 `0.0.0.0`，能省掉一大堆低级暴露事故。
3. 敏感目录与调试接口：线上环境最常漏关的三样东西是：
   - Spring Boot Actuator（`/actuator/env`、`/actuator/heapdump` 直接泄出内存里的数据库密码和密钥）；
   - API 调试文档（`/swagger-ui.html`、`/v3/api-docs` 把后台管理接口结构免费送给对方）；
   - 构建与版本残留（`.git/HEAD`、`application.yml.bak`、`.env`）。
4. 技术栈与组件指纹：通过 HTTP 响应头、前端静态资源和依赖清单（`pom.xml`、`package-lock.json`、`requirements.txt`），梳理出 Web 服务器、框架、序列化库和数据库的具体版本。研发侧最直接的做法是在 CI 里接入 Trivy 或 OWASP Dependency-Check，定期核对已知高危 CVE，顺手把 Nginx 的 `server_tokens off;` 打开，隐藏不必要的版本号回显。

> 💡 **实测感受**：在企业内部帮研发做资产自查时，光是“导出一遍云厂商 DNS 解析 + 查一遍安全组 `0.0.0.0/0` 放行端口 + 搜一遍线上能不能打开 `/swagger-ui` 和 `/actuator`”，三十分钟就能清掉一大半最容易被人盯上的暴露面。

---

## 三、经典 Web 攻防（上）：SQL 注入与 XSS 跨站脚本

摸清暴露面之后，就进入了核心的经典 Web 漏洞验证与加固阶段。这一篇按研发日常最高发的 6 类问题展开：**SQL 注入、XSS、SSRF、XXE、文件上传、反序列化**。

先看最常见、也最容易在老项目里翻车的两类老面孔：**SQL 注入** 和 **XSS**。

### 3.1 SQL 注入：为什么一句字符串拼接就能把未发布数据全拉出来？

SQL 注入的根源只有一句话：**程序把用户输入的“数据”，直接拼进了数据库要执行的“SQL 指令”里**，导致原本的查询语义被外部输入篡改。

![图 4 · SQL 注入一图秒懂：拼字符串翻车 vs 预编译锁死](./images/pentest-web-guide/fig03-sqli-defense-comic.webp)

看咱们本地靶机 `lab_server.py` 里的两组对照代码。数据表 `products` 里有 3 条商品记录，其中第 3 条是 `visible = 0` 的“内部未发布新品草案”，正常前端查询只允许展示 `visible = 1` 的公开商品：

```python
# ❌ /v1/search 脆弱写法：把用户传来的 cat 参数直接拼进 SQL 字符串
sql = f"SELECT id, name, category, price FROM products WHERE visible = 1 AND category = '{cat}'"
rows = DB.execute(sql).fetchall()

# ✅ /v2/search 安全写法：使用占位符 ? 做预编译参数化查询
sql = "SELECT id, name, category, price FROM products WHERE visible = 1 AND category = ?"
rows = DB.execute(sql, (cat,)).fetchall()
```

当用户输入正常的 `cat=book` 时，两个接口表现一模一样，都只返回《安全开发手册》。但如果输入里带有引号和逻辑条件 `book' OR '1'='1`：
- `/v1/search` 拼出的实际语句变成了 `WHERE visible = 1 AND category = 'book' OR '1'='1'`。因为 `AND` 优先级高于 `OR`，后面的 `'1'='1'` 让整条查询恒成立，**原本隐藏的 `visible = 0` 内部未发布新品直接全被带了出来**。
- `/v2/search` 提前把 SQL 语法树编译固定，传进去的 `book' OR '1'='1` 只会被数据库当成一串普通的分类名字去匹配，查无此分类，老老实实返回 `0` 条记录。

**Java / MyBatis 研发避坑重点**：
1. 99% 的业务条件一律用 **`#{param}`**（底层走 JDBC `PreparedStatement` 预编译），**严禁把 `${param}` 用在 `WHERE`、`LIKE`、`IN` 条件上**。模糊查询写 `CONCAT('%', #{keyword}, '%')`，不要图省事写 `LIKE '%${keyword}%'`。
2. 唯一用不了预编译的场景是**动态列名、动态表名和排序方向**（比如 `ORDER BY` 后的字段名和 `ASC/DESC`）。这类场景必须在 Java 代码里写死**白名单映射表**，只允许合法枚举值进入 SQL：

```java
// ✅ ORDER BY 动态排序安全写法：硬编码白名单映射，绝不透传前端字段名
private static final Map<String, String> SORT_COLUMN_WHITELIST = Map.of(
    "price", "price",
    "createdAt", "created_at",
    "sales", "sales_count"
);

public String resolveSafeOrderBy(String sortBy, String direction) {
    String column = SORT_COLUMN_WHITELIST.getOrDefault(sortBy, "created_at");
    String dir = "asc".equalsIgnoreCase(direction) ? "ASC" : "DESC";
    return column + " " + dir;
}
```

### 3.2 XSS 跨站脚本：浏览器分不清哪段是页面代码、哪段是用户输入

SQL 注入是骗过了数据库解析器，**XSS（Cross-Site Scripting，跨站脚本）**则是骗过了用户的浏览器。攻击者把带有 HTML 标签或脚本的内容塞进网页，如果服务端或前端没做转义直接输出，浏览器就会把这段用户输入当成站点自己的脚本执行，进而窃取会话状态、伪造用户操作或篡改页面显示。

![图 5 · XSS 跨站脚本：3 种常见入口 vs 3 道浏览器防线](./images/pentest-web-guide/fig04-xss-csp-comic.webp)

XSS 通常分为三类：
- 反射型 XSS：输入藏在 URL 参数里，服务端直接拼回响应 HTML（常见于搜索页提示“你搜索了 xxx”）。
- 存储型 XSS：输入被写进数据库（如评论区、个人简介、工单标题），之后每个打开该页面的用户都会触发，危害面最大。
- DOM 型 XSS：全程不经过服务端拼页面，而是前端 JavaScript 直接把 `location.search` 或接口返回的字段塞进了 `innerHTML`、`document.write()` 或 Vue 的 `v-html` / React 的 `dangerouslySetInnerHTML`。

三道防线叠加最稳：
1. 按输出上下文严格转义：输出到 HTML 正文时把 `<`、`>`、`&`、`"`、`'` 转成实体字符（如 `<` 变成 `&lt;`）；React、Vue 模板和现代服务端模板引擎默认都会自动转义，研发重点管住两件事：尽量不用 `v-html` / `dangerouslySetInnerHTML`，必须展示富文本时先过一遍 DOMPurify 清洗白名单标签。
2. 给会话 Cookie 上三把锁：设置 `HttpOnly`（脚本无法通过 `document.cookie` 读取）、`Secure`（仅限 HTTPS 传输）、`SameSite=Lax/Strict`（降低跨站伪造风险）。
3. 配置 CSP（Content-Security-Policy）响应头兜底：哪怕业务某处真漏了转义，浏览器也会按 CSP 策略拒绝执行未授权的内联脚本和外部未知域名的 JS：

```http
Content-Security-Policy: default-src 'self'; script-src 'self' https://static.example.com; object-src 'none'; base-uri 'self'
```

### 3.3 Mac 终端实测 2：SQL 预编译与 XSS 转义修复前后对比

我们直接从本机 Mac 终端向 ESXi 靶机 `192.168.1.200:28082` 发起两组对照验证，一条命令看清 `/v1` 和 `/v2` 的真实响应差异：

```bash
# 1. SQL 注入对比：/v1 拼字符串把 visible=0 的内部商品带出；/v2 预编译安全返回 0 条
curl -s -G "http://192.168.1.200:28082/v1/search" --data-urlencode "cat=book' OR '1'='1"
curl -s -G "http://192.168.1.200:28082/v2/search" --data-urlencode "cat=book' OR '1'='1"

# 2. XSS 对比：/v1 原样反射标签且无 CSP；/v2 完成 HTML 实体转义并下发 CSP 响应头
curl -s -i -G "http://192.168.1.200:28082/v1/greet" --data-urlencode "name=<img src=x>"
curl -s -i -G "http://192.168.1.200:28082/v2/greet" --data-urlencode "name=<img src=x>"
```

终端真机实拍如下：

![图 6 · Mac 终端真机实拍：vm-200 上 SQL 预编译与 XSS 转义 + CSP 修复前后对比](./images/pentest-web-guide/shot02-sqli-and-xss-verify.webp)

可以看到，`/v1/search` 把表里全部 3 条记录（含 `内部未发布新品草案`）都查了出来，而 `/v2/search` 精准返回 `count: 0`；`/v2/greet` 不但把 `<img src=x>` 转成了安全的 `&lt;img src=x&gt;`，还在响应头里加上了 `Content-Security-Policy: default-src 'self'; script-src 'self'`。

---

## 四、经典 Web 攻防（中）：SSRF 与 XXE——防住服务端“替人掏内网”

> **🦊 红狐狸**（晃晃钥匙、抱臂一笑）：“嘿嘿，外网防火墙砌得厚没关系，如果业务服务器愿意替我去敲内网的门，我就省事多了。”
>
> **🟣 小蝎子**（推推护目镜）：“说的就是 **SSRF** 和 **XXE**。这两类漏洞不靠硬砸外墙，专钻服务端轻信外部地址与引用的空子。”

![图 7 · SSRF 与 XXE：借服务器的权限，摸进内网禁区](./images/pentest-web-guide/fig05-ssrf-xxe-comic.webp)

### 4.1 SSRF（服务端请求伪造）：别只拿正则校验 URL 字符串

只要你的业务里有“让用户填一个 URL，后端去抓内容”的功能，就天生带有 SSRF 风险面。常见业务入口包括：
- 聊天框或文章系统的**链接卡片预览**（抓网页标题和封面图）；
- **通过 URL 导入远程头像 / 图片**；
- 开放平台的 **Webhook 回调通知**；
- 在线文档转 PDF / 网页截图服务。

如果后端拿到前端传来的 `url` 不加校验就直接发 HTTP 请求，对方只要传一个内网地址（比如 `http://127.0.0.1:8080/internal`、内网中间件端口，或者云服务器元数据地址 `http://169.254.169.254/latest/meta-data/`），你的服务器就会老老实实去访问内网敏感接口。

很多开发踩过一个典型弯路：写个 `if (url.contains("127.0.0.1") || url.contains("localhost"))` 就以为拦住了。其实字符串黑名单极易被绕过，常见绕过方式包括：

- 用自有域名把 A 记录解析到 `127.0.0.1` 或内网 IP；
- 改用 IPv6 写法（如 `[::1]`）或十进制/十六进制 IP 写法；
- 先填一个合法公网域名，等服务端请求后返回 `302` 重定向跳到内网地址；
- 利用 DNS 重绑定（两次解析返回不同 IP）绕过首次校验。

工程上靠谱的 SSRF 防御要按下面 4 步来：
1. 限定协议白名单：只允许 `http` 和 `https`，彻底禁止 `file://`、`gopher://`、`dict://` 等协议。
2. 域名白名单优先：如果业务只需要访问固定的合作方域名（如指定 OSS 或第三方接口），直接用精确域名白名单比做 IP 黑名单省心十倍。
3. 开放外链场景必须校验解析后的真实 IP：先解析出目标主机对应的所有 IPv4/IPv6 地址，逐个拦截回环地址（`127.0.0.0/8`、`::1`）、私有内网段（`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`）和链路本地/云元数据段（`169.254.0.0/16`），并且直接用校验通过的 IP 发请求（防止 DNS 重绑定）。
4. 关闭自动跟随 301/302 重定向（或对每一次跳转后的新 URL 重新执行第 1～3 步校验），云主机侧同步开启 IMDSv2 强制要求元数据 Token。

靶机里的 `/v2/preview` 就用 Python 标准库 `ipaddress` 实现了干净的网段拦截逻辑：

```python
# ✅ SSRF 校验核心：协议白名单 + DNS 解析后校验全部 IP 非私网/回环/保留段
def is_safe_public_url(raw_url: str) -> tuple[bool, str]:
    parsed = urllib.parse.urlparse(raw_url)
    if parsed.scheme not in ("http", "https"):
        return False, "仅允许 http/https 协议"
    if not parsed.hostname:
        return False, "缺少有效主机名"
    infos = socket.getaddrinfo(parsed.hostname, parsed.port or 80, type=socket.SOCK_STREAM)
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            return False, f"拦截内网/保留地址: {ip}"
    return True, "URL 校验通过"
```

### 4.2 XXE（XML 外部实体注入）：别忘了 Office 文档和 SVG 底层也是 XML

很多人觉得“现在接口全用 JSON 了，我们系统早就不碰 XML 了，肯定没 XXE 漏洞”。

这句话只对了一半。除了老银行/政企对接的 SOAP/XML 接口和微信支付旧版回调，很多日常高频处理的文件格式底层其实就是 XML：

- Office 文档（`.docx`、`.xlsx` 本质是包着 XML 的 ZIP 压缩包）；
- `.svg` 矢量图文件；
- RSS / Atom 订阅源；
- 部分企业单点登录（SSO）的 SAML 断言报文。

XML 规范允许通过 `<!DOCTYPE>` 和 `<!ENTITY>` 定义外部实体引用。如果服务端使用的 XML 解析器默认开启了 DTD 和外部实体展开，恶意 XML 就能诱导解析器读取本地文件、发起内网探测，甚至构造嵌套实体触发内存耗尽（Billion Laughs 拒绝服务）。

**根治 XXE 的方法非常简单直接——解析器初始化时显式关闭 DTD 与外部实体**。Java 后端直接把下面这几行封装成工具类固定下来：

```java
// ✅ Java DocumentBuilderFactory 禁用 DTD 与外部实体（彻底根治 XXE）
DocumentBuilderFactory dbf = DocumentBuilderFactory.newInstance();
dbf.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
dbf.setFeature("http://xml.org/sax/features/external-general-entities", false);
dbf.setFeature("http://xml.org/sax/features/external-parameter-entities", false);
dbf.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd", false);
dbf.setXIncludeAware(false);
dbf.setExpandEntityReferences(false);
```

Python 侧如果必须解析不可信 XML，建议直接用 `defusedxml` 库替代标准库；用 `lxml` 时则设置 `resolve_entities=False, load_dtd=False, no_network=True` 并在解析前拒绝包含 `<!DOCTYPE` 的输入。

### 4.3 Mac 终端实测 3：SSRF 拦截与 XXE 实体禁用对比

继续在 Mac 终端对 `vm-200` 验证 `/v1` 和 `/v2` 的对比结果（SSRF 指向同内网另一台 ESXi 节点 `192.168.1.130`，XXE 仅使用无害的本地文本实体 `marker` 演示解析器是否展开实体）：

```bash
# 1. SSRF 对比：/v1 接受同内网节点 192.168.1.130 地址；/v2 校验私有网段返回 403 拦截
curl -s -G "http://192.168.1.200:28082/v1/preview" --data-urlencode "url=http://192.168.1.130:8080/internal"
curl -s -w "\n[HTTP %{http_code}]\n" -G "http://192.168.1.200:28082/v2/preview" --data-urlencode "url=http://192.168.1.130:8080/internal"

# 2. XXE 对比：/v1 展开了 XML 实体标记；/v2 禁用 DOCTYPE 直接返回 403
curl -s -X POST http://192.168.1.200:28082/v1/xml-parse -d '<?xml version="1.0"?><!DOCTYPE note [<!ENTITY marker "ENTITY_EXPANDED_DEMO">]><note>&marker;</note>'
curl -s -w "\n[HTTP %{http_code}]\n" -X POST http://192.168.1.200:28082/v2/xml-parse -d '<?xml version="1.0"?><!DOCTYPE note [<!ENTITY marker "ENTITY_EXPANDED_DEMO">]><note>&marker;</note>'
```

Mac 终端真机实拍如下：

![图 8 · Mac 终端真机实拍：SSRF 拦截内网节点 192.168.1.130 与 XXE 禁用 DOCTYPE 实体对比](./images/pentest-web-guide/shot03-ssrf-and-xxe-verify.webp)

对比非常直观：`/v2/preview` 准确识别出 `192.168.1.130` 属于私有内网地址直接返回 `HTTP 403`；`/v2/xml-parse` 在解析前就拦截了 `DOCTYPE` 声明，不给实体展开留任何口子。

---

## 五、经典 Web 攻防（下）：文件上传与反序列化安全

如果说前四类漏洞经常导致数据越权泄露或内网探测，那**不安全的文件上传**和**不安全的反序列化**一旦在服务端失守，往往会直接演变成服务器代码执行风险，属于评审时必须死盯的最高优项目。

![图 9 · 文件上传与反序列化：守住服务端最后两道大门](./images/pentest-web-guide/fig06-upload-deser-comic.webp)

### 5.1 文件上传安全：只看文件名和黑名单，迟早被绕过

很多系统做头像上传、发票上传或附件导入时，最容易犯三个错：
1. 只在前端用 `<input accept=".png,.jpg">` 限制：对方抓包绕过浏览器直传接口，前端校验根本拦不住。
2. 后端用黑名单或子串匹配：比如拦 `.php`、`.jsp`，或者只判断 `filename.contains(".png")`，结果换个双后缀（像咱们靶机里演示的 `photo.png.txt`）、改大小写或利用路径穿越 `../../` 就绕过去了。
3. 把上传文件直接落盘在 Web 应用的可执行目录下，还保留原始文件名：一旦混进可执行脚本或恶意 HTML/SVG，访问上传路径就可能被服务器或浏览器直接解析。

生产级文件上传必须串联 4 道卡点：
1. 严格的末端扩展名白名单：用 `os.path.basename()` 剥离目录路径（防 `../` 路径穿越），只取最后一个点号后的小写扩展名，严格比对业务白名单（如 `{.png, .jpg, .jpeg}`）。
2. 校验文件头魔数（Magic Bytes）与重编码：不能轻信 `Content-Type` 请求头（请求头可以随便伪造），必须读取文件真实前几个字节校验文件头（如 PNG 固定为 `89 50 4E 47 0D 0A 1A 0A`，JPEG 固定为 `FF D8 FF`）；对图片类业务，更彻底的做法是用图像处理库（如 Pillow / ImageIO）做一次无害二次缩放或重绘，顺带洗掉藏在图片元信息里的异常数据。
3. 服务端强制生成随机文件名：一律用 UUID 或随机哈希重命名，原文件名只作为数据库里的展示字段保存，不参与磁盘或对象存储路径拼接。
4. 独立对象存储 + 隔离域名 + 禁止执行权限：优先直传 OSS / S3 / MinIO 等对象存储，并用独立的静态资源域名对外提供访问（与业务主站隔离 Cookie），且确保存储桶与目录无任何脚本执行权限，下载类文件统一加上 `Content-Disposition: attachment` 和 `X-Content-Type-Options: nosniff`。

### 5.2 反序列化漏洞：为什么不能把不可信字节流直接还原成对象？

序列化是把内存里的对象转成字节流或文本（方便网络传输或存进 Redis/Cookie），反序列化则是把字节流重新还原成内存对象。

问题出在**很多语言的原生反序列化机制（如 Java `ObjectInputStream`、Python `pickle`、PHP `unserialize`）在还原对象时，会自动触发目标类的特定回调方法**（例如 Java 里的 `readObject()`）。如果项目的依赖 classpath 里恰好存在多个能首尾相接的“利用链组件”（Gadget Chain），攻击者构造的恶意字节流在还原瞬间就可能执行非预期的系统行为——早年轰动业界的 CommonsCollections、Fastjson AutoType、Shiro RememberMe 默认密钥事故，底层全是同一类问题。

研发侧根治反序列化风险的三条准则：
1. 能用纯数据结构协议，绝不用原生对象反序列化：跨服务接口、前端交互、Redis 缓存与 Cookie 载荷，一律优先使用 JSON 或 Protobuf（比如我在开源项目 OkIM 里就是全链路 Protobuf + JSON），只传纯字段数据，不传递“可动态实例化任意类名”的类型元信息。
2. 必须用原生反序列化时，加上强制白名单过滤器：Java 9+ 提供了标准 JEP 290（`ObjectInputFilter`），可以在反序列化入口写死允许还原的包名与类名，并限制对象深度和数组大小，白名单之外的类直接拒绝：

```java
// ✅ Java JEP 290：为不可避免的反序列化入口配置严格类白名单
ObjectInputFilter filter = ObjectInputFilter.Config.createFilter(
    "com.example.dto.*;maxdepth=5;maxrefs=100;!*"
);
try (ObjectInputStream ois = new ObjectInputStream(inputStream)) {
    ois.setObjectInputFilter(filter);
    Object obj = ois.readObject();
}
```

3. 禁用高危多态开关并定期升级依赖：彻底关闭 Fastjson 的 `AutoType`（生产建议直接迁移至 Jackson 或 Fastjson2 并关闭全局多态默认类型 `enableDefaultTyping`），Shiro 务必替换随机高熵 `cipherKey` 并升级到最新稳定版，配合 CI 里的 SCA 工具（Trivy / Dependency-Check）盯紧历史依赖漏洞。

---

## 六、报告编写、风险定级与自动化修复复测闭环

> **🦜 小鹦鹉（绿豆）**（扑棱翅膀、举起大喇叭）：“嘎嘎！扫描器跑完导出 80 页 PDF，直接发研发群交差啦！”
>
> **🟣 小蝎子**（扶额敲敲黑板）：“干了两年安全一线后我深有体会：满屏误报的 80 页 PDF 研发看两眼就关了。一次授权测试有没有真帮到公司，一半看挖没挖出真问题，另一半看报告写得清不清楚、复测闭环落没落下去。”

![图 10 · 报告编写与修复复测：别把扫描器 PDF 直接甩给研发](./images/pentest-web-guide/fig07-report-retest-comic.webp)

### 6.1 一份让研发愿意立刻动手修的漏洞报告，只写清 4 样东西

无论你是安全同学写交付报告，还是研发内部提安全工单，单条漏洞记录套下面这个简洁结构，沟通效率最高：

1. **一句话定性与风险定级（CVSS 3.1 + 业务影响）**：不要只甩一个专业缩写，直接写清“什么接口 + 什么漏洞 + 结合业务会造成什么实际后果”。常见分级口径如下：

| 风险等级 | CVSS 3.1 参考分 | 典型代表场景 | 建议修复 SLA |
| :--- | :---: | :--- | :---: |
| **严重（Critical）** | `9.0～10.0` | 未授权远程代码执行、核心库 SQL 注入、全站管理员接管 | **24 小时内紧急止血** |
| **高危（High）** | `7.0～8.9` | 需登录后的 SQL 注入、SSRF 触达内网敏感服务、存储型 XSS、任意文件上传 | **3～7 个工作日内修复** |
| **中危（Medium）** | `4.0～6.9` | 反射型 XSS、非核心信息泄露、缺失关键安全响应头组合风险 | **当前或下个迭代修复** |
| **低危 / 提示（Low）** | `0.1～3.9` | 版本号回显、非敏感目录提示、弱配置加固建议 | **纳入常规基线治理** |

2. **最小可复现证据（脱敏）**：贴出可以直接复制到终端跑的脱敏 `curl` 命令或精简 HTTP 请求/响应对照，研发 30 秒就能在本地复现，不用来回扯皮“我这边好好的”。
3. **能直接抄走的修复方案**：不要只写一句空话“请做好输入校验”，直接指出具体文件路径、推荐改法（例如改成 `#{}`、补上 `is_safe_public_url`、加上 `disallow-doctype-decl`）。
4. **明确复测验收标准**：写清楚“修完之后怎么算过关”——最好直接附上一条自动化校验断言。

### 6.2 Mac 终端实测 4：文件上传拦截 + 全量自动化修复复测闭环

漏洞改完提交代码，**绝不能听研发口头说一句“修好了”就关单**，原因很现实：

1. 很容易只改了新接口 `/v2` 却漏掉老路由或边界分支；
2. 下个月新功能迭代时，其他同学改代码不小心把安全校验注释掉，老洞会悄悄复发。

最好的工程实践是把本次评估发现的所有验证点，写成一个轻量级回归脚本（类似咱们本地靶机里的 `retest_suite.py`），每次发版前或合入 MR 时自动跑一遍——**既验证高危输入被稳定拦住，也验证正常业务请求（例如合法 PNG 上传）不被误杀**。

我们在 Mac 终端先对比 `vm-200` 上文件上传的 `/v1` 与 `/v2`，再一键跑通全套 6 项自动化修复复测脚本：

```bash
# 1. 文件上传对比：/v1 仅查子串放行了 photo.png.txt；/v2 扩展名白名单 + 魔数校验直接 403 拦截
curl -s -X POST http://192.168.1.200:28082/v1/upload -H "X-Filename: photo.png.txt" --data "not-a-real-image"
curl -s -w "\n[HTTP %{http_code}]\n" -X POST http://192.168.1.200:28082/v2/upload -H "X-Filename: photo.png.txt" --data "not-a-real-image"

# 2. 运行全量自动化修复复测套件（验证 5 项拦截 + 1 项正常业务放行）
python3 retest_suite.py
```

终端真机实拍如下，6/6 全部通过——小松鼠拍拍爪喊一句“欧耶，复测全绿！”，这才算完成一次有头有尾的闭环：

![图 11 · Mac 终端真机实拍：文件上传魔数拦截与 vm-200 六项自动化修复复测全绿通过](./images/pentest-web-guide/shot04-upload-and-retest.webp)

> 💡 **工程延伸**：真实项目里，除了这种 Python/JUnit 回归测试，还可以把本次修复的校验规则同步沉淀为一条 **Nuclei 自定义 YAML 模板** 或 **Semgrep 静态规则** 挂进 GitLab CI / GitHub Actions——以后团队里谁再手滑写了 `${}` 拼 SQL 或没关 XML 外部实体，提 PR 时 CI 直接标红挡住，真正做到“同一个坑绝不踩第二次”。

---

## 七、研发上线前 5 分钟自查：8 条红线卡 + 一页纸速查表

读完前面六章，如果明天你的业务就要提测上线，可以把下面这张五人天团 **「经典 Web 安全 8 条红线卡」** 保存下来，直接塞进团队的 PR Checklist 里逐项打勾：

![图 12 · 研发上线前 5 分钟自查：经典 Web 安全 8 条红线卡](./images/pentest-web-guide/fig08-web-defense-checklist-comic.webp)

最后附一张**经典 Web 6 类漏洞原理与防御一页纸速查表**，方便开发、测试和安全同学随时翻查：

| 漏洞类型 | 核心成因 | 无害复测关注点 | 研发根治要点 |
| :--- | :--- | :--- | :--- |
| **SQL 注入** | 字符串拼接导致输入变成 SQL 指令 | 特殊引号/条件是否改变查询结果条数 | 全量预编译（`?` / `#{}`）；动态列名/排序走硬编码白名单 |
| **XSS 跨站脚本** | 未转义的用户输入进入浏览器 HTML/DOM | 标签字符是否被原样输出、CSP 是否生效 | 上下文输出转义 + 富文本用 DOMPurify + `HttpOnly` Cookie + CSP |
| **SSRF** | 服务端未校验目标地址直接代发请求 | 传入 `127.0.0.1` 或私网地址是否被拒 | 限 HTTP(S) + 校验解析后真实 IP 非私网/保留段 + 禁自动重定向 |
| **XXE** | XML 解析器默认允许 DTD 与外部实体 | 含 `<!DOCTYPE`/`<!ENTITY>` 报文是否被拒 | 初始化解析器显式关闭 DTD 和外部实体；业务优先改用 JSON |
| **文件上传** | 仅前端校验或后缀黑名单 + 原名落盘可执行目录 | 双后缀/假图片头是否被拦、正常图能否上传 | 末端扩展名白名单 + 校验文件头魔数 + 随机重命名 + OSS 独立域名 |
| **反序列化** | 直接还原不可信字节流触发危险调用链 | 是否存在原生反序列化入口或高危旧依赖 | 优先用 JSON/Protobuf；必须使用时配 JEP 290 类白名单 + 禁用 AutoType |

---

## 写在最后

回过头看，一次靠谱的授权渗透测试并不是在炫耀什么神秘工具，它的主线其实非常朴素，核心就是 4 步：

1. 先守规矩，签字划清书面授权边界；
2. 摸清自家的公网暴露面，把遗忘的测试站和调试口清掉；
3. 用最小无害代价验证经典 Web 风险，留下清晰复现证据；
4. 给出研发能直接落地的修复代码，并跑通自动化回归复测。

如果你平时主要写后端或全栈代码，建议把文里的教学靶机 `lab_server.py` 和 `retest_suite.py` 在自己电脑或测试机上亲手敲一遍、跑一遍——亲眼看着 `/v1` 被绕过、切到 `/v2` 立刻被挡住的那一下，比背十遍八股文记得牢得多。

下一篇 **系列 03《Web 攻防与业务逻辑漏洞深水区》** 会直接进入 WAF 拦不住的硬核业务主场，重点拆解 4 块内容：

- 越权矩阵与 Spring 四层防线；
- HTTP/2 单包竞态与 `@Transactional` 事务锁陷阱；
- RFC 9700 OAuth2 与 JWT 五大攻防；
- 全报文加解密逆向与 Burp Montoya（Java 21）插件开发。

你在平时做安全自查、等保整改或配合渗透复测时，踩过最折腾人的是哪一类 Web 漏洞？欢迎直接在**评论区留言**交流，也可以通过 **GitHub（账号 `598572`）** 或 **Gitee（账号 `xzll-gitee`）** 私下联系我学习交流。

我是**蝎子莱莱爱打怪**（**知识星球**、公众号、稀土掘金、知乎全网同名，GitHub `598572` / Gitee `xzll-gitee`），**9 年老炮资深开发、清华大学出版社签约作者**，开源项目 **OkIM（原名 `xzll-im`）** 与 **`xzll-allin-ai`** 作者。聚焦 **AI 开发、AI 软件工程提效方法论与 AI 自媒体变现实践**，后端高并发架构与分布式 IM 技术分享持续输出。只写跑通过的实战与真思考，下篇见。

*蝎子莱莱，2026 年 12 月于北京。*

---

> ⭐ **继续阅读后续连载（04～08 传统安全 + 09～12+ AI 与大模型安全）**：
> - 配套代码与交互演练台已全量开源在本仓库：[返回总目录](../README.md) ｜ [上卷 01～08 逐篇拆解](../docs/upper-volume-network-security.md) ｜ [下卷 AI 安全拆解](../docs/lower-volume-ai-security.md)
> - 完整万字正文连载与星主答疑：[加入知识星球「蝎子莱莱爱打怪·AI与IM学习」](https://t.zsxq.com/Vvopc)
