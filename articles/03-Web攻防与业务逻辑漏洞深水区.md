# 从网络安全到 AI 安全 · 系列 03｜Web 攻防与业务逻辑漏洞深水区：越权矩阵、并发竞态、OAuth2/JWT 攻防与全报文加解密实战

> 📖 **GitHub 仓库免费公开试读（系列 03）** ｜ [返回仓库总目录](../README.md) ｜ [浏览 01～03 试读索引](./README.md) ｜ [⭐ 加入知识星球解锁 04～08 与下卷 AI 安全全量连载](https://t.zsxq.com/Vvopc)


> **合规与授权说明**：
> 本文所有实操演示均部署在**个人自有 ESXi 物理服务器集群内的隔离节点 `vm-200`（`192.168.1.200:28083`，Ubuntu 22.04.5 LTS）**上，并由本机 Mac 终端在家庭局域网内发起验证，不涉及任何公司或第三方真实系统。文中讨论的越权矩阵核查、并发竞态验证、OAuth2/JWT 加固、全报文防重放及 Burp Suite Montoya 插件示例，**仅限用于个人自有环境学习、企业研发上线前安全自检与取得明确书面授权的合法评估**。未获书面授权，严禁对任何外部系统抓包篡改、并发压测或逆向探测。

---

## 开篇：接棒系列 02，经典注入防住了，为什么业务照样会被打穿？

在上一篇《从网络安全到 AI 安全 · 系列 02｜授权渗透测试全流程与经典 Web 攻防》里，我们走完了授权评估的 5 个阶段，也在 ESXi 靶机上把 SQL 注入、XSS、SSRF、XXE、文件上传和反序列化这 6 类经典 Web 洞逐一验了一遍。

刚合上实验记录，**🦜 小鹦鹉（绿豆）**就扑棱着翅膀飞进来炫耀，**🐿️ 小松鼠（囤囤）**顺势举起小爪子问小蝎子：

> **🦜 小鹦鹉（绿豆）**（扑棱翅膀、举起大喇叭）：“嘎嘎！咱们全线上了 MyBatis 预编译、Vue 自动转义，外头还挂了高配云 WAF，SQL 注入和 XSS 全拦住了，上线稳啦！”
>
> **🐿️ 小松鼠（囤囤）**（眨眨眼、举起小爪子）：“咦，蝎子老师，配齐 WAF 和预编译之后，后端业务代码是不是就高枕无忧啦？”
>
> **🟣 小蝎子**（尾灯一亮、敲敲黑板）：“慢着！线上真正干出百万级资损的事故，十次里有八次跟 SQL 注入没关系，栽在 WAF 全程放行的**业务逻辑漏洞**和**认证授权缺陷**上。今天 **系列 03**，咱们直接进后端主场，拿真机靶机把这 4 块硬骨头一块块拆开。”
>
> **🐿️ 小松鼠（囤囤）**（拍拍爪）：“欧耶！笔记本和 Mac 终端都开好了，开干吧！”

### 本文目录速览

篇幅较长，先把整篇内容列在开头，方便按需跳读或收藏后对照排查：

- **一、越权漏洞矩阵与微服务四层防线**：IDOR 水平越权、垂直越权、跨租户与 Mass Assignment 批量赋值，附 Spring Boot DTO 写法、SQL 防跳步与 Mac 终端实测；
- **二、高并发单包竞态与 Java 事务锁坑**：HTTP/2 单包齐发原理、`@Transactional` 内加分布式锁为何照样超卖、数据库原子扣减与 12 并发核销实测；
- **三、OAuth 2.0（RFC 9700）与 JWT 五大攻防**：`redirect_uri` 精确比对、PKCE(S256)、`alg:none` 与算法混淆拦截、`jti` 黑名单即时吊销实测；
- **四、全报文防重放与 Burp 自动加解密插件**：前端 `JSON.stringify` 定位加密逻辑、后端时间窗 + Nonce + HMAC 验签 Filter、基于 Burp 官方 Montoya API（Java 21）写自动加解密插件与集成步骤，附 8 项回归复测；
- **五、六个常见业务坑与上线前 8 项必查清单**：负值金额、浮点截断、短信复用、支付回调幂等模板，以及可直接塞进 MR 模板的自查清单。

专栏目前的连载进度如下：

| 卷别 / 篇号 | 主题方向 | 核心内容 | 当前状态 |
| :--- | :--- | :--- | :---: |
| **上卷 · 01** | **网络安全全景大扫盲** | Web 代理、Burp 全家桶、OWASP Top 10:2025、PoC、BAS 攻击模拟、内网穿透与纵深防御 | ✅ 已完成 |
| **上卷 · 02** | **授权渗透测试全流程与经典 Web 攻防** | 授权边界与资产梳理、SQL 注入 / XSS / SSRF / XXE / 文件上传 / 反序列化防御与复测闭环 | ✅ 已完成 |
| **上卷 · 03（本篇）** | **Web 攻防与业务逻辑漏洞深水区** | 越权矩阵与 Spring 四层防线、HTTP/2 单包竞态与事务锁暗坑、OAuth2（RFC 9700）与 JWT 攻防、全报文防重放与 Burp Montoya 插件 | 🔥 **本篇** |
| **上卷 · 04** | **Nginx 网关安全加固与网站入口防线** | Nginx 5 大配置误配漏洞、`limit_req` 防 CC、TLS 1.3 与安全响应头、敏感路径防篡改、开源 WAF 与 JSON 审计日志 | 🚧 下篇更新 |
| **上卷 · 05** | **服务器失陷应急：木马、WebShell 与后门排查** | WebShell 查杀、Java 内存马、挖矿木马、Linux 持久化后门排查 30 分钟止血 SOP | 🚧 筹备中 |
| **上卷 · 06** | **云原生与 K8s 安全攻防实录** | 容器逃逸与 User Namespaces、镜像供应链、RBAC 提权、Cilium 微隔离、Falco/Tetragon eBPF 拦截 | 📝 粗稿已完成 |
| **上卷 · 07** | **DevSecOps 安全左移与公有云配置收敛** | Git 防密钥泄露（Gitleaks）、Semgrep / Trivy CI 卡点、公有云 AK/SK、OSS 与 IAM 最小权限收敛 | 🚧 筹备中 |
| **上卷 · 08** | **一线数据安全与密码学工程实战** | 敏感数据分类分级、API 链路脱敏、防拖库与水印溯源、AES/GCM/国密与 KMS 工程实践 | 🚧 筹备中 |
| **下卷 · 09** | **AI 与大模型安全全景实战** | OWASP LLM & Agentic 双榜、Prompt 注入、RAG 越权、MCP 供应链投毒与 Agent 沙箱 | 📝 粗稿已完成 |
| **下卷 · 10～12** | **AI 安全进阶与 Agent 自动化** | MCP/Skills 与 AI 编程供应链、私有大模型部署与线上护栏、AI Agent 自动化安全审查 | 🚧 筹备中 |
| **长期连载 · 13+（不封顶）** | **开放式安全专题与热点复盘** | 网站拨测/黑链/合规监测、API 与零信任 IAM、业务风控、SOC 溯源、多模态与热点 CVE 持续更新 | 🌱 持续更新 |

WAF 拦不住业务逻辑漏洞，原因很直白：WAF 靠语法特征拦截请求，能挡住 `' OR 1=1 --` 或 `<script>`；但业务逻辑攻击发过去的**每一个包都是格式完全合法的 JSON 报文**。把 `orderId: 5001` 改成 `5002`、1 毫秒内把 12 个领券请求同步撞进数据库、伪造 `alg: none` 的 JWT、重放昨天的支付签名包，WAF 看了都会直接放行，最后能兜住底的只有后端代码。

![图 1 · 为什么 WAF 拦不住？业务逻辑深水区 4 大战场](./images/web-logic-guide/fig01-waf-blindspot-comic.webp)

这次实验我在自有 ESXi 节点 **`vm-200`（`192.168.1.200:28083`）** 上跑了一套零第三方依赖的对照靶机 `lab-series-03/lab_server.py`（每类问题提供 `/v1` 脆弱版与 `/v2` 加固版），由本机 Mac 终端发起真实请求和 8 项自动化回归复测：

| 实测环境项 | 本篇实际配置 | 说明 |
| :--- | :--- | :--- |
| **本机操作端（MacBook Pro）** | `macOS 13.7.8`（`x86_64`） | 本机原生 Terminal.app 运行 `ssh`、`curl`、并发脚本与复测套件 |
| **ESXi 靶机节点 `vm-200`** | `192.168.1.200` · `Ubuntu 22.04.5 LTS`（`xzll-ubuntu2204`） | 运行 `lab-series-03/lab_server.py`（监听 `28083` 端口，仅限内网可达） |
| **靶机与复测脚本** | `lab-series-03/lab_server.py` + `retest_suite.py` | 纯 Python 3 标准库实现，覆盖越权、并发、JWT、签名防重放 4 大场景 |

---

## 一、越权漏洞全景矩阵：从 IDOR、批量赋值到微服务四层防线

> **🦡 平头哥**（挠挠大平头）：“哎呀，我明明在网关写了登录拦截器，没登录根本进不来，怎么还报高危越权呀？”
>
> **🟣 小蝎子**（咳咳、敲敲黑板）：“你只做了 **AuthN（认证：你是谁）**，没做 **AuthZ（授权：这条数据归不归你、你有没有权限调这个接口）**。”

在 OWASP Web Top 10 榜单里，**Broken Access Control（失效访问控制 / 越权）** 连续多年排在第一。它在企业安全评审里检出率高、危害大，修起来成本其实最低。

### 1.1 四类越权形态与 4 个隐蔽翻车变种

查越权别只盯着“改订单号看别人订单”这一种，生产项目里常漏的是这 **4 大形态**：

![图 2 · 越权漏洞 4 大形态：光验“你是谁”远远不够](./images/web-logic-guide/fig02-authz-matrix-comic.webp)

代码审计里，下面 4 个变种最容易漏网：

1. **误以为把自增 ID 换成 UUID 就修好了水平越权**：UUID 只是增加了猜测成本，并不等于权限校验。只要分享链接、推送消息或列表接口暴露了别人的 UUID，后端不验归属权照样会被读取。
2. **批量接口只校验列表第 1 条**：例如 `POST /api/orders/batchDelete` 传入 `{"ids": [5001, 5002, 5003]}`，如果代码只查了 `ids.get(0)` 的归属人，后续直接执行 `DELETE FROM orders WHERE id IN (...)`，攻击者把自己的订单放第一位，后面塞进他人订单号，就能整批删除。
3. **路径匹配与 HTTP 方法绕过**：老版本拦截器如果只拦截 `/api/admin/users` 且未处理尾斜杠、大小写或矩阵参数，改写为 `/api/admin/users/` 就可能绕过。现代 Spring Security 6+ 推荐默认全拒绝（`anyRequest().authenticated()`）配合方法级 `@PreAuthorize` 注解。
4. **Mass Assignment（批量赋值 / 过度绑定）**：图省事直接把数据库表实体 `UserEntity` 当成 Controller 的 `@RequestBody` 入参，或者用 `BeanUtils.copyProperties` 盲拷贝。前端页面明明只允许改 `nickname`，攻击者往 JSON 里多塞 `"role": "ADMIN", "balance": 999999`，就会直接写入数据库。

### 1.2 Java Spring Boot 照妖镜：反面教材 vs 生产级写法

看下面两段 Spring Boot 代码的对比：

```java
// ❌ 反面教材：Entity 直接接参（触发批量赋值）+ 信任请求体里的 userId（触发水平越权）
@PutMapping("/api/user/profile")
public Result<?> updateProfileBad(@RequestBody UserEntity user) {
    userMapper.updateById(user);
    return Result.ok();
}

// ✅ 生产级写法：专用 DTO 白名单 + 登录态上下文取身份 + SQL 归属条件兜底
public record UpdateProfileDTO(
    @NotBlank @Size(max = 32) String nickname,
    @Size(max = 256) String avatarUrl
) {}

@PutMapping("/api/user/profile")
@PreAuthorize("isAuthenticated()")
public Result<?> updateProfileGood(
        @Valid @RequestBody UpdateProfileDTO dto,
        @AuthenticationPrincipal LoginUser currentUser) {

    // 永远从服务端认证上下文获取不可伪造的 userId 与 tenantId
    LambdaUpdateWrapper<UserEntity> wrapper = new LambdaUpdateWrapper<UserEntity>()
        .eq(UserEntity::getId, currentUser.getUserId())
        .eq(UserEntity::getTenantId, currentUser.getTenantId())
        .set(UserEntity::getNickname, dto.nickname())
        .set(UserEntity::getAvatarUrl, dto.avatarUrl());

    int updated = userMapper.update(null, wrapper);
    if (updated == 0) {
        throw new AccessDeniedException("无权修改或记录不存在");
    }
    return Result.ok();
}
```

### 1.3 越权矩阵表与状态机防跳步

权限评审靠口头沟通很容易漏掉边缘接口。更稳妥的做法是在设计文档里直接落一张**「角色 × 接口 × 数据归属」越权矩阵表**，研发照表写注解和 SQL，测试照表逐项核对：

| 接口路径 | 未登录 | 普通买家（同租户） | 商家子账号（同租户） | A 租户管理员 | B 租户管理员 | 必须校验的归属与前置状态 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `GET /api/orders/{id}` | ❌ 401 | ✅ 仅本人订单 | ✅ 仅本店铺订单 | ✅ 本租户全部 | ❌ 403 | `tenant_id` + `owner_id/shop_id` 双校验 |
| `POST /api/orders/batchDelete` | ❌ 401 | ✅ 仅本人草稿单 | ❌ 403 | ✅ 本租户归档单 | ❌ 403 | 严禁只校第 1 条，`WHERE id IN (...) AND owner_id = ? AND status = 'DRAFT'` |
| `POST /api/orders/{id}/refund` | ❌ 401 | ✅ 仅本人已付单 | ✅ 仅本店铺单 | ✅ 本租户全部 | ❌ 403 | 前置状态必须为 `PAID/SHIPPED`，防未支付单发起退款 |
| `POST /api/orders/{id}/ship` | ❌ 401 | ❌ 403 | ✅ 仅本店铺已付单 | ✅ 本租户全部 | ❌ 403 | 前置状态必须为 `PAID`，防跳过支付直接发货 |
| `PUT /api/user/profile` | ❌ 401 | ✅ 仅本人白名单字段 | ✅ 仅本人白名单字段 | ✅ 仅本人白名单字段 | ✅ 仅本人白名单字段 | 专用 DTO 拦截 `role` / `balance` / `vipLevel` |
| `GET /api/admin/exportUsers` | ❌ 401 | ❌ 403 | ❌ 403 | ✅ 仅本租户脱敏导出 | ❌ 403 | 强制脱敏 + 导出任务归属校验 + 审计留痕 |

顺手提醒一下表里反复提到的**状态机跳步绕过**：多步流程（如“短信验证 → 人脸核验 → 重置密码”或“待支付 → 已支付 → 已发货”）绝不能只靠前端路由控制顺序。核心业务单据流转一律在 SQL 层锁死前置状态：

```sql
-- ✅ 发货防跳步 + 防重复发货：数据库层原子卡死前置状态必须为 PAID
UPDATE orders
SET status = 'SHIPPED', tracking_no = #{trackingNo}, shipped_at = NOW()
WHERE id = #{orderId}
  AND tenant_id = #{loginTenantId}
  AND shop_id = #{loginShopId}
  AND status = 'PAID';
-- 受影响行数 != 1 直接抛出异常回滚
```

### 1.4 微服务四层防越权架构 + Mac 终端实测 1

到了微服务架构下，还有一个高频暗坑：API 网关验完 JWT 后把 `X-User-Id`、`X-Tenant-Id` 写进请求头透传给下游服务，如果网关忘了先**清除公网请求原本携带的同名 Header**，攻击者只要在请求头里塞入 `X-User-Id: 1`，就能冒充管理员穿透下游接口。完整的四层纵深防线如下：

![图 3 · 微服务四层防越权纵深架构：从网关焊死到 SQL](./images/web-logic-guide/fig03-spring-4layer-comic.webp)

> 💡 **实测感受**：提测前最省时的越权回归办法，是在 Burp Suite 里装上免费插件 **Autorize**。填入低权限账号 B 的 Token 并勾选未登录态，再用高权限账号 A 把新功能所有按钮点一遍，Autorize 会自动替你重放比对，标红 `Bypassed!` 的就是实打实的越权接口。

直接从本机 Mac 终端连向 ESXi 靶机 `vm-200`（`192.168.1.200:28083`），跑两组对照请求：一组测 IDOR 水平越权（普通用户 Alice 查 Bob 的 89,000 元大单 `5002`），另一组测 Mass Assignment 批量赋值（Alice 往改昵称接口夹带 `role=ADMIN` 和 `balance=999999`）：

```bash
# 1. 核对 ESXi 靶机 vm-200 端口监听状态
ssh vm-200 'hostname && ss -tlnp | grep 28083'

# 2. IDOR 水平越权对比：Alice (tok-alice) 尝试查看 Bob 的订单 5002
curl -s -H 'X-Auth-Token: tok-alice' 'http://192.168.1.200:28083/v1/orders?id=5002'
curl -s -w ' [HTTP %{http_code}]\n' -H 'X-Auth-Token: tok-alice' 'http://192.168.1.200:28083/v2/orders?id=5002'

# 3. Mass Assignment 批量赋值对比：修改个人资料时夹带 role 与 balance
curl -s -X PUT -H 'X-Auth-Token: tok-alice' -d '{"nickname":"alice_pro","role":"ADMIN","balance":999999}' http://192.168.1.200:28083/v1/profile
curl -s -w '\n[HTTP %{http_code}]\n' -X PUT -H 'X-Auth-Token: tok-alice' -d '{"nickname":"alice_pro","role":"ADMIN","balance":999999}' http://192.168.1.200:28083/v2/profile
```

![图 4 · Mac 终端真机实拍：vm-200 上 IDOR 水平越权与 Mass Assignment 批量赋值拦截对比](./images/web-logic-guide/shot01-lab03-idor-and-mass-assign.webp)

`/v1/orders` 直接吐出了 Bob 的 89,000 元企业大单，`/v1/profile` 把 Alice 改成了 `role: ADMIN` 且余额涨到 `999999`；换到 `/v2` 后，两个越权请求都直接返回 `HTTP 403`。

---

## 二、高并发单包竞态进阶：HTTP/2 单包齐发与 Java 事务锁暗坑

> **🦡 平头哥**（拍拍胸脯）：“哼哼，不加锁直接冲鸭！我拿多线程脚本测了 20 次只成功 1 次，领券接口稳得很！”
>
> **🦊 红狐狸**（挑挑眉、嘿嘿嘿）：“切~ 你那是公网抖动替你排了队。换成 HTTP/2 单包齐发，1 毫秒撞穿你的库存！”

### 2.1 传统多线程测不出来，为什么 HTTP/2 单包攻击一击必杀？

很多研发在测“一张优惠券只能领一次”“余额 100 元不能提现两次”时，会自己写个多线程脚本发 20 个 HTTP/1.1 请求，跑完只成功 1 次就放心上线。

问题出在**网络抖动（Network Jitter）**。20 个独立 TCP 连接经过路由转发后，到达服务器的时间分散在几十毫秒内，而后端“先查库 → 判断 → 更新”的竞态窗口往往只有 3～5 毫秒，传统脚本大多擦肩而过。

PortSwigger 研究总监 James Kettle 提出的 **HTTP/2 Single-Packet Attack（单包竞态攻击）** 彻底消除了网络抖动：利用 HTTP/2 单连接多路复用特性，先把 20 路请求的头部和主体扣住只差最后 1 字节，再把这 20 路的尾帧**打包进同一个 TCP 数据包**一次性发出，让 20 个请求在 **1 毫秒内同时抵达后端线程池**！

![图 5 · 并发竞态原理：传统多线程 vs HTTP/2 单包齐发](./images/web-logic-guide/fig04-single-packet-race-comic.webp)

在 Burp Suite Repeater 里做授权并发验证只需三步：

1. 将目标请求复制 10～20 个 Tab，右键 `Add tab to group` 放进同一个 Tab Group；
2. 点击顶部 `Send` 旁的下拉箭头，选中 **`Send group in parallel (single-packet attack)`**；
3. 点击发送即可。若目标仅支持 HTTP/1.1，Burp 也会自动降级为末字节同步（Last-Byte Sync）。

### 2.2 进阶暗雷：跨接口竞态 + Java `@Transactional` 内加锁翻车

除了单接口超领券，真实项目里还有两个让老手栽跟头的场景：

- **跨接口状态机竞态**：同时把 `POST /cart/checkout`（结算 10 元便宜货）和 `POST /cart/add`（加购 8,000 元手机）塞进同一分组齐发。如果结算逻辑“先算价 10 元 → 扣款 → 再查一次购物车表生成发货单”，加购恰好插在扣款与生成发货单之间，就会低价带走高价商品。根治方式是结算瞬间生成**不可变订单快照（OrderSnapshot）**，后续算价、扣款、发货统一只读快照，绝不二次回查活跃购物车。
- **Java `@Transactional` 方法内部加分布式锁**：这是生产事故高发坑。`finally` 里执行 `lock.unlock()` 时，Spring AOP 外层的数据库事务**尚未执行 `COMMIT`**！此时线程 2 抢到锁进库查询，在 MySQL 默认的 `REPEATABLE READ` 隔离级别下读到的依然是扣款前的旧余额，导致照样超卖透支。

![图 6 · Java 经典翻车坑：@Transactional 内加锁为何照样超卖](./images/web-logic-guide/fig05-transactional-lock-comic.webp)

看一段标准反例与两套生产级根治模板（优先用方案 A 数据库原子条件更新，复杂跨表状态机用方案 B 锁包事务外）：

```java
// ❌ 反面教材：分布式锁写在 @Transactional 方法内部，放锁时事务还没 COMMIT！
@Transactional(rollbackFor = Exception.class)
public void withdrawBad(Long userId, BigDecimal amount) {
    RLock lock = redissonClient.getLock("lock:wallet:" + userId);
    lock.lock();
    try {
        Wallet wallet = walletMapper.selectByUserId(userId);
        if (wallet.getBalance().compareTo(amount) < 0) {
            throw new IllegalStateException("余额不足");
        }
        wallet.setBalance(wallet.getBalance().subtract(amount));
        walletMapper.updateById(wallet);
    } finally {
        lock.unlock(); // ⚠️ 致命窗口：锁已释放，但外层事务还没提交！
    }
}

// ✅ 方案 A（首选，性能最高）：唯一流水幂等 + 数据库原子条件 UPDATE 排他行锁
@Transactional(rollbackFor = Exception.class)
public void withdrawAtomic(Long userId, String bizOrderNo, BigDecimal amount) {
    if (amount == null || amount.compareTo(BigDecimal.ZERO) <= 0) {
        throw new IllegalArgumentException("金额必须大于 0");
    }
    // 1. 靠数据库 UNIQUE KEY(biz_order_no) 拦截重复提交
    walletLogMapper.insert(new WalletLog(bizOrderNo, userId, amount));

    // 2. 原子条件扣款：绝不“先 SELECT 再 UPDATE”
    // SQL: UPDATE wallet SET balance = balance - #{amount} WHERE user_id = #{userId} AND balance >= #{amount}
    int rows = walletMapper.deductBalanceAtomically(userId, amount);
    if (rows != 1) {
        throw new IllegalStateException("余额不足，事务回滚");
    }
}

// ✅ 方案 B（多表复杂状态机必须用分布式锁时）：锁必须严严实实包在事务外面
public void checkoutWithProperLock(Long userId) {
    RLock lock = redissonClient.getLock("lock:cart:" + userId);
    lock.lock();
    try {
        // 使用编程式事务，保证数据库 COMMIT 彻底落盘后，再执行 finally 释放锁
        transactionTemplate.executeWithoutResult(status -> {
            // 生成不可变 OrderSnapshot，后续算价与发货全部基于快照执行
        });
    } finally {
        if (lock.isHeldByCurrentThread()) {
            lock.unlock();
        }
    }
}
```

对于发奖、领券、提交工单等写接口，还可以叠加 **`Idempotency-Key` 一次性幂等请求头**：后端进业务前先用 Redis `SET idem:{uid}:{key} 1 EX 300 NX` 抢占执行权，抢不到直接返回 `409 Conflict`。

> 💡 **实测感受**：做并发测试时要提防“Session 串行锁造成的假阴性”。部分传统有状态 Session 框架会对同一个 Cookie 的并发请求自动排队，让你误以为没漏洞；但换成无状态 JWT，或用两个不同账号/不同终端 Token 同时操作同一业务资源时，竞态窗口立刻暴露。

### 2.3 Mac 终端实测 2：12 线程屏障并发核销优惠券 + 幂等键拦截

在本机 Mac 终端用 `threading.Barrier(12)` 让 12 个并发线程在同一时刻撞向 `vm-200:28083`（初始仅有 **1 张** `VIP100` 优惠券），对照 `/v1/coupon/redeem`（先查后改无锁）与 `/v2/coupon/redeem`（SQL 原子条件扣减 + `Idempotency-Key` 幂等头）：

```bash
# 1. 12 线程 Barrier 同步并发核销 1 张优惠券（对比 /v1 超发 vs /v2 原子扣减）
python3 race_demo.py

# 2. 重置库存后验证 Idempotency-Key 幂等头：首发 200 成功，携带同一幂等键重发直接 409
curl -s -X POST http://192.168.1.200:28083/lab/reset -H 'Content-Type: application/json' -d '{}'
curl -s -w '\n[HTTP %{http_code}]\n' -X POST -H 'Idempotency-Key: idem-order-9001' -d '{"code":"VIP100"}' http://192.168.1.200:28083/v2/coupon/redeem
curl -s -w '\n[HTTP %{http_code}]\n' -X POST -H 'Idempotency-Key: idem-order-9001' -d '{"code":"VIP100"}' http://192.168.1.200:28083/v2/coupon/redeem
```

![图 7 · Mac 终端真机实拍：12 并发核销优惠券超发至 -10 vs 原子更新严格 1 成功与幂等拦截](./images/web-logic-guide/shot02-lab03-race-condition.webp)

同样 1 张券、12 路齐发，`/v1` **有 11 次返回 200，最终库存被打穿到 `-10`**；切到 `/v2` 后，只有 **1 次成功、11 次返回 `HTTP 409`，最终库存停在 `0`**；携带相同 `Idempotency-Key: idem-order-9001` 重发时，第二次立刻返回 `409`。

---

## 三、身份认证深水区：OAuth 2.0（RFC 9700）与 JWT 五大攻防

越权查的是登录后能操作哪些数据，OAuth 2.0 / OIDC 和 JWT 管的是登录态本身。这一层出问题，往往直接导致任意账号接管。

![图 8 · 认证深水区：OAuth2（RFC 9700）与 JWT 攻防](./images/web-logic-guide/fig06-oauth2-jwt-attacks-comic.webp)

### 3.1 OAuth 2.0 / OIDC 三大高发坑（对齐 RFC 9700）

2025 年正式发布的 **RFC 9700（OAuth 2.0 Security Best Current Practice / BCP 240）** 把过去十多年血的教训写成了明确规范，排查自研 SSO 或第三方登录时重点盯住三条：

1. **`redirect_uri` 校验宽松导致授权码 `code` 泄露**：严禁使用 `startsWith`、子域通配符或正则匹配回调地址，否则攻击者可借路径穿越或站内开放重定向把 `?code=xxx` 导流到外部域名。**标准做法是白名单 `Set.contains(redirectUri)` 逐字符精确相等比对。**
2. **回调漏验 `state` 引发登录 CSRF 绑定劫持**：攻击者先获取带有自己身份的回调链接 `https://app.com/oauth/callback?code=CODE_ATTACKER`（不消费），再诱导已登录受害者点击。若后端未校验 `state == session.state`，受害者账号会被静默绑定到攻击者的第三方账号上。`state` 必须是高熵随机数，与当前浏览器会话强绑定且一次消费即删。
3. **未强制开启 PKCE 或沿用已废弃模式**：RFC 9700 已正式废弃 Implicit 隐式模式与 ROPC 密码模式，并要求**所有客户端（包含机密客户端）一律强制开启 `PKCE + S256`**（禁用降级的 `plain` 模式）。核心 Java 实现如下：

```java
// 1. 客户端生成高熵随机 code_verifier，计算 SHA-256 摘要作为 code_challenge
byte[] randomBytes = new byte[32];
new SecureRandom().nextBytes(randomBytes);
String codeVerifier = Base64.getUrlEncoder().withoutPadding().encodeToString(randomBytes);

byte[] digest = MessageDigest.getInstance("SHA-256").digest(codeVerifier.getBytes(StandardCharsets.US_ASCII));
String codeChallenge = Base64.getUrlEncoder().withoutPadding().encodeToString(digest);

// 2. 授权服务端换取 Token 时重算 SHA-256 并使用常量时间比对
byte[] recomputed = MessageDigest.getInstance("SHA-256").digest(clientVerifier.getBytes(StandardCharsets.US_ASCII));
byte[] savedChallenge = Base64.getUrlDecoder().decode(savedCodeChallenge);
if (!MessageDigest.isEqual(recomputed, savedChallenge)) {
    throw new OAuth2AuthenticationException("PKCE code_verifier 校验失败");
}
```

### 3.2 JWT 五大高危漏洞与 Spring Security 生产级加固

先明确一点：**JWT 默认的 `Header.Payload.Signature` 只是 Base64Url 编码，并不是加密**。任何人解码 Payload 就能直接看到明文，因此绝不能在 Payload 中放入密码、手机号或身份证号。

JWT 真正致命的漏洞，几乎都源于服务端验签时**盲目信任了 Header 里攻击者可控的字段**：

1. **`alg: none` 空算法绕过**：服务端直接读取 Header 里的 `alg` 字段决定验签方式，攻击者把 `alg` 改成 `none` 并去掉签名段，直接伪造 `role: ADMIN`。
2. **`RS256` → `HS256` 算法混淆**：服务端原本用 RSA 公钥验 `RS256` 签名，若代码盲信 Header 里的 `alg`，攻击者拉取公开的 RSA 公钥字节流当作 `HS256` 对称密钥伪造签名，服务端误用公钥按 HMAC 验签就会直接放行。
3. **`kid` 路径遍历与 SQL 注入**：把 Header 里的 `kid` 直接拼进本地文件路径或 SQL 语句查密钥。`kid` 只能从内存固定 `Map<String, Key>` 查表。
4. **`jku` / `jwk` 外部公钥注入**：验签库自动拉取 Header 指定的外部 JWKS URL，导致攻击者用自己的私钥签发任意令牌。必须彻底禁止动态信任外部 `jku`/`jwk`。
5. **长效 Token 无法即时吊销**：签发 7～30 天有效期的 JWT 且没有服务端吊销表，员工离职或用户改密码后旧令牌照常生效。

下面这套 **Spring Security OAuth2 Resource Server / Nimbus** 配置可以把上述 5 个坑一次性封死：

```java
@Configuration
public class JwtSecurityConfig {

    @Bean
    public JwtDecoder strictJwtDecoder(
            @Value("${security.jwt.public-key-location}") RSAPublicKey rsaPublicKey,
            StringRedisTemplate redisTemplate) {

        // 1. 服务端写死唯一算法 RS256，公钥仅从受信任本地配置加载，彻底忽略 Header 里的 alg/jku/jwk
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withPublicKey(rsaPublicKey)
                .signatureAlgorithm(SignatureAlgorithm.RS256)
                .build();

        // 2. 强校验 exp/nbf（允许 30s 时钟偏移）+ 严格比对 iss 与 aud
        OAuth2TokenValidator<Jwt> timestampValidator = new JwtTimestampValidator(Duration.ofSeconds(30));
        OAuth2TokenValidator<Jwt> issuerValidator = JwtValidators.createDefaultWithIssuer("https://auth.okim.internal");
        OAuth2TokenValidator<Jwt> audienceValidator = jwt -> {
            if (jwt.getAudience() != null && jwt.getAudience().contains("okim-api")) {
                return OAuth2TokenValidatorResult.success();
            }
            return OAuth2TokenValidatorResult.failure(new OAuth2Error("invalid_aud", "非法受众 aud", null));
        };

        // 3. Redis jti 黑名单校验：改密、离职或登出时写入 Redis（TTL = 令牌剩余有效期）
        OAuth2TokenValidator<Jwt> revocationValidator = jwt -> {
            String jti = jwt.getId();
            if (jti == null || Boolean.TRUE.equals(redisTemplate.hasKey("jwt:revoked:" + jti))) {
                return OAuth2TokenValidatorResult.failure(new OAuth2Error("token_revoked", "令牌已吊销", null));
            }
            return OAuth2TokenValidatorResult.success();
        };

        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(
                timestampValidator, issuerValidator, audienceValidator, revocationValidator));
        return decoder;
    }
}
```

OAuth2 / OIDC 与 JWT 的常见排查点整理如下：

| 协议模块 | 典型漏洞 | 常见翻车特征 | 整改标准 |
| :--- | :--- | :--- | :--- |
| **OAuth2** | `redirect_uri` 偷 `code` | `startsWith`、通配符或正则匹配 | 白名单 `Set.contains` 逐字符精确匹配 |
| **OAuth2** | 登录 CSRF 绑定劫持 | 回调不校 `state` 或写死固定值 | 高熵随机 `state` 绑定会话，一次消费即删 |
| **OAuth2** | 授权码截获盗用 | 未开 PKCE 或允许 `plain` 降级 | 全量强制 `PKCE + S256`，废弃 Implicit / ROPC |
| **OIDC** | ID Token 跨站重放 | 只验签名不校 `iss`/`aud`/`nonce` | 强校验 `iss`、`aud`、`exp` 与一次性 `nonce` |
| **JWT** | `alg:none` / 算法混淆 | 盲信 Header `alg` 动态选算法 | 服务端硬编码唯一算法白名单 |
| **JWT** | `kid` 注入 / `jku` 伪造 | 拿 `kid` 拼路径或自动拉取外部 JWKS | 仅从内存固定 `Map` 查表，禁用动态 `jku`/`jwk` |
| **JWT** | 离职改密无法踢人 | 长效 30 天 JWT 且无吊销机制 | 15～30 分钟短效 Access + Refresh 轮换 + Redis `jti` 黑名单 |

### 3.3 Mac 终端实测 3：JWT `alg:none` 绕过与 `jti` 黑名单即时吊销

在 Mac 终端拼一个不带签名的伪造令牌（`alg: none`, `role: ADMIN`）打向 `vm-200:28083`，顺带测一遍合法 `HS256` 令牌调用 `/v2/jwt/revoke` 吊销后的即时拦截效果：

```bash
# 1. 构造 alg=none 伪造超管 JWT，对比 /v1 放行与 /v2 拒绝
FORGED=$(python3 -c 'import base64,json; e=lambda d: base64.urlsafe_b64encode(json.dumps(d,separators=(",",":")).encode()).rstrip(b"=").decode(); print(e({"alg":"none","typ":"JWT"})+"."+e({"sub":"alice","role":"ADMIN"})+".")')
curl -s -H "Authorization: Bearer $FORGED" http://192.168.1.200:28083/v1/jwt/admin
curl -s -w '\n[HTTP %{http_code}]\n' -H "Authorization: Bearer $FORGED" http://192.168.1.200:28083/v2/jwt/admin

# 2. 签发合法 HS256 管理员令牌，验证吊销前 200 -> 写入 jti 黑名单 -> 吊销后立刻 401
VALID=$(curl -s 'http://192.168.1.200:28083/v2/jwt/issue?role=ADMIN&jti=jti-demo-2026' | python3 -c 'import sys,json; print(json.load(sys.stdin)["token"])')
curl -s -H "Authorization: Bearer $VALID" http://192.168.1.200:28083/v2/jwt/admin
curl -s -X POST -d '{"jti":"jti-demo-2026"}' http://192.168.1.200:28083/v2/jwt/revoke
curl -s -w '\n[HTTP %{http_code}]\n' -H "Authorization: Bearer $VALID" http://192.168.1.200:28083/v2/jwt/admin
```

![图 9 · Mac 终端真机实拍：JWT alg:none 伪造拦截与 jti 黑名单即时吊销生效](./images/web-logic-guide/shot03-lab03-jwt-attacks.webp)

`/v1/jwt/admin` 盲信了伪造 Header 里的 `alg=none` 直接放行；`/v2/jwt/admin` 返回 `HTTP 401 拒绝非法签名算法`；合法令牌把 `jti-demo-2026` 写进黑名单后，下一次请求立刻返回 `HTTP 401 令牌已被吊销`。

---

## 四、全报文加解密防重放 + Burp Montoya（Java 21）自动重签插件实战

这两年越来越多政企、金融和 SaaS 后台上线了全报文加密与请求签名（请求头带 `X-Timestamp`、`X-Nonce`、`X-Sign`，请求体是一串 `{"cipher":"..."}`）。这套机制对拦截爬虫、满足传输合规很有价值，但它**不能替代后端权限与业务校验**，因为只要代码跑在浏览器里，加密前的明文和签名逻辑在授权验收测试里都能定位还原。

![图 10 · 全报文加密防重放 + Burp Montoya 自动重签插件](./images/web-logic-guide/fig07-crypto-montoya-comic.webp)

### 4.1 授权测试定位前端加密逻辑 + 后端防重放四件套

授权测试遇到混淆过的前端代码时，不用满屏搜 `encrypt`。直接在 Chrome DevTools Console 里临时挂一段 `JSON.stringify` Hook，点击页面按钮就能拿到明文和调用栈：

```javascript
// 仅用于授权测试环境：定位明文 JSON 在哪一层被序列化并送入加密拦截器
(function () {
  const originStringify = JSON.stringify;
  JSON.stringify = function (obj, ...args) {
    const result = originStringify.apply(this, [obj, ...args]);
    if (typeof result === "string" && result.includes("orderId")) {
      console.log("[Hook JSON.stringify 命中明文]:", result);
      console.trace(); // 顺着调用栈点两下即可定位 Axios 请求拦截器
    }
    return result;
  };
})();
```

站在后端防守视角，一个经得起检验的防重放签名 Filter 必须同时守住 4 条底线：

1. **校验时间窗（`X-Timestamp`）**：与服务器当前时间差超过 ±60 秒直接拒掉，拦截过期包重放。
2. **一次性 `X-Nonce` 原子去重**：用 Redis `SET api:nonce:{nonce} 1 EX 150 NX`（TTL 必须大于时间窗的 2 倍），重复出现直接返回 `409 Conflict`。
3. **签名覆盖完整上下文**：把「请求路径 + 密文请求体 + 时间戳 + Nonce」拼在一起算 `HMAC-SHA256`，防止跨接口借签。
4. **常量时间比对签名**：使用 `MessageDigest.isEqual(...)` 替代 `String.equals(...)`，消除理论上的时序侧信道风险。

```java
@Component
public class AntiReplaySignFilter extends OncePerRequestFilter {

    private static final long MAX_SKEW_MS = 60_000L;
    private final StringRedisTemplate redisTemplate;
    private final byte[] hmacSecret;

    public AntiReplaySignFilter(StringRedisTemplate redisTemplate,
                                @Value("${security.api.hmac-secret}") String secret) {
        this.redisTemplate = redisTemplate;
        this.hmacSecret = secret.getBytes(StandardCharsets.UTF_8);
    }

    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse resp, FilterChain chain)
            throws ServletException, IOException {
        String tsHeader = req.getHeader("X-Timestamp");
        String nonce = req.getHeader("X-Nonce");
        String clientSign = req.getHeader("X-Sign");
        if (tsHeader == null || nonce == null || clientSign == null) {
            resp.sendError(HttpServletResponse.SC_UNAUTHORIZED, "缺少签名防重放请求头");
            return;
        }
        long ts = Long.parseLong(tsHeader);
        if (Math.abs(System.currentTimeMillis() - ts) > MAX_SKEW_MS) {
            resp.sendError(HttpServletResponse.SC_UNAUTHORIZED, "请求时间戳已过期");
            return;
        }
        Boolean firstSeen = redisTemplate.opsForValue()
                .setIfAbsent("api:nonce:" + nonce, "1", Duration.ofSeconds(150));
        if (!Boolean.TRUE.equals(firstSeen)) {
            resp.sendError(HttpServletResponse.SC_CONFLICT, "检测到重复 Nonce 重放请求");
            return;
        }
        CachedBodyHttpServletRequest wrappedReq = new CachedBodyHttpServletRequest(req);
        String toSign = wrappedReq.getRequestURI() + "|" + wrappedReq.getBodyAsString() + "|" + tsHeader + "|" + nonce;
        byte[] expected = hmacSha256(toSign.getBytes(StandardCharsets.UTF_8), hmacSecret);
        byte[] actual = HexFormat.of().parseHex(clientSign);
        if (!MessageDigest.isEqual(expected, actual)) {
            resp.sendError(HttpServletResponse.SC_UNAUTHORIZED, "签名校验失败");
            return;
        }
        chain.doFilter(wrappedReq, resp);
    }

    private byte[] hmacSha256(byte[] data, byte[] key) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(key, "HmacSHA256"));
            return mac.doFinal(data);
        } catch (Exception e) {
            throw new IllegalStateException("HMAC 计算异常", e);
        }
    }
}
```

### 4.2 Java 后端利器：基于 Burp Montoya API 写自动加解密插件（含集成步骤）

给系统上了全报文加密和防重放之后，研发和安全团队自己做授权回归测试会碰到一个现实麻烦：在 Burp Repeater 里每改一个参数，都要重新加密、换 Nonce、更新时间戳、重算 HMAC。

**什么是 Burp Montoya 插件？** Burp Suite 本身是 Java 写的，**Montoya API** 是官方（PortSwigger）推出的新一代插件开发接口（包名 `burp.api.montoya.*`，用来替代老旧的 `IBurpExtender`）。对 Java 后端来说，它用起来和写 Spring MVC 拦截器几乎一样：实现两个回调方法（发包前拦截、收包后拦截），打成一个 JAR 包拖进 Burp Suite 里，以后你在 Repeater 里直接改明文 JSON，插件会自动替你加密、补 Nonce、重算签名，回包时再自动解密展示。

完整开发与集成只需要 **4 步**：

**第 1 步：创建 Maven 工程（`pom.xml`）**，引入 Montoya API 依赖（`scope` 填 `provided`，因为 Burp Suite 运行时自带该 API）；如果业务用国密 SM4 等第三方库，顺手配上 `maven-shade-plugin` 打成单个 Fat JAR：

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.xzll.burp</groupId>
    <artifactId>burp-auto-crypto</artifactId>
    <version>1.0.0</version>

    <properties>
        <maven.compiler.release>21</maven.compiler.release>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>

    <dependencies>
        <!-- Burp Suite 运行时已内置 Montoya API，scope 写 provided 即可 -->
        <dependency>
            <groupId>net.portswigger.burp.extensions</groupId>
            <artifactId>montoya-api</artifactId>
            <version>2025.8</version>
            <scope>provided</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <!-- 若额外引入了国密 BouncyCastle / Fastjson2 等依赖，自动打进单个 Fat JAR -->
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-shade-plugin</artifactId>
                <version>3.6.0</version>
                <executions>
                    <execution>
                        <phase>package</phase>
                        <goals><goal>shade</goal></goals>
                    </execution>
                </executions>
            </plugin>
        </plugins>
    </build>
</project>
```

**第 2 步：写插件入口类 `AutoCryptoExtension.java`**（Burp 加载 JAR 时会自动扫描实现了 `BurpExtension` 接口的类，并执行 `initialize` 方法完成注册）：

```java
package com.xzll.burp;

import burp.api.montoya.BurpExtension;
import burp.api.montoya.MontoyaApi;

public class AutoCryptoExtension implements BurpExtension {

    @Override
    public void initialize(MontoyaApi api) {
        api.extension().setName("Auto-Encrypt & Sign Helper");
        // 注册全局 HTTP 拦截器，覆盖 Repeater / Intruder / Proxy 请求
        api.http().registerHttpHandler(new AutoCryptoHttpHandler(api));
        api.logging().logToOutput("[AutoCrypto] 插件加载成功！在 Repeater 添加 X-Auto-Encrypt: true 即可明文改包。");
    }
}
```

**第 3 步：写核心加解密拦截器 `AutoCryptoHttpHandler.java`**（在 Repeater 请求里带上标记头 `X-Auto-Encrypt: true`，发包前自动完成 AES-GCM 加密 + 全新 Nonce + 时间戳 + HMAC 重签，回包自动解密展示）：

```java
package com.xzll.burp;

import burp.api.montoya.MontoyaApi;
import burp.api.montoya.core.HighlightColor;
import burp.api.montoya.http.handler.*;
import burp.api.montoya.http.message.requests.HttpRequest;

import javax.crypto.Cipher;
import javax.crypto.Mac;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.HexFormat;
import java.util.UUID;

import static burp.api.montoya.http.handler.RequestToBeSentAction.continueWith;
import static burp.api.montoya.http.handler.ResponseReceivedAction.continueWith;

public class AutoCryptoHttpHandler implements HttpHandler {

    // 严格限定仅对内部测试域名生效，避免误触其他流量
    private static final String TARGET_HOST = "staging-api.okim.internal";
    private static final byte[] AES_KEY = "0123456789abcdef0123456789abcdef".getBytes(StandardCharsets.UTF_8);
    private static final byte[] HMAC_KEY = "staging-hmac-test-secret-key".getBytes(StandardCharsets.UTF_8);
    private static final SecureRandom RANDOM = new SecureRandom();
    private final MontoyaApi api;

    public AutoCryptoHttpHandler(MontoyaApi api) {
        this.api = api;
    }

    @Override
    public RequestToBeSentAction handleHttpRequestToBeSent(HttpRequestToBeSent req) {
        if (!TARGET_HOST.equalsIgnoreCase(req.httpService().host())
                || !"true".equalsIgnoreCase(req.headerValue("X-Auto-Encrypt"))) {
            return continueWith(req);
        }
        try {
            String encryptedJson = "{\"cipher\":\"" + aesGcmEncrypt(req.bodyToString()) + "\"}";
            String ts = String.valueOf(System.currentTimeMillis());
            String nonce = UUID.randomUUID().toString().replace("-", "");
            String sign = hmacSha256Hex(req.pathWithoutQuery() + "|" + encryptedJson + "|" + ts + "|" + nonce);

            // Montoya 不可变链式改包，withBody 会自动修正 Content-Length
            HttpRequest modified = req
                    .withRemovedHeader("X-Auto-Encrypt")
                    .withHeader("X-Timestamp", ts)
                    .withHeader("X-Nonce", nonce)
                    .withHeader("X-Sign", sign)
                    .withBody(encryptedJson);

            return continueWith(modified, req.annotations().withHighlightColor(HighlightColor.CYAN));
        } catch (Exception e) {
            api.logging().logToError("[AutoCrypto] 加密重签失败: " + e.getMessage());
            return continueWith(req);
        }
    }

    @Override
    public ResponseReceivedAction handleHttpResponseReceived(HttpResponseReceived resp) {
        if (!TARGET_HOST.equalsIgnoreCase(resp.initiatingRequest().httpService().host())) {
            return continueWith(resp);
        }
        String body = resp.bodyToString();
        if (!body.contains("\"cipher\":\"")) {
            return continueWith(resp);
        }
        try {
            int start = body.indexOf("\"cipher\":\"") + 10;
            int end = body.indexOf("\"", start);
            String plainJson = aesGcmDecrypt(body.substring(start, end));
            return continueWith(resp.withBody(plainJson), resp.annotations().withHighlightColor(HighlightColor.GREEN));
        } catch (Exception e) {
            api.logging().logToError("[AutoCrypto] 响应解密失败: " + e.getMessage());
            return continueWith(resp);
        }
    }

    private String aesGcmEncrypt(String plainText) throws Exception {
        byte[] iv = new byte[12];
        RANDOM.nextBytes(iv);
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(AES_KEY, "AES"), new GCMParameterSpec(128, iv));
        byte[] ct = cipher.doFinal(plainText.getBytes(StandardCharsets.UTF_8));
        byte[] out = new byte[iv.length + ct.length];
        System.arraycopy(iv, 0, out, 0, iv.length);
        System.arraycopy(ct, 0, out, iv.length, ct.length);
        return Base64.getEncoder().encodeToString(out);
    }

    private String aesGcmDecrypt(String b64) throws Exception {
        byte[] combined = Base64.getDecoder().decode(b64);
        byte[] iv = new byte[12];
        byte[] ct = new byte[combined.length - 12];
        System.arraycopy(combined, 0, iv, 0, 12);
        System.arraycopy(combined, 12, ct, 0, ct.length);
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(AES_KEY, "AES"), new GCMParameterSpec(128, iv));
        return new String(cipher.doFinal(ct), StandardCharsets.UTF_8);
    }

    private String hmacSha256Hex(String data) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(HMAC_KEY, "HmacSHA256"));
        return HexFormat.of().formatHex(mac.doFinal(data.getBytes(StandardCharsets.UTF_8)));
    }
}
```

**第 4 步：打包并集成到 Burp Suite（全程不到 1 分钟）**

1. 在项目根目录执行 `mvn clean package`，在 `target/` 目录下得到编译好的 `burp-auto-crypto-1.0.0.jar`（用 Gradle 的项目同理跑 `./gradlew jar`）；
2. 打开 Burp Suite（Community 版和 Pro 版均支持），顶部切到 **`Extensions` → `Installed` → 点击 `Add`**；
3. `Extension type` 选择 **`Java`**，点 `Select file ...` 选中刚打好的 `.jar` 文件，点 `Next` 加载；
4. 在插件的 **`Output`** 面板看到 `[AutoCrypto] 插件加载成功！` 后，打开 Repeater 把要测的请求体写成明文 JSON，请求头加上一行 **`X-Auto-Encrypt: true`** 点击 `Send`，就能看到发出的密文自动带齐合法签名，右侧回包也已自动还原成明文 JSON。

写 Montoya 插件顺手避开 4 个常见小坑：

1. **不要手算 `Content-Length`**：`req.withBody(...)` 会自动按 UTF-8 真实字节数重算请求头，手动算错反而会触发服务端 400 截断。
2. **用 `ToolType` 精准限定作用范围**：通过 `req.toolSource().isFromTool(ToolType.REPEATER, ToolType.INTRUDER)` 或显式标记头过滤，避免把浏览器正常 Proxy 流量二次加密。
3. **动态会话密钥用 `AtomicReference<byte[]>` 同步**：在 `handleHttpResponseReceived` 里顺手读取测试环境 `/api/login` 下发的会话密钥，无需每次重新打包。
4. **静态资源与 gzip 回包兜底**：解密前判断 `resp.statedMimeType()` 并做好 `try-catch`，防止图片或压缩响应抛错中断插件线程。

### 4.3 Mac 终端实测 4：签名防重放验证 + 8 项全量自动化复测闭环

在 Mac 终端先验一遍订单金额篡改与同包重放在 `vm-200:28083` 上的拦截效果，再跑 `lab-series-03/retest_suite.py` 过一遍本篇全部 8 项安全断言：

```bash
# 1. 明文篡改金额对比：订单 5001 原价 399 改成 1 元，/v1 直接受理，/v2 验签+重放全拦
curl -s -X POST -d '{"order_id":5001,"amount":1}' http://192.168.1.200:28083/v1/pay/submit

