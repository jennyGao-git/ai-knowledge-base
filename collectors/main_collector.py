#!/usr/bin/env python3
"""
主采集脚本
协调所有数据源的采集工作
"""

import sys
import os
import argparse
from datetime import datetime, timezone
import logging

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='AI知识库数据采集主脚本')
    parser.add_argument('--date', type=str, default=datetime.now().strftime('%Y-%m-%d'),
                       help='采集日期 (YYYY-MM-DD)')
    parser.add_argument('--sources', type=str, nargs='+',
                       default=['github', 'hackernews', 'huggingface', 'arxiv'],
                       help='数据源列表')
    parser.add_argument('--output-dir', type=str, default='knowledge/raw',
                       help='输出目录')
    
    args = parser.parse_args()
    
    # 确保输出目录存在
    os.makedirs(args.output_dir, exist_ok=True)
    
    # 记录开始时间
    start_time = datetime.now()
    logger.info(f"开始采集任务，日期: {args.date}")
    
    results = {}
    
    # 采集GitHub Trending
    if 'github' in args.sources:
        try:
            from collectors.github_trending_collector import GitHubTrendingCollector
            collector = GitHubTrendingCollector()
            repos = collector.collect()
            if repos:
                filename = f"{args.output_dir}/github-trending-{args.date}.json"
                collector.save_to_file(repos, filename)
                results['github'] = len(repos)
                logger.info(f"GitHub Trending采集完成: {len(repos)} 个仓库")
            else:
                results['github'] = 0
                logger.warning("GitHub Trending采集完成，无数据")
        except Exception as e:
            logger.error(f"GitHub Trending采集失败: {e}")
            results['github'] = -1
    
    # 采集Hacker News
    if 'hackernews' in args.sources:
        try:
            from collectors.hackernews_collector import HackerNewsCollector
            collector = HackerNewsCollector()
            stories = collector.collect()
            if stories:
                filename = f"{args.output_dir}/hackernews-top-{args.date}.json"
                collector.save_to_file(stories, filename)
                results['hackernews'] = len(stories)
                logger.info(f"Hacker News采集完成: {len(stories)} 条文章")
            else:
                results['hackernews'] = 0
                logger.warning("Hacker News采集完成，无数据")
        except Exception as e:
            logger.error(f"Hacker News采集失败: {e}")
            results['hackernews'] = -1
    
    # 采集Hugging Face
    if 'huggingface' in args.sources:
        try:
            # 这里需要实现Hugging Face采集器
            # from collectors.huggingface_collector import HuggingFaceCollector
            logger.info("Hugging Face采集器待实现")
            results['huggingface'] = 0
        except Exception as e:
            logger.error(f"Hugging Face采集失败: {e}")
            results['huggingface'] = -1
    
    # 采集arXiv
    if 'arxiv' in args.sources:
        try:
            # 这里需要实现arXiv采集器
            # from collectors.arxiv_collector import ArxivCollector
            logger.info("arXiv采集器待实现")
            results['arxiv'] = 0
        except Exception as e:
            logger.error(f"arXiv采集失败: {e}")
            results['arxiv'] = -1
    
    # 记录结束时间
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    # 输出汇总
    logger.info("=" * 50)
    logger.info("采集任务完成")
    logger.info(f"总耗时: {duration:.2f} 秒")
    logger.info("采集结果:")
    for source, count in results.items():
        status = "成功" if count >= 0 else "失败"
        logger.info(f"  {source}: {count} 条 ({status})")
    logger.info("=" * 50)
    
    # 返回状态码
    if any(count == -1 for count in results.values()):
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())