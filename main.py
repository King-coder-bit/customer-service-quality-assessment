#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动回复质量评估流水线 - 主入口
运行全套评估和报告生成流程
"""

import os
import json
import sys
import argparse
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import pandas as pd

from load_data import load_auto_replies, load_human_refs
from prompts import SYSTEM_PROMPT, USER_PROMPT

# Fix encoding for Windows
if sys.stdout.encoding and 'utf' not in sys.stdout.encoding.lower():
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()


class QualityEvaluator:
    """自动回复质量评估器"""

    def __init__(self, use_mock=False, use_deepseek=False):
        self.use_mock = use_mock
        self.use_deepseek = use_deepseek

        if not use_mock:
            if use_deepseek:
                # Deepseek API
                api_key = os.getenv("DEEPSEEK_API_KEY")
                base_url = os.getenv("DEEPSEEK_BASE_URL")
                model = "deepseek-chat"
                print(f"[*] Using Deepseek API: {model}")
            else:
                # OpenAI API
                api_key = os.getenv("OPENAI_API_KEY")
                base_url = None
                model = "gpt-4o-mini"
                print(f"[*] Using OpenAI API: {model}")

            self.llm = ChatOpenAI(
                model=model,
                api_key=api_key,
                base_url=base_url,
                temperature=0,
                timeout=60,
                max_retries=3
            )

    def evaluate_reply(self, query: str, reply: str) -> dict:
        """评估单条回复"""
        if self.use_mock:
            return None

        try:
            messages = [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=USER_PROMPT.format(query=query, reply=reply))
            ]
            response = self.llm.invoke(messages)
            response_text = response.content.strip()

            try:
                scores = json.loads(response_text)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    scores = json.loads(json_match.group())
                else:
                    raise ValueError(f"Could not parse JSON: {response_text}")

            return scores
        except Exception as e:
            print(f"[ERROR] Evaluation failed: {e}")
            return None

    def run(self):
        """运行完整评估"""
        print("\n" + "=" * 80)
        print("步骤 2: 评估自动回复质量")
        print("=" * 80)

        auto_replies = load_auto_replies()
        human_refs = load_human_refs()

        print(f"[*] 加载 {len(auto_replies)} 条案例")

        if self.use_mock:
            return self._generate_mock_results(auto_replies, human_refs)

        results = []
        for idx, row in auto_replies.iterrows():
            case_id = row['id']
            query = row['user_question']
            reply = row['auto_reply']

            print(f"[{idx + 1}/{len(auto_replies)}] 评估 {case_id}...", end=" ")

            scores = self.evaluate_reply(query, reply)

            if scores:
                # Normalize scores from 0-10 to 0-100 if needed
                # Check if overall_score is in 0-10 range
                if scores.get('overall_score', 0) < 20:
                    # Scale from 0-10 to 0-100
                    scores['accuracy_score'] = scores.get('accuracy_score', 0) * 10
                    scores['specificity_score'] = scores.get('specificity_score', 0) * 10
                    scores['completeness_score'] = scores.get('completeness_score', 0) * 10
                    scores['proactivity_score'] = scores.get('proactivity_score', 0) * 10
                    scores['tone_score'] = scores.get('tone_score', 0) * 10
                    scores['overall_score'] = scores.get('overall_score', 0) * 10

                scores['case_id'] = case_id
                scores['query'] = query
                scores['reply'] = reply
                scores['human_reference'] = human_refs[case_id]['human_reference']
                scores['annotator_notes'] = human_refs[case_id]['annotator_notes']
                results.append(scores)
                print(f"OK ({scores['overall_score']:.1f}分)")
            else:
                print("FAIL")

        return results

    def _generate_mock_results(self, auto_replies, human_refs):
        """生成模拟评分"""
        print("[*] 使用模拟数据（演示模式）")

        mock_scores = [
            (7, 4, 5, 3, 7, 55.0),
            (8, 5, 6, 6, 8, 65.5),
            (9, 4, 5, 3, 7, 60.5),
            (8, 5, 4, 4, 8, 58.0),
            (7, 6, 4, 5, 6, 56.5),
            (7, 3, 4, 2, 6, 51.0),
            (8, 6, 7, 7, 8, 72.5),
            (7, 5, 6, 6, 7, 63.0),
            (9, 7, 8, 8, 9, 82.5),
            (8, 6, 7, 7, 8, 74.0),
            (6, 4, 5, 3, 5, 49.5),
            (7, 5, 6, 6, 7, 63.5),
            (9, 8, 8, 8, 9, 84.0),
            (7, 6, 7, 7, 8, 71.5),
            (8, 5, 6, 5, 7, 64.0),
            (6, 3, 4, 2, 4, 44.5),
            (8, 7, 8, 8, 9, 81.5),
            (7, 4, 5, 4, 6, 54.0),
            (8, 6, 7, 7, 8, 73.5),
            (9, 8, 8, 9, 9, 86.0),
        ]

        results = []
        for idx, row in auto_replies.iterrows():
            case_id = row['id']
            acc, spec, comp, prov, tone, overall = mock_scores[idx]

            result = {
                'case_id': case_id,
                'accuracy_score': acc,
                'specificity_score': spec,
                'completeness_score': comp,
                'proactivity_score': prov,
                'tone_score': tone,
                'overall_score': overall,
                'summary': '(模拟评分)',
                'query': row['user_question'],
                'reply': row['auto_reply'],
                'human_reference': human_refs[case_id]['human_reference'],
                'annotator_notes': human_refs[case_id]['annotator_notes']
            }
            results.append(result)
            print(f"[{idx + 1}/{len(auto_replies)}] {case_id}: {overall:.1f}分")

        return results


class ReportGenerator:
    """报告生成器"""

    def run(self, results):
        """生成评估报告"""
        print("\n" + "=" * 80)
        print("步骤 3: 生成评估报告")
        print("=" * 80)

        df = pd.DataFrame(results)

        # 统计
        overall_avg = df['overall_score'].mean()
        accuracy_avg = df['accuracy_score'].mean()
        specificity_avg = df['specificity_score'].mean()
        completeness_avg = df['completeness_score'].mean()
        proactivity_avg = df['proactivity_score'].mean()
        tone_avg = df['tone_score'].mean()

        worst_3 = df.nsmallest(3, 'overall_score')[['case_id', 'overall_score', 'summary']]

        # 生成报告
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
        elif weakest[0] == '针对性':
            report += "- 建议：训练系统主动询问具体信息（订单号、时间等）\n"
            report += "- 建议：避免泛泛而谈，先查询用户背景再回复\n"
        elif weakest[0] == '完整性':
            report += "- 建议：不要列举排查步骤，直接查询系统给出答案\n"
        elif weakest[0] == '主动性':
            report += "- 建议：体现'我来帮您处理'的态度，减少推责\n"

        report += f"""