# 2. 运行 Series 03 全量 8 项自动化回归复测套件
python3 retest_suite.py
```

![图 11 · Mac 终端真机实拍：签名防重放三态验证与 Series 03 八项自动化复测全绿通过](./images/web-logic-guide/shot04-lab03-sign-replay-and-retest.webp)

合法签名首发返回 `200`，把同一个包原封不动再发一次立刻返回 `409 检测到重复 Nonce 重放攻击`，改掉金额则返回 `401 HMAC-SHA256 验签失败`，底部的 `retest_suite.py` **8/8 全部 PASS**。

---

## 五、六个常见业务坑 + 上线前 8 项安全自查清单

除了前面四大主战场，日常业务迭代里还有 **6 个看似简单却年年出事的逻辑坑**：

1. **负值数量 / 整数溢出引发反向扣款**：数量传 `-5` 或大数乘法溢出成负数。金额与数量必须显式校验严格大于 `0` 并设置单笔上限，乘法全程使用 `BigDecimal` 或 `Math.multiplyExact`。
2. **浮点精度截断**：用 `double` / `float` 算钱或手续费向下取整，容易被小额高频拆分抹零。资金计算一律用 `BigDecimal` 或以「分」为单位的 `Long`，并明确对平台安全的舍入方向。
3. **短信验证码跨场景复用**：Redis Key 必须同时绑定「`业务场景 + 手机号`」，校验错 5 次立即作废，**核销成功瞬间立即删除**，杜绝拿登录验证码去过换绑手机或提现接口。
4. **支付异步回调漏核金额与幂等**：回调验签之后，必须拿回调实付金额（分）与本地订单应付金额做精确比对，再用 `UPDATE orders SET status='PAID' WHERE order_no=? AND status='CREATED'` 原子推进状态，避免重复回调触发多次发货。
5. **多步流程缺一次性服务端票据**：找回密码、大额提现等流程，上一步通过后必须在 Redis 签发绑定 `userId + scene` 的 3 分钟一次性票据（`reset_ticket`），下一步强验票据并立即核销。
6. **异步导出任务与预签名链接越权**：导出任务表强绑定 `tenant_id + creator_id`，下载接口走后端鉴权后再签发 60 秒短时 OSS 预签名链接，文件一律用随机 UUID 命名。

顺手附上研发最常复制的两段防御模板——短信核销与支付回调幂等：

```java
// ✅ 模板 1：短信验证码防错位、防爆破、一次核销即销毁
public void verifySmsCode(String scene, String phone, String inputCode) {
    String codeKey = "sms:code:" + scene + ":" + phone;
    String failKey = "sms:fail:" + scene + ":" + phone;

    Long failCount = redisTemplate.opsForValue().increment(failKey);
    if (failCount != null && failCount == 1) {
        redisTemplate.expire(failKey, Duration.ofMinutes(5));
    }
    if (failCount != null && failCount > 5) {
        redisTemplate.delete(codeKey);
        throw new SecurityException("验证码错误次数过多，请重新获取");
    }
    String expected = redisTemplate.opsForValue().get(codeKey);
    if (expected == null || !MessageDigest.isEqual(
            expected.getBytes(StandardCharsets.UTF_8),
            inputCode.getBytes(StandardCharsets.UTF_8))) {
        throw new IllegalArgumentException("验证码错误或已过期");
    }
    redisTemplate.delete(codeKey);
    redisTemplate.delete(failKey);
}

