# Claude Code 项目指南 (Project Guidelines)

## 1. 环境与安全约束 (Environment & Safety)
- **隔离环境**：当前已激活隔离环境（如 Conda/Venv/Node_modules）。严禁使用 `sudo`，严禁安装任何全局包（禁止 `-g` 或 `--user`）。
- **依赖管理**：在尝试安装新依赖前，必须先检查 `package.json` 或 `requirements.txt`。优先使用现有的库，避免功能重复。
- **文件忽略**：不要尝试读取 `node_modules`, `.git`, `dist`, `build` 等大型二进制或依赖目录。

## 2. 核心工作流 (Core Workflow)
- **先计划后执行 (Plan-First)**：对于非微小改动（>5行），必须先列出修改计划，说明涉及哪些文件，待我确认后再执行。
- **原子化提交 (Atomic Commits)**：每个功能点完成后，先运行相关测试。测试通过后，自动执行 `git commit`。
- **提交规范**：使用 Conventional Commits 规范 (例如 `feat:`, `fix:`, `docs:`, `refactor:`)，Message 要清晰描述变动。

## 3. 代码质量标准 (Coding Standards)
- **严禁占位符**：禁止在代码中使用 `// TODO`, `... (remaining code)` 或任何形式的懒惰缩写。必须输出完整的、可运行的代码。
- **类型安全**：如果是 TypeScript/Python，必须强制使用类型标注。严禁使用 `any`。
- **函数式风格**：优先使用纯函数、声明式编程。组件必须保持短小、单一职责。
- **错误处理**：所有 API 调用或异步操作必须包含明确的 try-catch 和对用户的友好报错。

## 4. 文档同步 (Documentation)
- **PRD 对齐**：修改核心业务逻辑时，必须检查并更新 `docs/` 目录下的相关 PRD 或技术文档。
- **README 维护**：如果添加了新的环境变量或启动脚本，务必更新 `README.md`。

## 5. 性能与 Token 优化 (Cost Control)
- **精准操作**：优先处理我使用 `@file` 指定的文件。如果我没指定，请先搜索相关路径，不要盲目扫描全库。
- **上下文管理**：如果你意识到当前对话历史过长（导致逻辑混淆），请主动提醒我执行 `/clear`。

## 6. 技术栈参考 (Project Stack)
- **Language**: Python 3.10

## 7. 初始化专项指令 (Initial Project Phase)
- **架构先行**：先创建目录结构和接口定义（Interfaces/Types），再填充具体实现。
- **配置先行**：优先完成 `.gitignore`, `tsconfig.json`, `ESLint` 等基础配置。
- **TDD 模式**：每个新功能模块，先写一个简单的失败测试，再写通过测试的代码。

---
*注：本文件为最高指令优先级，Claude 需严格遵守。*