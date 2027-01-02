# 芯造天工（XinZaoTianGong）

> 面向高校嵌入式原型开发的可信 AI 硬件方案生成与风险审查系统

**当前基线：v5.4.0｜2026-10-07**  
**参赛方向：2026 AIC 第八届全球校园人工智能算法精英大赛｜算法创新赛｜AI+场景创新**

> **仓库定位**：本仓库是芯造天工 v5.4.0 的项目档案与版本索引，包含文档、比赛资料索引、历史版本说明与发布校验记录。完整源码、可执行程序、PDF/PPTX 与较大数据文件未入库，详见 [SOURCE_MIGRATION.md](SOURCE_MIGRATION.md)。

## 项目定位

芯造天工把生成式 AI 放进一个需要工程约束、证据和拒绝机制的真实硬件开发场景。

核心链路：

`自然语言需求 → 工程需求契约 → AI Planning-only → 确定性工程校验 → Evidence → Engineering Gate → READY / REVIEW / BLOCKED`

AI 负责理解、规划和解释；确定性工程层负责器件、电源、引脚、BOM、约束、证据和最终 Gate。模型不能直接授权硬件设计结论。

## 当前能力

- 自然语言需求解析与结构化工程需求契约
- 场景、模块、主控、接口和电源识别
- 显式供电电压优先于模板默认值
- 器件、接口、引脚、电源树和部分高风险连接校验
- Evidence / provenance / Engineering Gate
- AI Gateway + Planning-only Schema
- Datasheet PDF 证据中心与人工复核边界
- Wiring / Schematic 确定性生成
- Hardware State / Fail-Closed 演示链路
- Web 工作台、响应式 UI、本地可重复验证

## 关键安全/可信案例

输入：

`24V供电，ESP32主控，蓝牙小车`

v5.4.0 的回归要求：

- `input_voltage = 24.0V`
- 模板默认 12V 不得覆盖明确输入
- 电源树进入 `24V → 5V → 3.3V`
- 24V Evidence 不能伪装为 12V PASS，而应按当前规则进入 REVIEW
- 明确危险的继电器线圈直连 GPIO 应进入 BLOCKED

这些是工程回归结论，不代表真实用户收益。

## 仓库结构

```text
├─ docs/                     # 项目状态、架构、版本历史、证据台账、仓库结构与测试说明
├─ competition/2026-AIC/     # 比赛提交资料索引与边界说明
├─ history/                  # 历史版本说明（v5.3.6、v5.4.0）
├─ releases/                 # 发布记录与 SHA-256 校验值
├─ scripts/check_docs.py     # 文档与本地链接检查脚本
├─ .github/workflows/        # CI 自动运行文档检查
├─ ROADMAP.md                # 产品路线与档案维护计划（总入口）
├─ CHANGELOG.md
├─ CONTRIBUTING.md
├─ SECURITY.md
└─ SOURCE_MIGRATION.md       # 源码与二进制材料的归档状态
```

## 快速开始

本仓库不包含源码与启动脚本。完整交付包 `芯造天工_v5.4.0_GitHub整理版.zip`（SHA-256 见 [SOURCE_MIGRATION.md](SOURCE_MIGRATION.md)）解压后：

- Windows：双击根目录 `一键启动芯造天工.bat`
- macOS / Linux：`./一键启动芯造天工.sh`
- 默认地址：`http://127.0.0.1:8765`
- 完整验证：`./04_开发与测试/02_验证脚本/run_full_validation.sh`

本地交付包的目录说明见 [docs/REPOSITORY_LAYOUT.md](docs/REPOSITORY_LAYOUT.md)。

## 用法

本仓库是项目档案与版本索引，按以下入口阅读：

- [ROADMAP.md](ROADMAP.md)：产品路线与档案维护计划的总入口
- `docs/`：项目状态、架构、版本历史、证据台账、仓库结构与测试说明
- `releases/`：发布记录与 SHA-256 校验值
- [SOURCE_MIGRATION.md](SOURCE_MIGRATION.md)：源码与二进制材料的归档状态
- `competition/2026-AIC/`：比赛提交资料索引与边界说明
- `history/`：历史版本说明

### 文档索引

