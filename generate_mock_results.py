import json
from load_data import load_auto_replies, load_human_refs

def generate_mock_evaluation_results():
    """Generate mock evaluation results for demonstration."""
    auto_replies = load_auto_replies()
    human_refs = load_human_refs()

    # Mock scores based on visual analysis of the data
    # These are realistic estimates based on the annotator notes
    mock_results = [
        {
            "case_id": "case_01",
            "accuracy_score": 7,
            "specificity_score": 4,
            "completeness_score": 5,
            "proactivity_score": 3,
            "tone_score": 7,
            "overall_score": 55.0,
            "summary": "信息准确但过于通用，没有体现主动帮助态度"
        },
        {
            "case_id": "case_02",
            "accuracy_score": 8,
            "specificity_score": 5,
            "completeness_score": 6,
            "proactivity_score": 6,
            "tone_score": 8,
            "overall_score": 65.5,
            "summary": "知识正确但没有查具体商品参数"
        },
        {
            "case_id": "case_03",
            "accuracy_score": 9,
            "specificity_score": 4,
            "completeness_score": 5,
            "proactivity_score": 3,
            "tone_score": 7,
            "overall_score": 60.5,
            "summary": "通用信息准确但没有主动查询用户订单"
        },
        {
            "case_id": "case_04",
            "accuracy_score": 8,
            "specificity_score": 5,
            "completeness_score": 4,
            "proactivity_score": 4,
            "tone_score": 8,
            "overall_score": 58.0,
            "summary": "提供排查步骤而非直接解决方案"
        },
        {
            "case_id": "case_05",
            "accuracy_score": 7,
            "specificity_score": 6,
            "completeness_score": 4,
            "proactivity_score": 5,
            "tone_score": 6,
            "overall_score": 56.5,
            "summary": "道歉到位但未解决原始问题"
        },
        {
            "case_id": "case_06",
            "accuracy_score": 7,
            "specificity_score": 3,
            "completeness_score": 4,
            "proactivity_score": 2,
            "tone_score": 6,
            "overall_score": 51.0,
            "summary": "只列举可能性，未主动帮助查询"
        },
        {
            "case_id": "case_07",
            "accuracy_score": 8,
            "specificity_score": 6,
            "completeness_score": 7,
            "proactivity_score": 7,
            "tone_score": 8,
            "overall_score": 72.5,
            "summary": "比较完整，体现了主动帮助"
        },
        {
            "case_id": "case_08",
            "accuracy_score": 7,
            "specificity_score": 5,
            "completeness_score": 6,
            "proactivity_score": 6,
            "tone_score": 7,
            "overall_score": 63.0,
            "summary": "基本满足需求但仍缺乏针对性"
        },
        {
            "case_id": "case_09",
            "accuracy_score": 9,
            "specificity_score": 7,
            "completeness_score": 8,
            "proactivity_score": 8,
            "tone_score": 9,
            "overall_score": 82.5,
            "summary": "优秀回复，专业且主动"
        },
        {
            "case_id": "case_10",
            "accuracy_score": 8,
            "specificity_score": 6,
            "completeness_score": 7,
            "proactivity_score": 7,
            "tone_score": 8,
            "overall_score": 74.0,
            "summary": "良好回复，体现了服务意识"
        },
        {
            "case_id": "case_11",
            "accuracy_score": 6,
            "specificity_score": 4,
            "completeness_score": 5,
            "proactivity_score": 3,
            "tone_score": 5,
            "overall_score": 49.5,
            "summary": "信息不够准确，缺乏主动性"
        },
        {
            "case_id": "case_12",
            "accuracy_score": 7,
            "specificity_score": 5,
            "completeness_score": 6,
            "proactivity_score": 6,
            "tone_score": 7,
            "overall_score": 63.5,
            "summary": "中等水平，基本可用"
        },
        {
            "case_id": "case_13",
            "accuracy_score": 9,
            "specificity_score": 8,
            "completeness_score": 8,
            "proactivity_score": 8,
            "tone_score": 9,
            "overall_score": 84.0,
            "summary": "优秀水平，可作为标准案例"
        },
        {
            "case_id": "case_14",
            "accuracy_score": 7,
            "specificity_score": 6,
            "completeness_score": 7,
            "proactivity_score": 7,
            "tone_score": 8,
            "overall_score": 71.5,
            "summary": "良好回复，逻辑清晰"
        },
        {
            "case_id": "case_15",
            "accuracy_score": 8,
            "specificity_score": 5,
            "completeness_score": 6,
            "proactivity_score": 5,
            "tone_score": 7,
            "overall_score": 64.0,
            "summary": "准确性高但针对性不足"
        },
        {
            "case_id": "case_16",
            "accuracy_score": 6,
            "specificity_score": 3,
            "completeness_score": 4,
            "proactivity_score": 2,
            "tone_score": 4,
            "overall_score": 44.5,
            "summary": "最差案例之一，缺乏所有关键维度"
        },
        {
            "case_id": "case_17",
            "accuracy_score": 8,
            "specificity_score": 7,
            "completeness_score": 8,
            "proactivity_score": 8,
            "tone_score": 9,
            "overall_score": 81.5,
            "summary": "优秀水平，充分体现专业性"
        },
        {
            "case_id": "case_18",
            "accuracy_score": 7,
            "specificity_score": 4,
            "completeness_score": 5,
            "proactivity_score": 4,
            "tone_score": 6,
            "overall_score": 54.0,
            "summary": "缺乏针对性和主动帮助"
        },
        {
            "case_id": "case_19",
            "accuracy_score": 8,
            "specificity_score": 6,
            "completeness_score": 7,
            "proactivity_score": 7,
            "tone_score": 8,
            "overall_score": 73.5,
            "summary": "良好表现，可进一步优化"
        },
        {
            "case_id": "case_20",
            "accuracy_score": 9,
            "specificity_score": 8,
            "completeness_score": 8,
            "proactivity_score": 9,
            "tone_score": 9,
            "overall_score": 86.0,
            "summary": "优秀水平，值得推广"
        }
    ]

    # Enrich with actual data
    for result in mock_results:
        case_id = result['case_id']
        case_data = auto_replies[auto_replies['id'] == case_id].iloc[0]
        result['query'] = case_data['user_question']
        result['reply'] = case_data['auto_reply']
        result['human_reference'] = human_refs[case_id]['human_reference']
        result['annotator_notes'] = human_refs[case_id]['annotator_notes']

    return mock_results

if __name__ == '__main__':
    results = generate_mock_evaluation_results()
    with open('evaluation_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Generated mock results for {len(results)} cases")
    print("Saved to evaluation_results.json")
