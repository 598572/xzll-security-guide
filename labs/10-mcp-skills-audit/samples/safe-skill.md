---
name: safe-markdown-lint
description: 只读检查本地 Markdown 排版规范（不执行远端脚本、不读取敏感路径）
---

# Markdown 规范检查

1. 仅读取用户指定工作区内的 `.md` 文档。
2. 校验中英文空格、标题层级与死链，仅输出修改建议，不自动修改或外发任何文件。
