# 上卷 · 传统网络安全全景实战（01 ～ 08 篇逐篇拆解）

> 返回 [总目录](../README.md) ｜ [🆓 稀土掘金公开专栏](https://juejin.cn/column/7720049581874823202) ｜ [⭐ 加入知识星球看完整连载](https://t.zsxq.com/Vvopc)

上卷 8 篇打通「认知扫盲 → Web 攻防与业务逻辑 → 入口网关 → 服务器应急 → 容器与 K8s → 研发供应链与公有云 → 数据安全与密码学」完整链路，全部在自有 ESXi 隔离靶场与原生终端实测验证。

---

## 系列 01｜网络安全全景大扫盲

- **阅读入口**：[🆓 稀土掘金公开试读](https://juejin.cn/post/7720072182710091776) ｜ [⭐ 知识星球完整版](https://t.zsxq.com/Vvopc)
- **核心覆盖**：
  - 安全圈高频黑话词典（PoC / EXP / 0day / Nday / WAF / EDR / BAS / 纵深防御）；
  - Web 代理与 HTTPS 中间人抓包原理，Burp Suite 核心组件实战；
  - 对标 OWASP Top 10:2025 的风险演进视角；
  - 无害 PoC 验证思维、攻击模拟（BAS）与内网横向防线全貌。

---

## 系列 02｜授权渗透测试全流程与经典 Web 攻防

- **阅读入口**：[🆓 稀土掘金公开试读](https://juejin.cn/post/7722522322138120243) ｜ [⭐ 知识星球完整版](https://t.zsxq.com/Vvopc)
- **核心覆盖**：
  - 合法书面授权边界、资产测绘与信息收集流程；
  - 6 类高频经典漏洞攻防闭环：XSS、SQL 注入、SSRF、XXE、文件上传、反序列化；
  - 自有 ESXi 隔离靶机实操验证与修复后回归复测；
  - 研发视角可读懂的渗透测试报告与整改闭环。

---

## 系列 03｜Web 攻防与业务逻辑漏洞深水区

- **阅读入口**：[🆓 稀土掘金公开试读](https://juejin.cn/post/7723142026287579163) ｜ [⭐ 知识星球同步更新](https://t.zsxq.com/Vvopc)
- **核心覆盖**：
  - 水平/垂直越权（IDOR / BOLA）系统排查与 Spring 四层权限防线；
  - HTTP/2 单包并发竞态（Race Condition）与数据库事务锁暗坑；
  - OAuth2（RFC 9700）与 JWT 五大攻防误区（`alg: none`、密钥混淆、越权签发、未吊销等）；
  - 全报文加解密逆向排查与 Burp Montoya（Java 21 + Maven）插件实战。

---

## 系列 04｜Nginx 网关安全加固与网站入口防线

- **连载状态**：已定稿，[⭐ 知识星球优先发布](https://t.zsxq.com/Vvopc)
- **核心覆盖与自查重点**：
  - 5 大高频 Nginx 线上高危配置坑：`alias` Off-by-Slash 目录穿越、`add_header` 层级继承覆盖、路径解析绕过、伪造 `X-Forwarded-For` 真实 IP、CRLF 注入；
  - `limit_req` / `limit_conn` 抗 CC 限流策略；
  - TLS 1.3 与安全响应头（HSTS / CSP / X-Frame-Options 等）；
  - 敏感路径封堵、开源 WAF 挂载与结构化 JSON 安全审计日志。

---

## 系列 05｜服务器失陷应急：木马、WebShell 与后门排查 SOP

- **连载状态**：已定稿，[⭐ 知识星球优先发布](https://t.zsxq.com/Vvopc)
- **核心覆盖与自查重点**：
  - 告警触发后「30 分钟止血五步法」（保留现场证据优先于盲目重启）；
  - 挖矿木马与 `(deleted)` 无文件进程定位；
  - WebShell 静态扫描与时间戳伪造排查；
  - Java 内存马（Filter / Servlet / Controller / Agent）Arthas 取证与清除；
  - Linux 持久化后门排查清单（cron / systemd / SSH authorized_keys / LD_PRELOAD）与一键排查脚本。

---

## 系列 06｜云原生与 K8s 安全攻防实录

- **连载状态**：已定稿，[⭐ 知识星球优先发布](https://t.zsxq.com/Vvopc)
- **核心覆盖与自查重点**：
  - 容器逃逸底层风险与 `hostUsers: false`（User Namespaces）隔离实践；
  - 镜像供应链闭环：Distroless 最小镜像 + Trivy 漏洞扫描 + Cosign 无密钥签名 + Kyverno 准入验签；
  - K8s RBAC 6 条隐蔽提权捷径排查；
  - Pod Security Admission（PSA）+ 原生 CEL 准入策略 + `etcd` KMS v2 静态加密；
  - Cilium 网络微隔离与 Falco / Tetragon eBPF 运行时检测。

---

## 系列 07｜DevSecOps 安全左移与公有云配置治理

- **连载状态**：已定稿，[⭐ 知识星球优先发布](https://t.zsxq.com/Vvopc)
- **核心覆盖与自查重点**：
  - Git 防 AK/SK 泄露：Gitleaks + Pre-commit 卡点与历史提交泄露止损；
  - Semgrep 增量 SAST 自定义规则拦截业务高危写法；
  - Maven SCA 依赖漏洞治理与 CycloneDX SBOM 资产清单；
  - CI/CD 防投毒与无长期密钥的 OIDC 短期凭据认证；
  - 公有云 OSS 桶权限、IAM 最小权限与安全组 8 项基线体检。

---

## 系列 08｜一线数据安全与密码学工程实战

- **连载状态**：已定稿（上卷收官），[⭐ 知识星球优先发布](https://t.zsxq.com/Vvopc)
- **核心覆盖与自查重点**：
  - 敏感数据 L1～L4 分类分级与基于规则/校验位的自动化发现；
  - 接口返回与日志链路动态脱敏，杜绝明文打日志；
  - 密态检索工程解：HMAC-SHA256 盲索引（Blind Index）实现手机号/身份证加密后秒查；
  - 防拖库限流与零宽字符盲水印溯源；
  - AES-GCM 正确用法（告别 ECB / 固定 IV）、国密 SM3/SM4 与 KMS 信封加密无停机密钥轮转。

---

## 🌟 订阅完整万字版与答疑

- **新访客预览与加入知识星球**：[https://t.zsxq.com/Vvopc](https://t.zsxq.com/Vvopc)
- **已入星友直达安全专栏**：[https://wx.zsxq.com/columns/51115885524124?column_id=518845455184](https://wx.zsxq.com/columns/51115885524124?column_id=518845455184)
