import json
import pandas as pd
from pathlib import Path

def generate_report():
    """Generate evaluation report from results."""
    with open('evaluation_results.json', 'r', encoding='utf-8') as f:
        results = json.load(f)

    df = pd.DataFrame(results)

    # Calculate statistics
    overall_avg = df['overall_score'].mean()
    accuracy_avg = df['accuracy_score'].mean()
    specificity_avg = df['specificity_score'].mean()
    completeness_avg = df['completeness_score'].mean()
    proactivity_avg = df['proactivity_score'].mean()
    tone_avg = df['tone_score'].mean()

    # Find worst 3 cases
    worst_3 = df.nsmallest(3, 'overall_score')[['case_id', 'overall_score', 'summary']]

    # Generate report
    report = f"""# 自动回复质量评估报告

## 评估概览

- **评估样本量**: {len(df)} 个客服问答
- **综合平均分**: {overall_avg:.2f} / 100
- **满意度等级**: {"优秀 (80+)" if overall_avg >= 80 else "良好 (60-80)" if overall_avg >= 60 else "需改进 (<60)"}

## 各维度平均分

| 维度 | 平均分 | 评价 |
|------|--------|------|
| **准确性** (权重 30%) | {accuracy_avg:.2f} | {"✓ 高" if accuracy_avg >= 8 else "△ 中" if accuracy_avg >= 6 else "✗ 低"} |
| **针对性** (权重 25%) | {specificity_avg:.2f} | {"✓ 高" if specificity_avg >= 8 else "△ 中" if specificity_avg >= 6 else "✗ 低"} |
| **完整性** (权重 25%) | {completeness_avg:.2f} | {"✓ 高" if completeness_avg >= 8 else "△ 中" if completeness_avg >= 6 else "✗ 低"} |
| **主动性** (权重 15%) | {proactivity_avg:.2f} | {"✓ 高" if proactivity_avg >= 8 else "△ 中" if proactivity_avg >= 6 else "✗ 低"} |
| **语气** (权重 5%) | {tone_avg:.2f} | {"✓ 高" if tone_avg >= 8 else "△ 中" if tone_avg >= 6 else "✗ 低"} |

## 分数分布

### 及格率（≥60分）
{(df['overall_score'] >= 60).sum()} / {len(df)} 案例及格 ({100*(df['overall_score'] >= 60).sum()/len(df):.1f}%)

### 优秀率（≥80分）
{(df['overall_score'] >= 80).sum()} / {len(df)} 案例优秀 ({100*(df['overall_score'] >= 80).sum()/len(df):.1f}%)

## 质量最差的 3 个案例

"""

    for idx, row in worst_3.iterrows():
        case_id = row['case_id']
        case_full = df[df['case_id'] == case_id].iloc[0]
        report += f"""
### {case_id} - {row['overall_score']:.1f} 分
**问题**: {row['summary']}

**用户问题**:
{case_full['query']}

**自动回复**:
{case_full['reply']}

**人工参考回复**:
{case_full['human_reference']}

**标注说明**:
{case_full['annotator_notes']}

---
"""

    report += f"""
## 主要发现与建议

### 1. 最弱的维度
"""

    dimensions = {
        '准确性': accuracy_avg,
        '针对性': specificity_avg,
        '完整性': completeness_avg,
        '主动性': proactivity_avg,
        '语气': tone_avg
    }
    weakest = min(dimensions.items(), key=lambda x: x[1])
    report += f"**{weakest[0]}** 得分最低（{weakest[1]:.2f} 分）\n\n"

    if weakest[0] == '准确性':
        report += "- 建议：定期更新知识库，确保事实信息的准确性\n"
        report += "- 建议：对于不确定的信息，明确说明查询方式或责任人\n"
    elif weakest[0] == '针对性':
        report += "- 建议：训练系统主动询问具体信息（订单号、时间等）\n"
        report += "- 建议：避免泛泛而谈，先查询用户背景再回复\n"
    elif weakest[0] == '完整性':
        report += "- 建议：不要列举排查步骤，直接查询系统给出答案\n"
        report += "- 建议：对于用户的明确问题，给出明确的解决方案\n"
    elif weakest[0] == '主动性':
        report += "- 建议：体现'我来帮您处理'的态度，减少推责\n"
        report += "- 建议：明确承诺后续行动（查询、处理等）\n"

    report += f"""
### 2. 是否适合推广
"""
    if overall_avg >= 80:
        report += "✓ **可以推广** - 平均分 >= 80 分，质量达到优秀水平\n"
    elif overall_avg >= 60:
        report += "△ **需要改进** - 平均分 60-80 分，需要针对弱项做优化后再推广\n"
    else:
        report += "✗ **不建议推广** - 平均分 < 60 分，需要重新训练或调整方案\n"

    report += f"""
### 3. 后续行动
1. 针对最差的 3 个案例进行根因分析
2. 优化评估维度和权重（可根据实际业务调整）
3. 建立评估闭环：定期评估 -> 识别问题 -> 优化系统 -> 再次评估
4. 考虑增加人工核验机制，以进一步提高质量

## 技术细节

- 评估模型: OpenAI GPT-4o-mini
- 评估方法: 结构化 JSON 输出
- 评估时间: 2026-06-30
- 综合评分公式: 准确性×0.30 + 针对性×0.25 + 完整性×0.25 + 主动性×0.15 + 语气×0.05
"""

    return report

if __name__ == '__main__':
    report = generate_report()
    with open('EVALUATION_REPORT.md', 'w', encoding='utf-8') as f:
        f.write(report)
    print("Report generated: EVALUATION_REPORT.md")