// ✅ 模板 2：第三方支付异步回调（验签 + 实付金额强核对 + 原子状态机幂等）
@Transactional(rollbackFor = Exception.class)
public String handlePayCallback(PayCallbackPayload cb, String rawBody, String signature) {
    if (!payGatewayClient.verifySignature(rawBody, signature)) {
        throw new SecurityException("支付回调签名非法");
    }
    OrderEntity order = orderMapper.selectByOrderNo(cb.getOutTradeNo());
    if (order == null || !Objects.equals(order.getPayAmountFen(), cb.getTotalFeeFen())) {
        throw new SecurityException("实付金额与订单金额不一致");
    }
    // SQL: UPDATE orders SET status='PAID', channel_trade_no=#{tradeNo} WHERE order_no=#{orderNo} AND status='CREATED'
    int updated = orderMapper.markOrderPaidAtomically(order.getOrderNo(), cb.getChannelTradeNo());
    if (updated == 0) {
        return "SUCCESS"; // 重复回调幂等返回，绝不二次发货
    }
    fulfillmentService.triggerShipment(order);
    return "SUCCESS";
}
```

动到订单、资金、认证或权限目录的 PR，提测前可以对照下面这 8 项清单逐条核对（直接放进 GitLab / GitHub MR 模板最省事）：

![图 12 · 后端上线前自查：业务逻辑 8 项必查清单](./images/web-logic-guide/fig08-logic-redlines-comic.webp)

核心排查与修复要点速查：

| 风险领域 | 核心成因 | 无害复测关注点 | 研发根治要点 |
| :--- | :--- | :--- | :--- |
| **越权与批量赋值** | 缺归属/租户校验、Entity 直接接参 | 低权号查他人单、改资料夹带 `role`/`balance` | 专用 DTO 白名单 + 服务端上下文身份 + SQL 归属条件 + 网关清洗头 |
| **并发竞态** | 先查后改无锁、锁写在 `@Transactional` 内 | 12 并发齐发核销是否超发、库存是否变负 | 数据库原子条件 `UPDATE` + `Idempotency-Key` + 锁包事务外 + 不可变快照 |
| **OAuth2 / JWT** | 回调前缀匹配、盲信 `alg`、无吊销机制 | 伪造 `alg:none` 是否 401、吊销 `jti` 是否秒拦截 | 回调精确比对 + PKCE(S256) + 写死算法白名单 + 短效 + Redis `jti` 黑名单 |
| **签名与防重放** | 前端加密代替校验、缺 Nonce 与时间窗 | 同包重放是否 409、改金额是否 401 | ±60s 时间窗 + Redis `SETNX` Nonce + 路径入签 + 常量时间比对 + 服务端算价 |

---

## 写在最后

干了这么多年后端再做安全，落到代码里其实就两条铁律：别轻信前端传来的身份、金额和状态字段，把权限校验和并发底线直接写进服务端逻辑和数据库条件里。

下一篇 **系列 04《Nginx 网关安全加固与网站入口防线》** 会把视角拉到整个网站流量的第一道入口，用真实运行的 Nginx 容器带你手把手排查 5 大经典配置误配漏洞（Off-by-Slash、`add_header` 继承失效、路径解析绕过、伪造真实 IP、CRLF 注入），落地 `limit_req` 防 CC、TLS 1.3 加密与安全响应头、敏感路径防篡改，以及开源 WAF 与 JSON 安全审计日志。

你在日常开发或线上排查里，踩过最折腾人的越权、并发竞态或 JWT 坑是哪一个？欢迎直接在**评论区留言**交流，也可以通过 **GitHub（账号 `598572`）** 或 **Gitee（账号 `xzll-gitee`）** 私下联系我学习交流。

我是**蝎子莱莱爱打怪**（**知识星球**、公众号、稀土掘金、知乎全网同名，GitHub `598572` / Gitee `xzll-gitee`），**9 年老炮资深开发、清华大学出版社签约作者**，开源项目 **OkIM（原名 `xzll-im`）** 与 **`xzll-allin-ai`** 作者。聚焦 **AI 开发、AI 软件工程提效方法论与 AI 自媒体变现实践**，后端高并发架构与分布式 IM 技术分享持续输出。只写跑通过的实战与真思考，下篇见。

*蝎子莱莱，2026 年 12 月于北京。*

---

> ⭐ **继续阅读后续连载（04～08 传统安全 + 09～12+ AI 与大模型安全）**：
> - 配套代码与交互演练台已全量开源在本仓库：[返回总目录](../README.md) ｜ [上卷 01～08 逐篇拆解](../docs/upper-volume-network-security.md) ｜ [下卷 AI 安全拆解](../docs/lower-volume-ai-security.md)
> - 完整万字正文连载与星主答疑：[加入知识星球「蝎子莱莱爱打怪·AI与IM学习」](https://t.zsxq.com/Vvopc)
