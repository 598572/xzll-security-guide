<p align="center">
  <img src="./assets/banner.svg" width="100%" alt="从网络安全到 AI 安全 · 研发、SRE 与 AI 工程师的全链路攻防实战目录" />
</p>

<p align="center">
  <a href="https://juejin.cn/column/7720049581874823202"><img src="https://img.shields.io/badge/公开试读-稀土掘金专栏（01~03）-1D4ED8?style=flat-square" alt="稀土掘金专栏" /></a>
  <a href="https://t.zsxq.com/Vvopc"><img src="https://img.shields.io/badge/完整连载与答疑-知识星球-0F766E?style=flat-square" alt="知识星球" /></a>
  <a href="https://github.com/598572/xzll-security-guide/stargazers"><img src="https://img.shields.io/github/stars/598572/xzll-security-guide?style=flat-square&label=Star" alt="GitHub Stars" /></a>
</p>

> 自有 ESXi 隔离靶场真机实测：**攻防复现 → 高危反例 → 生产级修复 → 复测闭环**。  
> **01～03 篇已全网公开，点击下方直接免费试读**；后续完整版与答疑同步更新于知识星球 [**「蝎子莱莱爱打怪·AI与IM学习」**](https://t.zsxq.com/Vvopc)。

---

## 🛡️ 上卷 · 传统网络安全（01 ～ 08 篇，已全量定稿）

| 篇号 | 专题 | 一句话看点 | 状态 / 入口 |
| :---: | :--- | :--- | :---: |
| **01** | **网络安全全景大扫盲** | 黑话词典、HTTPS 抓包、Burp 与 OWASP 2025 全景 | [🆓 公开试读](https://juejin.cn/post/7720072182710091776) |
| **02** | **授权渗透测试与经典 Web 攻防** | XSS / SQLi / SSRF / XXE / 上传 / 反序列化实测闭环 | [🆓 公开试读](https://juejin.cn/post/7722522322138120243) |
| **03** | **Web 攻防与业务逻辑漏洞深水区** | 越权防线、HTTP/2 并发竞态、OAuth2/JWT 与 Burp 插件 | [🆓 公开试读](https://juejin.cn/post/7723142026287579163) |
| **04** | **Nginx 网关安全加固** | 5 大高危配置坑、限流抗 CC、TLS 1.3 与开源 WAF | 已定稿 · 即将更新 |
| **05** | **服务器失陷应急排查 SOP** | 30 分钟止血、挖矿、WebShell、Java 内存马与后门排查 | 已定稿 · 即将更新 |
| **06** | **云原生与 K8s 安全攻防** | 容器逃逸隔离、镜像签名验签、RBAC 提权与 CEL/eBPF | 已定稿 · 即将更新 |
| **07** | **DevSecOps 与公有云治理** | Git 防泄密、Semgrep、SCA/SBOM、OIDC 与云基线体检 | 已定稿 · 即将更新 |
| **08** | **一线数据安全与密码学实战** | 脱敏、HMAC 盲索引检索、零宽水印、AES-GCM 与国密 | 已定稿 · 即将更新 |

> 想看每篇详细知识地图与自查项 → [上卷 01～08 逐篇拆解](./docs/upper-volume-network-security.md)

---

## 🤖 下卷 · AI 与大模型安全（09 ～ 12+ 篇，开放扩容）

| 篇号 | 专题 | 一句话看点 | 状态 |
| :---: | :--- | :--- | :---: |
| **09** | **AI 与大模型安全全景实战** | OWASP LLM / Agentic AI：Prompt 注入、RAG 越权与沙箱 | 精修实测中 |
| **10** | **MCP、Skills 与 AI 供应链安全** | Tool Poisoning、Rug Pull、`SKILL.md` 审计与代码门禁 | 排期中 |
| **11** | **私有模型部署与 AI 护栏** | Ollama/vLLM 暴露面排查、防越狱、PII 脱敏与审计 | 排期中 |
| **12** | **AI Agent 驱动安全自动化** | 白盒追踪 + 无害探针 + 修复复测的智能化安全审查 | 排期中 |
| **番外 / 13+** | **ESXi 隔离靶场与开放专题池** | 自建 Kali 靶场、API 零信任、业务风控、SOC 与热点复盘 | 持续扩容 |

> 查看下卷威胁模型与后续选题池 → [下卷 AI 安全拆解](./docs/lower-volume-ai-security.md)

---

## 🎯 怎么快速挑着读？

- **后端 / 全栈研发**：`02 → 03 → 04 → 07 → 08`（直接避开越权、竞态、网关与密钥泄露大坑）
- **AI / Agent 开发者**：`03 → 08 → 09 → 10 → 11 → 12`（从权限与数据隔离直通 LLM/RAG/MCP 防线）
- **运维 / SRE**：`04 → 05 → 06 → 07`（入口加固、30 分钟应急止血与 K8s/云基线）

---

## 🌟 订阅完整连载与答疑（知识星球）

加入知识星球 [**「蝎子莱莱爱打怪·AI与IM学习」**](https://t.zsxq.com/Vvopc) 一次获取：

- **《从网络安全到 AI 安全》上下卷全量连载**（已入星友可 [PC 直达安全专栏](https://wx.zsxq.com/columns/51115885524124?column_id=518845455184)）
- **分布式 IM 架构实战 35 篇体系**（配套 [OkIM 开源项目](https://github.com/598572/OkIM) 与 [完整目录](https://github.com/598572/OkIM/blob/main/docs/im-series.md)）
- **AI 工程实战复盘 + 星主直接答疑**

<details>
<summary>展开微信扫码加入知识星球</summary>
<br />
<p align="left">
  <a href="https://t.zsxq.com/Vvopc">
    <img src="./assets/zsxq-qr.jpg" width="180" alt="微信扫码加入知识星球：蝎子莱莱爱打怪·AI与IM学习" />
  </a>
</p>
</details>

---

> ⚖️ **合规声明**：所有内容仅用于合法书面授权测试、本地隔离靶场学习与研发自查，严禁未授权探测，详见 [合规与靶场说明](./docs/compliance-and-lab-setup.md)。  
> 🔗 更多开源：[OkIM 分布式 IM](https://github.com/598572/OkIM) · [xzll-allin-ai（AI 编程中文指南）](https://github.com/598572/xzll-allin-ai) · [作者主页 598572](https://github.com/598572)
