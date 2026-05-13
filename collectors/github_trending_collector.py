#!/usr/bin/env python3
"""
GitHub Trending 采集器
采集GitHub热门仓库，过滤AI/LLM相关内容
"""

import json
import time
import requests
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import logging
from bs4 import BeautifulSoup

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class GitHubTrendingCollector:
    """GitHub Trending采集器"""
    
    TRENDING_URL = "https://github.com/trending"
    
    # AI相关关键词
    AI_KEYWORDS = [
        'ai', 'llm', 'agent', 'gpt', 'claude', 'model', 'transformer',
        'neural', 'deep learning', 'machine learning', 'artificial intelligence',
        'large language model', 'openai', 'anthropic', 'google ai', 'meta ai',
        'llama', 'mistral', 'gemini', 'copilot', 'chatbot'
    ]
    
    # 编程语言过滤
    PROGRAMMING_LANGUAGES = [
        'python', 'javascript', 'typescript', 'rust', 'go', 'java', 'c++',
        'c#', 'swift', 'kotlin', 'ruby', 'php', 'scala', 'r', 'julia'
    ]
    
    def __init__(self, language: Optional[str] = None, since: str = 'daily'):
        """
        初始化采集器
        
        Args:
            language: 编程语言过滤
            since: 时间范围 (daily, weekly, monthly)
        """
        self.language = language
        self.since = since
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
    
    def fetch_trending_page(self) -> Optional[str]:
        """获取GitHub Trending页面"""
        params = {'since': self.since}
        if self.language:
            params['spoken_language_code'] = ''
        
        try:
            response = self.session.get(self.TRENDING_URL, params=params, timeout=15)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"获取GitHub Trending页面失败: {e}")
            return None
    
    def parse_trending_page(self, html: str) -> List[Dict[str, Any]]:
        """解析GitHub Trending页面"""
        soup = BeautifulSoup(html, 'lxml')
        repositories = []
        
        # 查找仓库列表
        repo_list = soup.select('article.Box-row')
        
        for repo in repo_list:
            try:
                # 提取仓库名称
                name_element = repo.select_one('h2 a')
                if not name_element:
                    continue
                
                name = name_element.get('href', '').strip('/')
                if not name:
                    continue
                
                # 提取描述
                desc_element = repo.select_one('p')
                description = desc_element.get_text(strip=True) if desc_element else ''
                
                # 提取编程语言
                lang_element = repo.select_one('[itemprop="programmingLanguage"]')
                language = lang_element.get_text(strip=True) if lang_element else ''
                
                # 提取星标数
                stars_element = repo.select_one('a[href*="/stargazers"]')
                stars = 0
                if stars_element:
                    stars_text = stars_element.get_text(strip=True).replace(',', '')
                    if stars_text.isdigit():
                        stars = int(stars_text)
                
                # 提取Fork数
                forks_element = repo.select_one('a[href*="/forks"]')
                forks = 0
                if forks_element:
                    forks_text = forks_element.get_text(strip=True).replace(',', '')
                    if forks_text.isdigit():
                        forks = int(forks_text)
                
                # 提取今日星标数
                today_stars_element = repo.select_one('span.d-inline-block.float-sm-right')
                today_stars = 0
                if today_stars_element:
                    today_stars_text = today_stars_element.get_text(strip=True)
                    # 提取数字部分
                    import re
                    numbers = re.findall(r'\d+', today_stars_text)
                    if numbers:
                        today_stars = int(numbers[0])
                
                repository = {
                    'name': name,
                    'description': description,
                    'language': language,
                    'stars': stars,
                    'forks': forks,
                    'today_stars': today_stars,
                    'url': f"https://github.com/{name}"
                }
                
                repositories.append(repository)
                
            except Exception as e:
                logger.warning(f"解析仓库信息失败: {e}")
                continue
        
        return repositories
    
    def is_ai_related(self, repo: Dict[str, Any]) -> bool:
        """检查仓库是否AI相关"""
        name = repo.get('name', '').lower()
        description = repo.get('description', '').lower()
        
        # 检查名称和描述中是否包含AI关键词
        text = f"{name} {description}"
        return any(keyword in text for keyword in self.AI_KEYWORDS)
    
    def filter_repos(self, repos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """过滤仓库"""
        filtered = []
        
        for repo in repos:
            # 语言过滤
            if self.language and repo.get('language', '').lower() != self.language.lower():
                continue
            
            # AI相关性过滤
            if not self.is_ai_related(repo):
                continue
            
            # 质量过滤
            if repo.get('stars', 0) < 100 and repo.get('today_stars', 0) < 50:
                continue
            
            filtered.append(repo)
        
        return filtered
    
    def format_repo(self, repo: Dict[str, Any]) -> Dict[str, Any]:
        """格式化仓库数据"""
        return {
            'source': 'github-trending',
            'source_id': repo.get('name'),
            'title': repo.get('name'),
            'url': repo.get('url'),
            'description': repo.get('description'),
            'collected_at': datetime.now(timezone.utc).isoformat(),
            'metadata': {
                'language': repo.get('language'),
                'stars': repo.get('stars', 0),
                'forks': repo.get('forks', 0),
                'today_stars': repo.get('today_stars', 0)
            }
        }
    
    def collect(self) -> List[Dict[str, Any]]:
        """执行采集"""
        logger.info("开始采集GitHub Trending")
        
        # 获取页面
        html = self.fetch_trending_page()
        if not html:
            logger.error("获取页面失败")
            return []
        
        # 解析页面
        repos = self.parse_trending_page(html)
        logger.info(f"解析到 {len(repos)} 个仓库")
        
        # 过滤仓库
        filtered_repos = self.filter_repos(repos)
        logger.info(f"过滤后剩余 {len(filtered_repos)} 个AI相关仓库")
        
        # 格式化数据
        formatted_repos = [self.format_repo(repo) for repo in filtered_repos]
        
        return formatted_repos
    
    def save_to_file(self, repos: List[Dict[str, Any]], filename: str):
        """保存到文件"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(repos, f, indent=2, ensure_ascii=False)
        logger.info(f"数据已保存到 {filename}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='GitHub Trending AI相关仓库采集器')
    parser.add_argument('--date', type=str, default=datetime.now().strftime('%Y-%m-%d'),
                       help='采集日期 (YYYY-MM-DD)')
    parser.add_argument('--language', type=str, default=None,
                       help='编程语言过滤')
    parser.add_argument('--since', type=str, default='daily',
                       choices=['daily', 'weekly', 'monthly'],
                       help='时间范围')
    parser.add_argument('--output-dir', type=str, default='knowledge/raw',
                       help='输出目录')
    
    args = parser.parse_args()
    
    # 创建采集器
    collector = GitHubTrendingCollector(
        language=args.language,
        since=args.since
    )
    
    # 执行采集
    repos = collector.collect()
    
    # 保存结果
    if repos:
        filename = f"{args.output_dir}/github-trending-{args.date}.json"
        collector.save_to_file(repos, filename)
        logger.info(f"采集完成，共 {len(repos)} 个AI相关仓库")
    else:
        logger.warning("未采集到AI相关仓库")

if __name__ == '__main__':
    main()