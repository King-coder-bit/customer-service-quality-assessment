#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
API 连接检测脚本
验证 OpenAI 和 Deepseek API 的连接状态
"""

import os
import sys
from dotenv import load_dotenv

if sys.stdout.encoding and 'utf' not in sys.stdout.encoding.lower():
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()


def test_openai_api():
    """测试 OpenAI API"""
    print("\n[*] Testing OpenAI API...")
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        print("    [SKIP] OPENAI_API_KEY not found in .env")
        return False

    print(f"    API Key: {api_key[:10]}...")

    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage

        llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=api_key,
            timeout=10,
            max_retries=1
        )

        response = llm.invoke([HumanMessage(content="test")])
        print(f"    [OK] Connection successful")
        return True

    except Exception as e:
        error_type = type(e).__name__
        print(f"    [FAIL] {error_type}: {str(e)[:80]}")
        return False


def test_deepseek_api():
    """测试 Deepseek API"""
    print("\n[*] Testing Deepseek API...")
    api_key = os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL")

    if not api_key or not base_url:
        print("    [SKIP] DEEPSEEK_API_KEY or DEEPSEEK_BASE_URL not found in .env")
        return False

    print(f"    API Key: {api_key[:10]}...")
    print(f"    Base URL: {base_url}")

    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage

        llm = ChatOpenAI(
            model="deepseek-chat",
            api_key=api_key,
            base_url=base_url,
            timeout=10,
            max_retries=1
        )

        response = llm.invoke([HumanMessage(content="test")])
        print(f"    [OK] Connection successful")
        return True

    except Exception as e:
        error_type = type(e).__name__
        print(f"    [FAIL] {error_type}: {str(e)[:80]}")
        return False


def main():
    print("\n" + "=" * 80)
    print("API Connection Test")
    print("=" * 80)

    results = {
        "OpenAI": test_openai_api(),
        "Deepseek": test_deepseek_api(),
    }

    print("\n" + "=" * 80)
    print("Summary")
    print("=" * 80)

    for api_name, status in results.items():
        status_str = "[OK]" if status else "[FAIL/SKIP]"
        print(f"{api_name:15} {status_str}")

    available_apis = [name for name, status in results.items() if status]

    if not available_apis:
        print("\n[WARNING] No API available. Use 'python main.py' for mock mode.")
    else:
        print(f"\n[OK] Available API: {', '.join(available_apis)}")
        if "Deepseek" in available_apis:
            print("     Recommended: python main.py --deepseek")


if __name__ == "__main__":
    main()
