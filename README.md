# Master Concept SOW 自动化工作流套件

本套件整合了 Master Concept（思想科技）GCP / GMP 售前（DAF）与交付（PSF）SOW 的全流程自动化能力：**交互式表单收集 → 全网情报与账单分析 → 方案确认 → 架构图生成 → 双语 Markdown 撰写 → 自动填入官方 Google Doc 模版**。

---

## 目录结构

```text
.
├── AGENTS.md                        # 工作区总控规则与启动表单规范
├── sow_intake_form_template.html    # 固定交互式 SOW 启动表单模版
├── SOW_Template_2026_EN.md          # 2026 英文标准模板
├── SOW_Template_2026_CN.md          # 2026 中文标准模板
├── sync_sow_to_gdoc.py              # 自动复制官方 Google Doc 模版并填充脚本
├── .agents/skills/                  # 6 个 SOW 专业 Skill（GCP/GMP × 通用/DAF/PSF）
├── billing/                         # 放置客户历史账单 CSV（本地使用，勿提交敏感数据）
└── generated-diagrams/              # 自动生成的架构图存放目录
```

---

## 使用前环境准备（仅需一次）

### 1. Python 3 与 Google Workspace CLI (`gws`)
`sync_sow_to_gdoc.py` 依赖 `python3`（标准库即可，无需额外 pip 包）与 `gws` CLI：

```bash
# 确认已安装 gws（若未安装请先安装 google-workspace-cli）
which gws

# 配置 OAuth 客户端并登录（会打开浏览器授权 Google 账号）
gws auth setup
gws auth login --scopes https://www.googleapis.com/auth/drive,https://www.googleapis.com/auth/documents
```

> **权限提示**：请确保登录的 Google 账号对官方模版文档（`1qp5KyZs1RYWZwt1I6-EuAmrnqOTU1Ked2uQBkoDrNBw`）拥有**只读/复制**权限，且对目标 Google Drive 文件夹拥有**写入**权限。

### 2. 可选 MCP 工具
- **中文版 Google Doc 创建**：如需同时输出中文版 Google Doc，请配置 `google-office-tool` MCP。
- **架构图生成**：如需自动生成第 2.3 节架构图，请配置支持生图的 MCP（如 `nanobanana` / `geminiTool`）。

---

## 日常使用方式

1. 在 **Antigravity** 中打开本目录作为工作区。
2. 将客户的账单 CSV（如有）放入 `./billing/` 目录。
3. 在对话框直接输入：**“我要写一份 SOW”**。
4. AI 会自动弹出交互式表单，选择 SOW 类型并填写客户名称、预算、排期、Lead 与目标 Drive 文件夹 ID 后，点击**「生成并复制 SOW 需求摘要」**（或预览框右上角复制图标）粘贴发送。
5. 确认 AI 拟定的项目名称与方案方向后，等待生成双语 `.md` 与最终带完整官方格式的英文 Google Doc（第 2.3 节架构图会保留本地图片路径占位符以避免 Drive 公开分享告警，按提示将本地 PNG 拖入文档即可）。
