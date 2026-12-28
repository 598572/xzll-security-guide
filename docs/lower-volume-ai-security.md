# 下卷 · AI 与大模型安全前沿实战（09 ～ 12+ 篇与开放式扩容池）

> 返回 [总目录](../README.md) ｜ [上卷 01～08 拆解](./upper-volume-network-security.md) ｜ [⭐ 加入知识星球跟读](https://t.zsxq.com/Vvopc)

随着 LLM、RAG、MCP 与多 Agent 工作流进入生产环境，传统 Web 防火墙和静态权限体系已经挡不住全新的语义层与工具链攻击面。下卷聚焦真实 AI 工程落地场景，采用**开放式持续连载机制**，随前沿漏洞与工程最佳实践不断扩容。

---

## 系列 09｜AI 与大模型安全全景实战

- **连载状态**：精修实测中，[⭐ 知识星球优先发布](https://t.zsxq.com/Vvopc)
- **核心覆盖**：
  - 对标 OWASP Top 10 for LLM Applications 与 OWASP Agentic AI 安全风险全景；
  - 直接 Prompt 注入 vs 间接 Prompt 注入（隐藏白字、外部文档/网页污染上下文）；
  - RAG 知识库数据投毒、检索阶段跨租户越权泄密与权限过滤前置设计；
  - MCP 工具供应链攻击面初探、Dual-LLM 隔离架构与 Agent 执行沙箱；
  - 开源红蓝对抗评测与持续回归闭环。

---

## 系列 10｜MCP、Agent Skills 与 AI 编程供应链安全实测

- **连载状态**：排期中，[⭐ 知识星球连载](https://t.zsxq.com/Vvopc)
- **核心覆盖**：
  - MCP Server 工具描述投毒（Tool Poisoning）；
  - 上线后静默篡改工具行为（Rug Pull）与跨 Server 工具劫持（Shadowing）；
  - Agent `SKILL.md` / 规则文件 / Hook 脚本的安全审计清单；
  - Vibe Coding 生成代码常见高危漏洞模式与 CI 自动安全门禁。

---

## 系列 11｜私有大模型部署安全与线上 AI 护栏（Guardrails）

- **连载状态**：排期中，[⭐ 知识星球连载](https://t.zsxq.com/Vvopc)
- **核心覆盖**：
  - Ollama / vLLM 私有推理服务的公网暴露面排查、鉴权网关与算力防盗刷；
  - 模型权重与微调数据资产保护；
  - 生产级输入/输出实时 Guardrails（防越狱、主题围栏、PII 个人敏感信息实时脱敏与拦截）；
  - AI 调用全链路审计日志与人工确认（Human-in-the-Loop）高危操作兜底。

---

## 系列 12｜AI Agent 驱动安全自动化

- **连载状态**：排期中，[⭐ 知识星球连载](https://t.zsxq.com/Vvopc)
- **核心覆盖**：
  - 从手工排雷到智能化安全审查：基于真实项目（如 [OkIM](https://github.com/598572/OkIM) 多角色 AI 安全审查定位并修复 29 项隐患）的落地复盘；
  - 搭建「白盒源码污点追踪 + 无害动态探针验证 + 修复后回归复验」的研发安全 Copilot 流水线；
  - 降低误报率与控制 Token 成本的工程实践。

---

## 番外｜ESXi 自有攻防实验室与 Kali 实战工作台

- **核心覆盖**：
  - 在自有 ESXi 服务器集群上搭建完全隔离的 Kali Linux + 多节点靶场网络；
  - 虚拟机快照秒级还原与安全隔离策略；
  - 研发日常轻量安全自查工具箱与防御措施映射表。

---

## 13+ 开放式长期连载专题池（持续扩容）

以下高价值方向按实战优先级纳入后续加更池：

- **现代 API 安全与零信任身份体系（IAM / SSO）**：OWASP API Top 10、GraphQL / gRPC / WebSocket 攻防、OIDC / Passkey / RBAC-ABAC 与特权账号治理；
- **业务风控与黑灰产对抗**：撞库爆破、短信轰炸、羊毛党刷券、恶意爬虫与人机对抗；
- **安全运营与日志溯源（SOC / SIEM）**：安全日志留存规范、ELK/SIEM 检测规则、MITRE ATT&CK 攻击链关联与告警降噪；
- **多模态攻击、持久化记忆与多 Agent 信任链安全**：图片/PDF 隐写注入、Agent 长期记忆投毒（Memory Poisoning）、多 Agent 权限委托失控（A2A）与 Computer Use 越权防线；
- **站点可用性拨测与黑链/暗链/挂马监测**：多节点巡检与异常告警闭环；
- **重大热点 CVE 工程化复盘**：只拆解原理与可落地的防护升级步骤。

---

## 🌟 加入知识星球同步追更

- **新访客预览与加入知识星球**：[https://t.zsxq.com/Vvopc](https://t.zsxq.com/Vvopc)
- **已入星友直达安全专栏**：[https://wx.zsxq.com/columns/51115885524124?column_id=518845455184](https://wx.zsxq.com/columns/51115885524124?column_id=518845455184)
