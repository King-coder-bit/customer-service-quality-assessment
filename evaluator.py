import os
import json
import sys
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from load_data import load_auto_replies, load_human_refs
from prompts import SYSTEM_PROMPT, USER_PROMPT

# Fix encoding for Windows
if sys.stdout.encoding and 'utf' not in sys.stdout.encoding.lower():
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

def create_evaluator():
    """Create LLM evaluator chain."""
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        api_key=os.getenv("OPENAI_API_KEY"),
        timeout=60,
        max_retries=3
    )
    return llm

def evaluate_reply(llm, query: str, reply: str) -> dict:
    """Evaluate a single auto-reply using LLM."""
    try:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=USER_PROMPT.format(query=query, reply=reply))
        ]

        response = llm.invoke(messages)
        response_text = response.content.strip()

        # Extract JSON from response
        try:
            scores = json.loads(response_text)
        except json.JSONDecodeError:
            # Try to extract JSON from response if there's extra text
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                scores = json.loads(json_match.group())
            else:
                raise ValueError(f"Could not parse JSON from response: {response_text}")

        return scores

    except Exception as e:
        print(f"Error evaluating reply: {e}")
        return None

def run_evaluation():
    """Run evaluation on all auto-replies."""
    print("Loading data...")
    auto_replies = load_auto_replies()
    human_refs = load_human_refs()

    print(f"Loaded {len(auto_replies)} cases for evaluation")
    print("=" * 80)

    llm = create_evaluator()
    results = []

    for idx, row in auto_replies.iterrows():
        case_id = row['id']
        query = row['user_question']
        reply = row['auto_reply']

        print(f"\n[{case_id}] Evaluating...")
        print(f"Q: {query[:50]}...")

        scores = evaluate_reply(llm, query, reply)

        if scores:
            scores['case_id'] = case_id
            scores['query'] = query
            scores['reply'] = reply
            scores['human_reference'] = human_refs[case_id]['human_reference']
            scores['annotator_notes'] = human_refs[case_id]['annotator_notes']
            results.append(scores)
            print(f"[OK] Overall Score: {scores['overall_score']}")
        else:
            print(f"[FAIL] Evaluation failed for {case_id}")

    return results

def save_results(results: list):
    """Save evaluation results to JSON file."""
    with open('evaluation_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\nSaved {len(results)} results to evaluation_results.json")

if __name__ == '__main__':
    results = run_evaluation()
    if results:
        save_results(results)
        print("\nEvaluation completed!")
    else:
        print("Evaluation failed!")
