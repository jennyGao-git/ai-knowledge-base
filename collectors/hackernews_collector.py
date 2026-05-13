#!/usr/bin/env python3
"""
Hacker News Top Stories 采集器
采集Hacker News热门文章，过滤AI/LLM相关内容
"""

import json
import time
import requests
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class HackerNewsCollector:
    """Hacker News采集器"""
    
    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    
    # AI相关关键词
    AI_KEYWORDS = [
        'ai', 'llm', 'agent', 'gpt', 'claude', 'model', 'transformer',
        'neural', 'deep learning', 'machine learning', 'artificial intelligence',
        'large language model', 'openai', 'anthropic', 'google ai', 'meta ai',
        'llama', 'mistral', 'gemini', 'copilot', 'chatbot'
    ]
    
    def __init__(self, max_stories: int = 100):
        """
        初始化采集器
        
        Args:
            max_stories: 最大采集故事数量
        """
        self.max_stories = max_stories
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'AI-Knowledge-Base/1.0'
        })
    
    def get_top_story_ids(self) -> List[int]:
        """获取Top Stories ID列表"""
        url = f"{self.BASE_URL}/topstories.json"
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            story_ids = response.json()
            return story_ids[:self.max_stories]
        except requests.RequestException as e:
            logger.error(f"获取Top Stories ID失败: {e}")
            return []
    
    def get_story_details(self, story_id: int) -> Optional[Dict[str, Any]]:
        """获取故事详情"""
        url = f"{self.BASE_URL}/item/{story_id}.json"
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"获取故事详情失败 (ID: {story_id}): {e}")
            return None
    
    def is_ai_related(self, title: str) -> bool:
        """检查标题是否包含AI相关关键词"""
        title_lower = title.lower()
        return any(keyword in title_lower for keyword in self.AI_KEYWORDS)
    
    def is_recent(self, timestamp: int, hours: int = 24) -> bool:
        """检查是否是最近N小时内的故事"""
        story_time = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        now = datetime.now(timezone.utc)
        time_diff = now - story_time
        return time_diff.total_seconds() < hours * 3600
    
    def filter_stories(self, stories: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """过滤故事"""
        filtered = []
        for story in stories:
            if not story:
                continue
            
            title = story.get('title', '')
            score = story.get('score', 0)
            time = story.get('time', 0)
            
            # 应用过滤条件
            if (self.is_ai_related(title) and 
                score > 10 and 
                self.is_recent(time)):
                filtered.append(story)
        
        return filtered
    
    def format_story(self, story: Dict[str, Any]) -> Dict[str, Any]:
        """格式化故事数据"""
        return {
            'source': 'hackernews',
            'source_id': str(story.get('id')),
            'title': story.get('title'),
            'url': story.get('url', f"https://news.ycombinator.com/item?id={story.get('id')}"),
            'description': f"HN Score: {story.get('score', 0)}, Comments: {story.get('descendants', 0)}",
            'collected_at': datetime.now(timezone.utc).isoformat(),
            'metadata': {
                'score': story.get('score', 0),
                'comments': story.get('descendants', 0),
                'author': story.get('by'),
                'time': story.get('time'),
                'type': story.get('type')
            }
        }
    
    def collect(self) -> List[Dict[str, Any]]:
        """执行采集"""
        logger.info("开始采集Hacker News Top Stories")
        
        # 获取故事ID
        story_ids = self.get_top_story_ids()
        if not story_ids:
            logger.error("未获取到故事ID")
            return []
        
        logger.info(f"获取到 {len(story_ids)} 个故事ID")
        
        # 获取故事详情
        stories = []
        for i, story_id in enumerate(story_ids):
            if i % 10 == 0:
                logger.info(f"正在获取故事详情: {i+1}/{len(story_ids)}")
            
            story = self.get_story_details(story_id)
            if story:
                stories.append(story)
            
            # 避免API限流
            time.sleep(0.1)
        
        logger.info(f"获取到 {len(stories)} 个故事详情")
        
        # 过滤故事
        filtered_stories = self.filter_stories(stories)
        logger.info(f"过滤后剩余 {len(filtered_stories)} 个AI相关故事")
        
        # 格式化数据
        formatted_stories = [self.format_story(story) for story in filtered_stories]
        
        return formatted_stories
    
    def save_to_file(self, stories: List[Dict[str, Any]], filename: str):
        """保存到文件"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(stories, f, indent=2, ensure_ascii=False)
        logger.info(f"数据已保存到 {filename}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Hacker News AI相关文章采集器')
    parser.add_argument('--date', type=str, default=datetime.now().strftime('%Y-%m-%d'),
                       help='采集日期 (YYYY-MM-DD)')
    parser.add_argument('--max-stories', type=int, default=100,
                       help='最大采集故事数量')
    parser.add_argument('--output-dir', type=str, default='knowledge/raw',
                       help='输出目录')
    
    args = parser.parse_args()
    
    # 创建采集器
    collector = HackerNewsCollector(max_stories=args.max_stories)
    
    # 执行采集
    stories = collector.collect()
    
    # 保存结果
    if stories:
        filename = f"{args.output_dir}/hackernews-top-{args.date}.json"
        collector.save_to_file(stories, filename)
        logger.info(f"采集完成，共 {len(stories)} 条AI相关文章")
    else:
        logger.warning("未采集到AI相关文章")

if __name__ == '__main__':
    main()