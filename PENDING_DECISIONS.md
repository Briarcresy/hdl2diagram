# 架构决策记录（`rtl2diagram`）

最后更新：2026-12-21

## 已拍板决策

1. **项目选项**：Option 1 — Skill 开发（`rtl2diagram`），严格遵守“确定性脚本解析/渲染/校验 + Agent 语义分组/折叠/视觉美化”分工。
2. **默认主输出格式**：用 Python 标准库直接生成正交矢量 **SVG**。
3. **测试用例来源**：TinyRISCV 开源 SoC 与自建精简多模块用例（覆盖 `normal` / `edge` / `failure` 三类场景，便于构建人工真值并统计精确率、召回率与前后对比）。
4. **层级展示范围**：参考 [hybriddnn_architecture.png](file:///home/briarcresy/GPA/CS190D/project/references/hybriddnn_architecture.png) 的 **并排放大钻取（Side-by-Side Zoom-In）** 方式——左侧画顶层单层总图，右侧按 `expand_modules` 将关键子模块并排拉出放大并用虚线引导线连接；底层按模块逐层独立建模与校验。
5. **解析前端方案**：直接采用本机 **`verilator --json-only`** 作为主解析前端，获取编译器级 AST、精确位宽、端口方向与展开后的例化关系。
6. **校验器**核对原始摘要、作用域、实例、可见业务图元、端点、边级守恒、折叠归属与隐藏扇出。另由回归脚本检查正交路径和模块避障。
7. **IR 防幻觉隔离**：将单一 `arch_ir.json` 拆分为 **`ir_raw.json`**（确定性脚本生成，含规范化 SHA-256 摘要 `raw_digest`）+ **`ir_annotations.json`**（Agent 语义叠加层，绑定 `raw_digest`，拒绝虚构 ID、错误端点与重复成员）。
8. **UI 渲染方案定版**：保持 **方案 A（Gemini Carbon，极简学术论文风）** 作为 `rtl2diagram/scripts/` 正式生效方案；**方案 B（Claude Opus 5.5，强层级工程风）** 保留于 `ui_opus_backup/` 作为后续参考，不删除。
9. **转向由 LLM 主导的架构图设计**。本条更新第 1、2、4、6、7、8 项中有关渲染和校验的强制要求。保留 Verilator 完整解析，增加可选的架构摘要。LLM 根据 RTL 功能选择抽象层次、名称、布局、走线和领域图形，自主编写 SVG。脚本辅助检查文档安全、文字和边界，并导出局部预览供复核。成图无需绑定 `raw_digest`、逐边守恒、照搬实例名或套用固定模板。旧版确定性流程归档至 `legacy_v1/`，用于课程前后对比。

---

## 视觉参考图库

- [scarf_architecture.png](file:///home/briarcresy/GPA/CS190D/project/references/scarf_architecture.png)：低饱和度功能配色、实线数据流与虚线控制流区分、紧凑图例风格参考。
- [hybriddnn_architecture.png](file:///home/briarcresy/GPA/CS190D/project/references/hybriddnn_architecture.png)：多层级并排放大钻取（Side-by-Side Zoom-In）布局风格参考。
