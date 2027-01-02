# 路线图（ROADMAP）

当前基线：v5.4.0（2026-10-07）

仓库定位：芯造天工 v5.4.0 的项目档案与版本索引，只保存 UTF-8 文本档案；源码、可执行程序与较大数据文件未入库，详见 [SOURCE_MIGRATION.md](SOURCE_MIGRATION.md)。

本文件是仓库的总入口：产品路线与 [docs/ROADMAP.md](docs/ROADMAP.md) 保持一致，同时列出档案仓库本身的维护计划。

## 产品路线

### P0：比赛前

- 普通大模型对照实验
- 真实学生用户试用
- 真实硬件闭环演示
- 完整匿名材料检查

### P1：比赛后

- KiCad / EDA 导出接口
- 更细粒度器件证据链
- 更系统的 Datasheet 解析与人工复核界面
- 用户反馈 → 失败模式库

### P2：长期

- 仿真工具链联动
- PCB / 原理图一致性检查
- 更多 MCU / 电源 / 外设知识库

详细说明见 [docs/ROADMAP.md](docs/ROADMAP.md) 与 [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)。

## 档案仓库维护计划

### 已完成

- 仓库更名为 `cgxchen123/xianzao-tiangong`，整理项目档案、版本历史、比赛提交地图与证据台账。
- 建立文档检查 CI（`scripts/check_docs.py`）：必需文件存在性、本地链接有效性、基线版本号与旧仓库名检查。
- 发布 v5.4.0 基线 tag 与发布校验记录（[releases/2026-10-07-v5.4.0](releases/2026-10-07-v5.4.0)）。
- 为 `scripts/check_docs.py` 补充 10 项单元测试并接入 CI（`Run script unit tests`）。
- 为 `scripts/check_docs.py` 增加文档索引完整性检查（`missing_from_index`）并补 4 项测试（共 14 项）；`docs/INDEX_BY_TOPIC.md` 补齐 README、CONTRIBUTING、SECURITY、SOURCE_MIGRATION 与 history 文档，新增「仓库治理」分组。
- 为 `scripts/check_docs.py` 增加 ROADMAP 基线检查（`check_roadmap_baseline`）并补 2 项测试（共 16 项）。
- 为 `scripts/check_docs.py` 增加版本归档一致性检查（`check_version_archives`）：`history/` 版本目录必须有 `README.md` 且按目录日期列入 `docs/INDEX_BY_DATE.md`，`releases/` 目录必须有对应 `history/` 目录；补 5 项测试（共 21 项）。
- 为 `scripts/check_docs.py` 增加历史版本表一致性检查（`check_history_versions`）：`docs/HISTORY_INDEX.md` 与 `docs/VERSION_HISTORY_DETAILED.md` 的版本标记集合必须一致且都包含当前基线 v5.4.0；补 4 项测试（共 25 项）。
- 为 `scripts/check_docs.py` 增加历史归档 README 一致性检查（`check_history_readme`）：`history/README.md` 的「已确认版本」条目与 `history/` 目录一一对应，日期一致、版本前缀匹配、无多余条目；补 4 项测试（共 29 项）。
- 为 `scripts/check_docs.py` 增加状态文档基线检查（`check_status_baseline`）：`docs/PROJECT_STATUS.md` 写明当前工程基线 v5.4.0、`docs/REPOSITORY_STATUS.md` 写明当前 tag `v5.4.0`；补 4 项测试（共 33 项）。
- 为 `scripts/check_docs.py` 增加主题索引重复条目检查（`check_index_duplicates`）：`docs/INDEX_BY_TOPIC.md` 同一文档不得重复列出（路径归一化后比较）；补 3 项测试（共 36 项）。
- 为 `scripts/check_docs.py` 增加 CHANGELOG 与历史归档一致性检查（`check_changelog_archives`）：每个 `history/` 版本目录必须在 `CHANGELOG.md` 有对应 `## vX.Y.Z — YYYY-MM-DD` 标题且日期一致，每个 CHANGELOG 版本必须有对应 `history/` 目录，版本按日期倒序排列；补 5 项测试（共 41 项）。
- 为 `scripts/check_docs.py` 增加发布归档说明检查（`check_release_readme`）：`releases/README.md` 的「当前版本」必须等于最新 `history/` 版本，且该版本必须有对应 `releases/` 目录；补 4 项测试（共 45 项）。
- 为 `scripts/check_docs.py` 增加 README 文档索引完整性检查（`check_readme_doc_index`）：README「文档索引」小节列出的 `docs/*.md` 链接必须与 `docs/` 下全部 Markdown 文件一一对应；补 4 项测试（共 49 项）。
- 为 `scripts/check_docs.py` 增加历史版本日期一致性检查（`check_history_detail_dates`）：`history/` 每个版本目录的 README 日期与 `docs/VERSION_HISTORY_DETAILED.md` 表中对应版本的日期都必须等于目录日期；补 5 项测试（共 54 项）。
- 为 `scripts/check_docs.py` 增加 ROADMAP 测试数一致性检查（`check_roadmap_test_count`）：ROADMAP「已完成」最后一条「共 N 项」必须等于 `scripts/test_*.py` 的实际测试数；补 4 项测试（共 58 项）。
- 为 `scripts/check_docs.py` 增加主题索引链接文字一致性检查（`check_topic_index_labels`）：`docs/INDEX_BY_TOPIC.md` 中每个本地链接的显示文字必须等于目标文件相对仓库根的路径；补 4 项测试（共 62 项）。
- 为 `scripts/check_docs.py` 增加状态文档测试数检查（`check_repository_status_test_count`）与仓库结构说明路径检查（`check_repository_layout`）：`docs/REPOSITORY_STATUS.md` 最后一条「共 N 项测试」等于实际测试数、`docs/REPOSITORY_LAYOUT.md`「GitHub 仓库当前结构」列出的路径都存在；补 7 项测试（共 69 项）。
- 为 `scripts/check_docs.py` 增加日期索引版本标签一致性检查（`check_index_date_labels`）：`docs/INDEX_BY_DATE.md` 表格中指向 `history/` 目录的链接文字必须以该目录版本号开头；补 4 项测试（共 73 项）。
- 为 `scripts/check_docs.py` 增加 CI 工作流命令检查（`check_workflow_commands`）：校验 `.github/workflows/ci.yml` 包含 `python scripts/check_docs.py` 与 `python -m unittest discover -s scripts -p "test_*.py"` 两条命令；补 4 项测试（共 77 项）。
- 为 `scripts/check_docs.py` 增加 `docs/TESTING.md` 测试数检查（`check_testing_doc_count`）：校验 `docs/TESTING.md` 中「共 N 项测试」等于 `scripts/test_*.py` 的实际测试数，并在 `docs/TESTING.md` 新增「当前仓库脚本测试」小节；补 4 项测试（共 81 项）。
- 为 `scripts/check_docs.py` 增加日期索引排序检查（`check_index_date_order`）：`docs/INDEX_BY_DATE.md` 表格日期列必须按日期升序排列（同日多行允许），出现更早日期时报错；补 4 项测试（共 85 项）。
- 为 `scripts/check_docs.py` 增加版本历史日期排序检查（`check_history_date_order`）：`docs/VERSION_HISTORY_DETAILED.md` 表格日期列必须按日期升序排列（同日多行允许），出现更早日期时报错；补 4 项测试（共 89 项）。
- 为 `scripts/check_docs.py` 增加版本历史索引顺序检查（`check_history_index_order`）：`docs/HISTORY_INDEX.md` 阶段号必须从 1 连续递增，版本顺序必须与 `docs/VERSION_HISTORY_DETAILED.md` 一致且行数相同；补 5 项测试（共 94 项）。
- 为 `scripts/check_docs.py` 增加主题索引分类条目检查（`check_topic_sections`）：`docs/INDEX_BY_TOPIC.md` 每个分类标题下至少有一个条目、条目不得出现在分类标题之前且索引至少有一个条目；补 5 项测试（共 99 项）。
- 为 `scripts/check_docs.py` 增加日期索引说明列检查（`check_index_date_descriptions`）：`docs/INDEX_BY_DATE.md` 每个日期行必须有非空说明列；补 4 项测试（共 103 项）。
- README 增加「文档索引」小节；`docs/INDEX_BY_TOPIC.md` 与 `docs/INDEX_BY_DATE.md` 条目改为 Markdown 链接，纳入 `scripts/check_docs.py` 的本地链接校验。

