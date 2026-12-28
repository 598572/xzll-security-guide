<p align="center">
  <img src="./assets/banner.svg" width="100%" alt="从网络安全到 AI 安全 · 实战指南与连载总目录" />
</p>

<p align="center">
  <a href="https://juejin.cn/column/7720049581874823202"><img src="https://img.shields.io/badge/公开试读-稀土掘金专栏（01~03已发）-1D4ED8?style=flat-square" alt="稀土掘金专栏" /></a>
  <a href="https://t.zsxq.com/Vvopc"><img src="https://img.shields.io/badge/完整连载与答疑-知识星球-0F766E?style=flat-square" alt="知识星球" /></a>
  <a href="https://wx.zsxq.com/columns/51115885524124?column_id=518845455184"><img src="https://img.shields.io/badge/已入星友-直达安全专栏-0D9488?style=flat-square" alt="直达安全专栏" /></a>
  <img src="https://img.shields.io/badge/写作进度-上卷%2001~08%20已定稿%20%7C%20下卷持续连载-334155?style=flat-square" alt="写作进度" />
  <a href="https://github.com/598572/xzll-security-guide/stargazers"><img src="https://img.shields.io/github/stars/598572/xzll-security-guide?style=flat-square&label=Star" alt="GitHub Stars" /></a>
</p>

<p align="center">
  <a href="#upper-volume">上卷 · 传统网安（01～08）</a> ·
  <a href="#lower-volume">下卷 · AI 安全（09～12+）</a> ·
  <a href="#reading-paths">按角色阅读路线</a> ·
  <a href="#compliance">合规与靶场边界</a> ·
  <a href="#zsxq">知识星球完整版</a>
</p>

---

> **面向后端 / 全栈研发、AI 应用开发者、SRE 与一线安全从业者的全链路实战专栏目录。**  
> 全程基于自有 ESXi 隔离靶场与原生终端真机实测：不堆概念八股，每一篇都给出 **攻击原理复现 → 高危配置/代码反例 → 生产级修复方案 → 自动化复测验证** 闭环，拒绝纸上谈兵。

## 🧭 先看怎么用本仓库