- [docs/INDEX_BY_TOPIC.md](docs/INDEX_BY_TOPIC.md)：按主题浏览全部档案文档
- [docs/INDEX_BY_DATE.md](docs/INDEX_BY_DATE.md)：按日期浏览版本节点
- [docs/REPOSITORY_STATUS.md](docs/REPOSITORY_STATUS.md)：仓库当前状态与已完成事项
- [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)：项目状态与当前最大短板
- [docs/ROADMAP.md](docs/ROADMAP.md)：产品路线详细版
- [docs/EVIDENCE_LEDGER.md](docs/EVIDENCE_LEDGER.md)：证据台账
- [docs/REPOSITORY_LAYOUT.md](docs/REPOSITORY_LAYOUT.md)：本地交付包与档案目录说明
- [docs/TESTING.md](docs/TESTING.md)：测试与验证说明
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)：开发约定
- [docs/RELEASE_POLICY.md](docs/RELEASE_POLICY.md)：发布规则
- [docs/HISTORY_INDEX.md](docs/HISTORY_INDEX.md)：历史版本索引
- [docs/VERSION_HISTORY_DETAILED.md](docs/VERSION_HISTORY_DETAILED.md)：版本历史详细版
- [docs/COMPETITION_BOUNDARY.md](docs/COMPETITION_BOUNDARY.md)：比赛材料边界说明
- [docs/COMPETITION_SUBMISSION_MAP.md](docs/COMPETITION_SUBMISSION_MAP.md)：比赛提交资料地图
- [docs/REORGANIZATION_REPORT.md](docs/REORGANIZATION_REPORT.md)：v5.4.0 仓库重整理报告
- [docs/USER_EVALUATION_TEMPLATE.md](docs/USER_EVALUATION_TEMPLATE.md)：用户试用评估模板

修改文档后运行本地校验（CI 同样执行）：

```bash
python scripts/check_docs.py
```

## 当前验证口径

以下为本地完整交付包的验证记录（源码未入库）：整理后的 v5.4.0 通过 83/83 单元测试、Competition Release Smoke、Python compileall、JavaScript syntax check 以及完整专项验证；接线文档和 MCU 专项也保留原始回归记录。

这些全部属于工程实现验证。真实用户数量、用户节省时间、企业试点收益等必须有独立原始证据，见 `docs/EVIDENCE_LEDGER.md`。

## 能力边界

当前不宣称：

- 全自动 PCB Layout / 生产文件
- 全品类 SPICE 自动仿真
- 全知识库参数级 Datasheet 自动核验
- 量产级认证
- 已完成企业试点
- 已经取得固定比例的用户效率提升

## 历史版本

当前基线已打 tag `v5.4.0`。更早版本（v5.0.0-fused 到 v5.3.6-final-release）的记录见 `docs/VERSION_HISTORY_DETAILED.md` 与 `releases/`；原始 Git bundle 保存在本地交付包 `05_发布与完整追溯/02_Git完整历史/`，未入库。

v5.4.0 是基于 v5.3.6 历史工程基线做的比赛收口版本，不改写历史 bundle。

## 真实性原则

每一条对外结论都要能够回答：

1. 事实是什么？
2. 证据在哪里？
3. 证据只支持到什么范围？

没有原始证据的数据统一写“待验证”，不拿测试夹具、演示状态或模型输出冒充真实应用成果。

## 贡献

修改前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，安全披露流程见 [SECURITY.md](SECURITY.md)。提交前请运行 `python scripts/check_docs.py` 确认文档与本地链接检查通过；修改 `scripts/` 下的脚本后运行 `python -m unittest discover -s scripts -p "test_*.py"`。

## 许可证

专有许可（All rights reserved），版权归陈嘉豪所有，详见 [LICENSE](LICENSE)。

<!-- repo-stats:start -->
## 仓库数据

[![Stars](https://img.shields.io/github/stars/cgxchen123/xianzao-tiangong?style=flat-square&label=Stars)](https://github.com/cgxchen123/xianzao-tiangong/stargazers) [![Forks](https://img.shields.io/github/forks/cgxchen123/xianzao-tiangong?style=flat-square&label=Forks)](https://github.com/cgxchen123/xianzao-tiangong/forks) [![Watchers](https://img.shields.io/github/watchers/cgxchen123/xianzao-tiangong?style=flat-square&label=Watchers)](https://github.com/cgxchen123/xianzao-tiangong/watchers)

| 指标 | 数量 |
| --- | ---: |
| 收藏（Stars） | 0 |
| 关注（Watchers） | 0 |
| 复刻（Forks） | 0 |
| 最近 14 天浏览（独立访客） | 0（0） |
| 累计浏览 | 0 |
| 最近 14 天克隆（独立克隆） | 122（44） |
| 累计克隆 | 122 |

<sub>数据来自 GitHub Traffic API；最近 14 天由 GitHub 提供，累计值由每日自动记录。最后更新：2027-01-03</sub>
<!-- repo-stats:end -->