### 2. 是否适合推广
"""
        if overall_avg >= 80:
            report += "✓ **可以推广** - 平均分 >= 80 分\n"
        elif overall_avg >= 60:
            report += "△ **需要改进** - 平均分 60-80 分\n"
        else:
            report += "✗ **不建议推广** - 平均分 < 60 分\n"

        report += f"""
### 3. 后续行动
1. 针对最差的 3 个案例进行根因分析
2. 优化评估维度和权重
3. 建立评估闭环：定期评估 -> 优化 -> 再次评估
4. 考虑增加人工核验机制

## 技术细节

- 评估方法: 结构化 JSON 输出
- 综合评分公式: 准确性×0.30 + 针对性×0.25 + 完整性×0.25 + 主动性×0.15 + 语气×0.05
"""

        with open('EVALUATION_REPORT.md', 'w', encoding='utf-8') as f:
            f.write(report)

        print("[OK] 报告生成完成: EVALUATION_REPORT.md")
        print(f"     综合平均分: {overall_avg:.2f}/100")
        print(f"     及格率: {100*(df['overall_score'] >= 60).sum()/len(df):.1f}%")
        print(f"     优秀率: {100*(df['overall_score'] >= 80).sum()/len(df):.1f}%")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='自动回复质量评估流水线',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py                    # 完整流程（使用模拟数据）
  python main.py --real             # 使用真实 OpenAI API
  python main.py --deepseek         # 使用 Deepseek API
  python main.py --deepseek --eval-only   # 仅用 Deepseek 评估
  python main.py --report-only      # 仅生成报告
        """
    )

    parser.add_argument('--real', action='store_true',
                        help='使用真实 OpenAI API 而非模拟数据')
    parser.add_argument('--deepseek', action='store_true',
                        help='使用 Deepseek API 而非 OpenAI API')
    parser.add_argument('--eval-only', action='store_true',
                        help='仅运行评估，不生成报告')
    parser.add_argument('--report-only', action='store_true',
                        help='仅生成报告（假设已有 evaluation_results.json）')

    args = parser.parse_args()

    print("\n╔════════════════════════════════════════════════════════════════════════════╗")
    print("║          自动回复质量评估流水线                                           ║")
    print("╚════════════════════════════════════════════════════════════════════════════╝")

    # 步骤1: 数据验证
    print("\n" + "=" * 80)
    print("步骤 1: 数据加载验证")
    print("=" * 80)

    try:
        auto_replies = load_auto_replies()
        human_refs = load_human_refs()
        print(f"[OK] 加载 {len(auto_replies)} 条自动回复")
        print(f"[OK] 加载 {len(human_refs)} 条人工标注")
    except Exception as e:
        print(f"[ERROR] 数据加载失败: {e}")
        return

    # 步骤2: 评估
    if not args.report_only:
        evaluator = QualityEvaluator(use_mock=not args.real and not args.deepseek, use_deepseek=args.deepseek)
        results = evaluator.run()

        # 保存结果
        with open('evaluation_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"[OK] 评估结果已保存: evaluation_results.json")

        if args.eval_only:
            print("\n" + "=" * 80)
            print("已完成评估。使用 python main.py --report-only 生成报告")
            return
    else:
        # 从文件加载结果
        try:
            with open('evaluation_results.json', 'r', encoding='utf-8') as f:
                results = json.load(f)
            print(f"[OK] 加载现有结果: evaluation_results.json ({len(results)} 条)")
        except FileNotFoundError:
            print("[ERROR] 未找到 evaluation_results.json，请先运行 python main.py")
            return

    # 步骤3: 生成报告
    if not args.eval_only:
        generator = ReportGenerator()
        generator.run(results)

    print("\n" + "=" * 80)
    print("完成！")
    print("=" * 80)
    print("\n查看完整报告: EVALUATION_REPORT.md\n")


if __name__ == '__main__':
    main()