- **🆓 公开免费试读**：目前上卷 **01～03 篇** 已公开发布在 [稀土掘金《从网络安全到 AI 安全》专栏](https://juejin.cn/column/7720049581874823202)，点击下表链接即可免登录直接阅读，先验货再决定是否长期跟读；
- **⭐ 完整连载与深度答疑**：上卷 **04～08 篇** 已完成全部真机实操定稿，下卷 **AI 与大模型安全** 正在持续更新，完整万字长文、后续扩容专题与答疑沉淀在知识星球 [**「蝎子莱莱爱打怪·AI与IM学习」**](https://t.zsxq.com/Vvopc)；
- **📖 逐篇知识地图与自查清单**：
  - [上卷 01～08 逐篇拆解与核心防线清单](./docs/upper-volume-network-security.md)
  - [下卷 09～12+ AI 安全专题拆解与扩容池](./docs/lower-volume-ai-security.md)
  - [合法授权边界与 ESXi 隔离靶场说明](./docs/compliance-and-lab-setup.md)

---

<a id="upper-volume"></a>
## 🛡️ 上卷 · 传统网络安全全景实战（01 ～ 08 篇）

> 先打透后端、网关、服务器、容器/K8s、研发供应链与数据密码学的真实防线（上卷 8 篇已全部完成真机验证与定稿，正按节奏全网同步连载）。  
> 👉 查看每篇详细拆解与自查重点：[上卷 01～08 逐篇拆解](./docs/upper-volume-network-security.md)

| 篇号 | 专题标题 | 核心覆盖内容与真机验证 | 状态与入口 |
| :---: | :--- | :--- | :---: |
| **01** | **网络安全全景大扫盲** | 黑话词典、Web 代理与 HTTPS 抓包、Burp 全家桶、OWASP Top 10:2025、PoC 无害验证、攻击模拟（BAS）、内网横向与纵深防御全景 | [🆓 公开试读](https://juejin.cn/post/7720072182710091776) · [⭐ 星球](https://t.zsxq.com/Vvopc) |
| **02** | **授权渗透测试全流程与经典 Web 攻防** | 授权边界与资产测绘、信息收集、XSS / SQL 注入 / SSRF / XXE / 文件上传 / 反序列化 6 类核心攻防实战、隔离靶机实测与复测闭环 | [🆓 公开试读](https://juejin.cn/post/7722522322138120243) · [⭐ 星球](https://t.zsxq.com/Vvopc) |
| **03** | **Web 攻防与业务逻辑漏洞深水区** | 越权核查与 Spring 四层防线、HTTP/2 单包竞态与事务锁暗坑、OAuth2（RFC 9700）与 JWT 五大攻防、全报文加解密逆向与 Burp Montoya 插件实战 | [🆓 公开试读](https://juejin.cn/post/7723142026287579163) · [⭐ 星球](https://t.zsxq.com/Vvopc) |
| **04** | **Nginx 网关安全加固与网站入口防线** | 5 大高危配置坑（Off-by-Slash / `add_header` 继承 / 路径绕过 / 伪造 IP / CRLF）、限流防 CC、TLS 1.3、开源 WAF 与安全审计日志（真机 8 项复测） | [🚧 已定稿 · 星球优先](https://t.zsxq.com/Vvopc) |
| **05** | **服务器失陷应急：木马、WebShell 与后门排查 SOP** | 30 分钟止血五步法、挖矿与 `(deleted)` 无文件进程、WebShell 排查、Java 内存马 Arthas 取证、Linux 持久化后门排查与一键脚本 | [🚧 已定稿 · 星球优先](https://t.zsxq.com/Vvopc) |
| **06** | **云原生与 K8s 安全攻防实录** | 容器逃逸与 User Namespaces、Distroless + Trivy + Cosign + Kyverno 供应链验签、RBAC 隐蔽提权、K8s 原生 CEL 准入与 eBPF 微隔离 | [🚧 已定稿 · 星球优先](https://t.zsxq.com/Vvopc) |
| **07** | **DevSecOps 安全左移与公有云配置治理** | Git 防密钥泄露（Gitleaks）、Semgrep 增量 SAST、Maven SCA + SBOM、CI/CD OIDC 防投毒、公有云 OSS / IAM / 安全组最小权限基线 | [🚧 已定稿 · 星球优先](https://t.zsxq.com/Vvopc) |
| **08** | **一线数据安全与密码学工程实战** | 敏感数据 L1～L4 分级与自动发现、API/日志动态脱敏、HMAC 盲索引密态检索、零宽盲水印、AES-GCM / 国密 SM3-SM4 与 KMS 轮转 | [🚧 已定稿 · 星球优先](https://t.zsxq.com/Vvopc) |

---

<a id="lower-volume"></a>
## 🤖 下卷 · AI 与大模型安全前沿实战（09 ～ 12+ 篇，开放式扩容）

> 直击大模型与 Agent 落地的全新攻击面，对标 OWASP LLM Top 10 与 Agentic AI 安全框架（开放式长期连载，随新攻防场景持续顺延）。  
> 👉 查看每篇威胁模型与扩容路线：[下卷 AI 安全专题拆解](./docs/lower-volume-ai-security.md)

| 篇号 | 专题标题 | 核心覆盖内容 | 状态与入口 |
| :---: | :--- | :--- | :---: |
| **09** | **AI 与大模型安全全景实战** | 对标 OWASP LLM & Agentic AI（ASI）双榜：直接/间接 Prompt 注入、RAG 投毒与越权泄密、MCP 供应链杀招、Dual-LLM 隔离与 Agent 沙箱 | [📝 精修中 · 星球连载](https://t.zsxq.com/Vvopc) |
| **10** | **MCP、Agent Skills 与 AI 编程供应链安全实测** | 工具描述投毒（Tool Poisoning）、上线静默变脸（Rug Pull）、跨服劫持（Shadowing）、`SKILL.md` 审计与 Vibe Coding 生成代码安全门禁 | [🚧 排期中 · 星球连载](https://t.zsxq.com/Vvopc) |
| **11** | **私有大模型部署安全与线上 AI 护栏（Guardrails）** | Ollama / vLLM 暴露面排查、算力防盗刷与权重保护、大模型输入输出实时护栏、防越狱、PII 敏感隐私防泄露与全链路审计 | [🚧 排期中 · 星球连载](https://t.zsxq.com/Vvopc) |
| **12** | **AI Agent 驱动安全自动化** | 搭建「白盒源码追踪 + 无害动态探针验证 + 修复回归复测」的智能化安全审查与运营 Copilot 流水线 | [🚧 排期中 · 星球连载](https://t.zsxq.com/Vvopc) |
| **番外** | **ESXi 自有攻防实验室与 Kali 实战工作台** | 物理机集群部署独立 Kali + 多节点隔离靶场 + 快照秒还原，研发轻量安全工具箱与防御映射 | [📌 番外排期](https://t.zsxq.com/Vvopc) |
| **13+** | **开放式长期连载专题池** | 现代 API 安全与零信任 IAM/SSO、业务风控与黑灰产对抗、SOC/SIEM 日志溯源、多模态与 Agent 记忆投毒、热点 CVE 深度复盘 | [🌱 持续扩容](https://t.zsxq.com/Vvopc) |

---

<a id="reading-paths"></a>
## 🎯 按角色推荐阅读路径

- **后端 / 全栈研发工程师**：重点精读 `02 → 03 → 04 → 07 → 08`（先补齐越权/竞态、网关配置坑、代码防泄密与数据加密脱敏，直接规避线上高危事故）；
- **AI 应用 / Agent 开发者**：重点精读 `03 → 08 → 09 → 10 → 11 → 12`（从权限与数据隔离打底，直通 Prompt 注入、RAG 越权、MCP/Skills 供应链与 Guardrails 护栏）；
- **运维 / SRE / 平台工程**：重点精读 `04 → 05 → 06 → 07`（入口 Nginx 加固、服务器失陷 30 分钟应急止血、K8s 云原生防线与公有云基线治理）；
- **想系统建立安全视角的新人**：从 `01` 全景大扫盲起步，按 `01 → 02 → 03 → ...` 顺读即可。

---

<a id="compliance"></a>
## ⚖️ 合规底线与内容边界

- **仅限合法授权与自查防御**：本系列全部攻防原理、复现方法与检查清单均面向 **合法书面授权测试、本地隔离靶场学习与企业研发自查加固**，不提供未授权目标探测指引与恶意利用载荷；
- **刻意聚焦工程实战**：不涉猎二进制 Pwn / 内核 0day 挖掘，也不写纯考证八股，只聚焦研发与架构师日常真正会踩到、能落地的攻防防线。
- 完整说明见 [合规与隔离靶场指南](./docs/compliance-and-lab-setup.md)。

---

<a id="zsxq"></a>
## 🌟 订阅完整连载与进圈交流（知识星球）

如果你希望持续跟读 **《从网络安全到 AI 安全》上下卷完整万字版**、获取配套自查清单，并在遇到线上安全加固或 AI 工程落地问题时直接交流，欢迎加入知识星球 [**「蝎子莱莱爱打怪·AI与IM学习」**](https://t.zsxq.com/Vvopc)：

- **《从网络安全到 AI 安全》完整连载**：上卷 01～08 传统网安与云原生 + 下卷 09～12+ AI 安全优先更新；
- **分布式 IM 架构实战 35 篇体系**：配套开源项目 [OkIM](https://github.com/598572/OkIM) 的全链路万字拆解（完整目录见 [IM 35 篇专栏目录](https://github.com/598572/OkIM/blob/main/docs/im-series.md)）；
- **AI 工程实战与前沿工具实测**：Claude Code / OpenCode / Codex / Agent / RAG 实战复盘；
- **星主亲自答疑**：安全加固、IM 架构、AI 工程落地与职业成长问题直接聊。

> 👉 **新访客预览与加入入口**：[https://t.zsxq.com/Vvopc](https://t.zsxq.com/Vvopc)  
> 👉 **已入星友 PC 直达安全专栏**：[https://wx.zsxq.com/columns/51115885524124?column_id=518845455184](https://wx.zsxq.com/columns/51115885524124?column_id=518845455184)  
> 👉 **稀土掘金免费试读专栏**：[https://juejin.cn/column/7720049581874823202](https://juejin.cn/column/7720049581874823202)

<p align="left">
  <a href="https://t.zsxq.com/Vvopc">
    <img src="./assets/zsxq-qr.jpg" width="180" alt="微信扫码加入知识星球：蝎子莱莱爱打怪·AI与IM学习" />
  </a>
</p>

---

## 🔗 作者的开源矩阵

| 仓库 | 定位 |
| :--- | :--- |
| 💬 [**OkIM**](https://github.com/598572/OkIM) | 生产级全栈分布式 IM + LangGraph/RAG AI 消息助手（含 [35 篇 IM 实战目录](https://github.com/598572/OkIM/blob/main/docs/im-series.md)） |
| 🤖 [**xzll-allin-ai**](https://github.com/598572/xzll-allin-ai) | AI 编程与 Agent 工程中文指南（12 大专题、150+ 篇实战文档） |
| 🛡️ [**xzll-security-guide**](https://github.com/598572/xzll-security-guide) | 《从网络安全到 AI 安全》实战连载总目录与防线自查手册（本仓库） |
| 👤 [**598572**](https://github.com/598572) | 蝎子莱莱爱打怪 GitHub 个人主页（公众号 / 掘金 / 知乎全网同名） |
