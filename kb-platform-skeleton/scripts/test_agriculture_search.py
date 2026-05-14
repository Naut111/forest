#!/usr/bin/env python3
"""农业知识库检索测试脚本。

用于测试农业知识库的检索功能。

用法:
  python scripts/test_agriculture_search.py
"""

import json
import requests
import sys
from typing import Dict, Any

# KB 平台地址
KB_API = "http://localhost:18080"


def test_search(query: str, topk: int = 5, min_score: float = 0.1, include_quote: bool = True):
    """测试检索功能"""
    print(f"\n{'='*60}")
    print(f"测试查询：{query}")
    print(f"参数：topk={topk}, min_score={min_score}, include_quote={include_quote}")
    print(f"{'='*60}\n")
    
    try:
        response = requests.post(
            f"{KB_API}/api/kb/agriculture:search",
            json={
                "query": query,
                "topk": topk,
                "min_score": min_score,
                "include_quote": include_quote,
                "quote_max_chars": 200,
            },
            timeout=60,
        )
        
        response.raise_for_status()
        result = response.json()
        
        if not result.get("success"):
            print(f"❌ 检索失败：{result.get('error')}")
            return False
        
        total = result.get("total", 0)
        print(f"✅ 检索成功，共 {total} 条结果\n")
        
        items = result.get("items", [])
        for idx, item in enumerate(items, 1):
            print(f"[{idx}] 文档：{item.get('document_name', 'N/A')}")
            print(f"    相似度：{item.get('score', 0):.4f}")
            print(f"    标题：{item.get('title', 'N/A')}")
            
            if item.get('chunk_content'):
                content = item['chunk_content']
                if len(content) > 100:
                    content = content[:100] + "..."
                print(f"    内容：{content}")
            
            print()
        
        return True
        
    except requests.exceptions.Timeout:
        print(f"❌ 请求超时")
        return False
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败：{e}")
        return False
    except Exception as e:
        print(f"❌ 异常：{e}")
        return False


def test_datasets():
    """测试获取数据集信息"""
    print(f"\n{'='*60}")
    print("测试：获取农业知识库信息")
    print(f"{'='*60}\n")
    
    try:
        response = requests.get(
            f"{KB_API}/api/kb/agriculture:datasets",
            timeout=30,
        )
        
        response.raise_for_status()
        result = response.json()
        
        if result.get("success"):
            print("✅ 获取成功\n")
            for dataset in result.get("datasets", []):
                print(f"数据集 ID: {dataset.get('dataset_id')}")
                print(f"命名空间：{dataset.get('kb_namespace')}")
                print(f"名称：{dataset.get('name')}")
                print(f"描述：{dataset.get('description')}")
                print()
            return True
        else:
            print(f"❌ 获取失败")
            return False
            
    except Exception as e:
        print(f"❌ 异常：{e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("农业知识库检索功能测试")
    print("="*60)
    
    # 测试 1: 获取数据集信息
    test_datasets()
    
    # 测试 2: 病虫害防治查询
    test_search(
        query="水稻稻瘟病的防治方法",
        topk=5,
        min_score=0.2,
        include_quote=True
    )
    
    # 测试 3: 气象灾害查询
    test_search(
        query="干旱灾害应对措施",
        topk=3,
        min_score=0.15,
        include_quote=True
    )
    
    # 测试 4: 种植技术查询
    test_search(
        query="小麦播种技术要点",
        topk=5,
        min_score=0.1,
        include_quote=True
    )
    
    # 测试 5: 食品安全查询
    test_search(
        query="农药残留检测标准",
        topk=3,
        min_score=0.1,
        include_quote=True
    )
    
    # 测试 6: 高阈值查询（结果应该较少）
    test_search(
        query="有机肥料使用方法",
        topk=5,
        min_score=0.5,
        include_quote=True
    )
    
    # 测试 7: 低阈值查询（结果应该较多）
    test_search(
        query="农业",
        topk=10,
        min_score=0.05,
        include_quote=False
    )
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60 + "\n")


def interactive_mode():
    """交互模式"""
    print("\n" + "="*60)
    print("农业知识库检索 - 交互模式")
    print("输入 'quit' 或 'exit' 退出")
    print("="*60 + "\n")
    
    while True:
        query = input("请输入查询：").strip()
        
        if query.lower() in ['quit', 'exit']:
            print("退出")
            break
        
        if not query:
            continue
        
        test_search(
            query=query,
            topk=5,
            min_score=0.1,
            include_quote=True
        )


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    elif len(sys.argv) > 1 and sys.argv[1] == "--single":
        # 单次查询模式
        if len(sys.argv) < 3:
            print("用法：python test_agriculture_search.py --single <查询语句>")
            sys.exit(1)
        query = " ".join(sys.argv[2:])
        test_search(query=query)
    else:
        # 运行所有测试
        run_all_tests()