### 持续维护

- 每次新增或修改文档后运行 `python scripts/check_docs.py`，保持本地链接与必需文件检查通过。
- 修改 `scripts/` 下的脚本后运行 `python -m unittest discover -s scripts -p "test_*.py"`，保持脚本单元测试通过。
- 新版本发布时同步更新 [CHANGELOG.md](CHANGELOG.md)、[docs/VERSION_HISTORY_DETAILED.md](docs/VERSION_HISTORY_DETAILED.md)、[history/](history/README.md)、[releases/](releases/README.md) 与 [docs/EVIDENCE_LEDGER.md](docs/EVIDENCE_LEDGER.md)。
- 对外结论保持真实性原则：事实是什么、证据在哪里、证据只支持到什么范围；没有原始证据的数据统一写「待验证」。

### 目标状态

- 具备真实文件写入能力后，把当前源码与大文件逐步入库，并记录对应 commit/tree/tag（当前只记录本地整理版 ZIP 的 SHA-256，不声称 ZIP 已作为 GitHub 文件存在）。

## 版本规则

- 版本号必须与实际交付内容对应，禁止「为了好看」跳版本。
- 修复类版本写明复现输入、错误行为、修复行为和回归测试。
- 比赛材料变化不能伪装成算法能力变化。
- 新增能力必须同时更新能力边界和验证证据。

## 相关文档

- [README.md](README.md)：项目定位、仓库结构与验证口径
- [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)：项目状态与当前最大短板
- [docs/ROADMAP.md](docs/ROADMAP.md)：产品路线详细版
- [docs/EVIDENCE_LEDGER.md](docs/EVIDENCE_LEDGER.md)：证据台账
- [docs/RELEASE_POLICY.md](docs/RELEASE_POLICY.md)：发布规则
- [SOURCE_MIGRATION.md](SOURCE_MIGRATION.md)：源码迁移与归档状态
