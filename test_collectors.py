#!/usr/bin/env python3
"""
测试脚本
验证采集器的基本功能
"""

import sys
import os
import json
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_hackernews_collector():
    """测试Hacker News采集器"""
    print("测试Hacker News采集器...")
    
    try:
        from collectors.hackernews_collector import HackerNewsCollector
        
        # 创建采集器
        collector = HackerNewsCollector(max_stories=10)
        
        # 测试获取故事ID
        story_ids = collector.get_top_story_ids()
        print(f"  获取到 {len(story_ids)} 个故事ID")
        
        if story_ids:
            # 测试获取故事详情
            story = collector.get_story_details(story_ids[0])
            if story:
                print(f"  获取到故事详情: {story.get('title', 'N/A')}")
                
                # 测试过滤功能
                is_ai = collector.is_ai_related(story.get('title', ''))
                print(f"  AI相关性检查: {is_ai}")
                
                # 测试格式化功能
                formatted = collector.format_story(story)
                print(f"  格式化数据: {formatted.get('title', 'N/A')}")
                
                return True
        
        return False
        
    except Exception as e:
        print(f"  测试失败: {e}")
        return False

def test_github_trending_collector():
    """测试GitHub Trending采集器"""
    print("测试GitHub Trending采集器...")
    
    try:
        from collectors.github_trending_collector import GitHubTrendingCollector
        
        # 创建采集器
        collector = GitHubTrendingCollector()
        
        # 测试获取页面
        html = collector.fetch_trending_page()
        if html:
            print(f"  获取到页面，长度: {len(html)} 字符")
            
            # 测试解析页面
            repos = collector.parse_trending_page(html)
            print(f"  解析到 {len(repos)} 个仓库")
            
            if repos:
                # 测试过滤功能
                filtered = collector.filter_repos(repos)
                print(f"  过滤后剩余 {len(filtered)} 个AI相关仓库")
                
                # 测试格式化功能
                if filtered:
                    formatted = collector.format_repo(filtered[0])
                    print(f"  格式化数据: {formatted.get('title', 'N/A')}")
                    
                    return True
        
        return False
        
    except Exception as e:
        print(f"  测试失败: {e}")
        return False

def test_main_collector():
    """测试主采集脚本"""
    print("测试主采集脚本...")
    
    try:
        # 检查主脚本是否存在
        if os.path.exists('collectors/main_collector.py'):
            print("  主采集脚本存在")
            return True
        else:
            print("  主采集脚本不存在")
            return False
            
    except Exception as e:
        print(f"  测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("AI知识库采集器测试")
    print("=" * 50)
    
    tests = [
        ("Hacker News采集器", test_hackernews_collector),
        ("GitHub Trending采集器", test_github_trending_collector),
        ("主采集脚本", test_main_collector),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  测试异常: {e}")
            results.append((test_name, False))
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "通过" if result else "失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {len(results)} 个测试, {passed} 个通过, {len(results) - passed} 个失败")
    
    if passed == len(results):
        print("\n所有测试通过!")
        return 0
    else:
        print("\n部分测试失败!")
        return 1

if __name__ == '__main__':
    sys.exit(main())