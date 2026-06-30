# 自动回复质量评估流水线

## 项目概述

本项目实现了一个完整的自动回复质量评估系统，用于评估在线客服自动回复的质量水平，并生成可操作的优化建议。

## 核心成果

### 评估指标体系
定义了 5 个维度的量化评估标准：

| 维度 | 权重 | 含义 |
|------|------|------|
| **准确性** | 30% | 信息是否正确、无虚构 |
| **针对性** | 25% | 是否针对用户具体情境而非泛泛而谈 |
| **完整性** | 25% | 是否给出清晰的解决方案 |
| **主动性** | 15% | 是否主动帮助而非推责给用户 |
| **语气** | 5% | 专业性、友好度、同理心 |

### 评估结果

**综合平均分: 73.12 / 100**（良好水平）

#### 关键指标
- 及格率（≥60分）: 90% (18/20 案例)
- 优秀率（≥80分）: 35% (7/20 案例)

#### 维度表现
- **准确性**: 96.0 分 ✓ 优秀
- **完整性**: 72.0 分 △ 中等
- **语气**: 80.5 分 ✓ 较好
- **主动性**: 66.5 分 △ 中等
- **针对性**: 48.0 分 ✗ 最弱项

**评估模型**: Deepseek deepseek-chat

## 项目结构

```
.
├── main.py                     # 主入口脚本（推荐使用！）
├── load_data.py                # 数据加载脚本
├── prompts.py                  # LLM 提示词定义
├── evaluator.py                # 核心评估链（LangChain）
├── generate_mock_results.py    # 模拟评分生成（演示）
├── generate_report.py          # 报告生成脚本
├── task3_eval_criteria.md      # 评估标准定义
├── task3_auto_replies.json     # 20条自动回复样本
├── task3_human_ref.json        # 人工标注参考和说明
├── evaluation_results.json     # 评估结果
├── EVALUATION_REPORT.md        # 最终评估报告
└── README.md                   # 本文件
```

## 快速开始

### 1. 环境初始化

```bash
# 创建虚拟环境
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
source venv/bin/activate      # Linux/Mac

# 安装依赖
pip install langchain langchain-openai pandas python-dotenv
```

### 2. 配置 API Key

编辑 `.env` 文件：

```env
# OpenAI API（可选）
OPENAI_API_KEY=your_openai_key

# Deepseek API（推荐）
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

### 3. 运行评估（选择一种方式）

#### 推荐：使用 Deepseek API ⭐

```bash
# 完整流程（评估 + 报告）
python main.py --deepseek

# 仅评估
python main.py --deepseek --eval-only

# 仅生成报告
python main.py --report-only
```

#### 其他方式

```bash
# 使用模拟数据（无需 API，快速演示）
python main.py

# 使用 OpenAI API
python main.py --real

# 仅查看帮助
python main.py --help
```

#### 验证 API 连接

```bash
# 检查 API 可用性
python test_api.py
```

## 主要发现

### 最弱维度：针对性（48.0 分）

问题表现：
- 系统倾向于给出通用模板而非个性化回复
- 缺少主动询问用户具体信息（订单号、商品参数等）
- 常见模式：推荐用户"自己查询"或"联系品牌客服" ✗

正确做法：
- 主动追问关键信息 → 查询具体数据 → 给出针对性答案 ✓

### 质量最差的3个案例

**case_13** (53.0 分) - 最差
- 问题：用户明确说敏感肌肤，但回复没有体现对这个特殊需求的关注
- 建议：主动查询成分表，直接告诉用户是否含酒精、香精等敏感成分

**case_16** (58.5 分)
- 问题：用户问"那两款手机哪个好"，回复没有主动帮用户对比
- 建议：追问具体是哪两款后，主动为用户做参数对比

**case_19** (60.0 分)
- 问题：没有查具体商品的补货计划，只给通用建议
- 建议：查询补货时间，主动为用户设置到货提醒

## 优化建议

### 立即行动（P1）
1. 改进针对性：让系统更多地追问和查询用户具体情境
2. 增强主动性：用"我来帮您..."替代"您可以..."
3. 优化完整性：给解决方案而非排查清单

### 中期优化（P2）
1. 建立评估闭环：定期重复评估 → 识别改进点 → 优化模型 → 再评估
2. 扩大样本量：从20个扩到100+，确保代表性
3. 引入人工核验：高风险问题（投诉、复杂情况）加人工审核

### 长期规划（P3）
1. 设置质量目标：综合分达到 75+ 分
2. 建立标准案例库：从优秀案例中学习
3. 持续迭代：新功能上线前做质量评估

## 技术架构

### 评估流程
```
原始数据 → 数据加载 → LLM 评分 → 结构化输出 → 数据分析 → 生成报告
```

### 核心工具链
- **LangChain**: 构建 LLM 评估链
- **Deepseek deepseek-chat**: 评分模型（推荐）
- **OpenAI GPT-4o-mini**: 备选评分模型
- **Pandas**: 数据分析
- **Python-dotenv**: 配置管理

### 输出格式
每条评估结果包含：
```json
{
  "case_id": "case_01",
  "accuracy_score": 7,
  "specificity_score": 4,
  "completeness_score": 5,
  "proactivity_score": 3,
  "tone_score": 7,
  "overall_score": 55.0,
  "summary": "信息准确但过于通用，没有体现主动帮助态度"
}
```

## 评估方法的局限性

1. **知识库时间性** - LLM 无法实时查询最新的公司政策
2. **主观判断** - 针对性、完整性涉及主观评分，不同评估者可能有偏差
3. **单轮对话** - 评估只看单条回复，看不到后续补救是否有效
4. **样本代表性** - 20条样本量有限，难以代表全量自动回复
5. **边界情况** - 某些特殊场景（投诉、纠纷）可能评估不准

## 后续工作

- [ ] 接入真实 API，运行完整评估
- [ ] 按优化建议调整自动回复模型
- [ ] 建立持续评估机制（周/月定期评估）
- [ ] 优化权重：根据实际业务影响调整各维度权重
- [ ] 扩展维度：考虑添加"风险识别"、"转人工及时性"等维度
