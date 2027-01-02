# GitHub 仓库状态

更新时间：2027-01-02

仓库：`cgxchen123/xianzao-tiangong`（原仓库名 `-`，已重命名）

默认分支：`main`

当前 tag：`v5.4.0`

## 已完成

- 项目档案骨架
- README / CHANGELOG
- 历史版本索引
- v5.3.6 / v5.4.0 发布记录与校验信息
- 比赛资料索引
- 修改与发布规范
- 真实性与能力边界说明
- 文档与本地链接一致性检查（GitHub Actions）
- 文档索引入口：README 增加「文档索引」小节，`docs/INDEX_BY_TOPIC.md` 与 `docs/INDEX_BY_DATE.md` 条目改为可点击链接并纳入本地链接校验
- 文档索引完整性检查：`scripts/check_docs.py` 校验除索引自身外所有 Markdown 文档都出现在 `docs/INDEX_BY_TOPIC.md` 中，并补齐索引缺失的 README、CONTRIBUTING、SECURITY、SOURCE_MIGRATION 与 history 文档
- ROADMAP 基线检查：`scripts/check_docs.py` 校验 `ROADMAP.md` 写明当前基线 v5.4.0，与 README/CHANGELOG 基线检查保持一致
- 版本归档一致性检查：`scripts/check_docs.py` 校验 `history/` 每个版本目录都有 `README.md` 并在 `docs/INDEX_BY_DATE.md` 中按目录日期列出，`releases/` 每个目录都有对应 `history/` 目录（`scripts/test_check_docs.py` 共 21 项测试）
- 历史版本表一致性检查：`scripts/check_docs.py` 校验 `docs/HISTORY_INDEX.md` 与 `docs/VERSION_HISTORY_DETAILED.md` 的版本标记集合一致且都包含当前基线 v5.4.0（`scripts/test_check_docs.py` 共 25 项测试）
- 历史归档 README 一致性检查：`scripts/check_docs.py` 校验 `history/README.md` 的「已确认版本」列表与 `history/` 目录一一对应（日期、版本前缀匹配，无多余条目）（`scripts/test_check_docs.py` 共 29 项测试）
- 状态文档基线检查：`scripts/check_docs.py` 校验 `docs/PROJECT_STATUS.md` 写明当前工程基线 v5.4.0、`docs/REPOSITORY_STATUS.md` 写明当前 tag `v5.4.0`（`scripts/test_check_docs.py` 共 33 项测试）
- 主题索引重复条目检查：`scripts/check_docs.py` 校验 `docs/INDEX_BY_TOPIC.md` 同一文档不得重复列出（`scripts/test_check_docs.py` 共 36 项测试）
- CHANGELOG 与历史归档一致性检查：`scripts/check_docs.py` 校验 `history/` 每个版本目录在 `CHANGELOG.md` 有对应 `## vX.Y.Z — YYYY-MM-DD` 标题且日期一致、每个 CHANGELOG 版本都有 `history/` 目录、版本按日期倒序排列（`scripts/test_check_docs.py` 共 41 项测试）
- 发布归档说明检查：`scripts/check_docs.py` 校验 `releases/README.md` 的「当前版本」等于最新 `history/` 版本且该版本有对应 `releases/` 目录（`scripts/test_check_docs.py` 共 45 项测试）
- README 文档索引完整性检查：`scripts/check_docs.py` 校验 README「文档索引」小节列出的 `docs/*.md` 链接与 `docs/` 下全部 Markdown 文件一一对应（`scripts/test_check_docs.py` 共 49 项测试）
- 历史版本日期一致性检查：`scripts/check_docs.py` 校验 `history/` 每个版本目录 README 的「日期」与 `docs/VERSION_HISTORY_DETAILED.md` 表中对应版本日期都等于目录日期（`scripts/test_check_docs.py` 共 54 项测试）
- ROADMAP 测试数一致性检查：`scripts/check_docs.py` 校验 ROADMAP「已完成」最后一条「共 N 项」等于 `scripts/test_*.py` 的实际测试数（`scripts/test_check_docs.py` 共 58 项测试）
- 主题索引链接文字一致性检查：`scripts/check_docs.py` 校验 `docs/INDEX_BY_TOPIC.md` 中每个本地链接的显示文字等于目标文件相对仓库根的路径（`scripts/test_check_docs.py` 共 62 项测试）
- 状态与结构文档一致性检查：`scripts/check_docs.py` 校验 `docs/REPOSITORY_STATUS.md` 最后一条「共 N 项测试」等于实际测试数、`docs/REPOSITORY_LAYOUT.md`「GitHub 仓库当前结构」列出的路径都存在（`scripts/test_check_docs.py` 共 69 项测试）
- 日期索引版本标签一致性检查：`scripts/check_docs.py` 校验 `docs/INDEX_BY_DATE.md` 表格中指向 `history/` 目录的链接文字以该目录版本号开头（如 `v5.3.6-final-release` 对应 `2026-09-29-v5.3.6`）（`scripts/test_check_docs.py` 共 73 项测试）
- CI 工作流命令检查：`scripts/check_docs.py` 校验 `.github/workflows/ci.yml` 包含文档检查与脚本单元测试两条命令（`scripts/test_check_docs.py` 共 77 项测试）
- 测试文档测试数检查：`scripts/check_docs.py` 校验 `docs/TESTING.md` 的「共 N 项测试」等于实际测试数（`scripts/test_check_docs.py` 共 81 项测试）
- 日期索引排序检查：`scripts/check_docs.py` 校验 `docs/INDEX_BY_DATE.md` 表格日期列按升序排列（`scripts/test_check_docs.py` 共 85 项测试）
- 版本历史日期排序检查：`scripts/check_docs.py` 校验 `docs/VERSION_HISTORY_DETAILED.md` 表格日期列按升序排列（`scripts/test_check_docs.py` 共 89 项测试）
- 版本历史索引顺序检查：`scripts/check_docs.py` 校验 `docs/HISTORY_INDEX.md` 阶段号从 1 连续递增、版本顺序与 `docs/VERSION_HISTORY_DETAILED.md` 一致且行数相同（`scripts/test_check_docs.py` 共 94 项测试）
- 主题索引分类条目检查：`scripts/check_docs.py` 校验 `docs/INDEX_BY_TOPIC.md` 每个 `## ` 分类标题下至少有一个 `- [` 条目、条目不得出现在分类标题之前，且索引至少有一个条目（`scripts/test_check_docs.py` 共 99 项测试）
- 日期索引说明列检查：`scripts/check_docs.py` 校验 `docs/INDEX_BY_DATE.md` 每个日期行都有非空说明列，缺失或为空时报 `row is missing a description`（`scripts/test_check_docs.py` 共 103 项测试）

## 当前未完成

完整源码、PDF、PPTX、截图及较大数据文件尚未作为 GitHub 文件入库，详见 `SOURCE_MIGRATION.md`。

因此目前仓库是“项目档案与版本管理基线”，不是“完整源码镜像”。
