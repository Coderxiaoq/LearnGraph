import wikipediaapi
import json
import os
from tqdm import tqdm


def setup_wikipedia():
    # 建议在 User-Agent 中注明你的身份，这是维基百科的合规要求
    return wikipediaapi.Wikipedia(
        user_agent="TuringKGProject/1.0 (3137115525@qq.com)",
        language='en'
    )


def get_relevant_pages(start_page_name, limit=100):
    wiki = setup_wikipedia()
    start_page = wiki.page(start_page_name)

    if not start_page.exists():
        print("起始页面不存在！")
        return []

    # 1. 获取所有链接
    links = start_page.links
    print(f"找到 {len(links)} 个关联链接，正在筛选...")

    # 2. 简单相关性筛选逻辑：
    # 我们优先选择那些标题中包含关键词，或者在 Wikipedia 分类中与图灵相关的页面
    pages_to_fetch = [start_page_name]
    candidate_links = list(links.keys())

    # 这里可以加入更复杂的逻辑，现在我们先取前 limit 个作为演示
    # 进阶建议：可以根据链接出现的频率或共同类别进行排序
    pages_to_fetch.extend(candidate_links[:limit - 1])

    return pages_to_fetch


def scrape_and_save(page_list):
    wiki = setup_wikipedia()
    if not os.path.exists('data'):
        os.makedirs('data')

    corpus = []
    for title in tqdm(page_list, desc="爬取进度"):
        page = wiki.page(title)
        if page.exists():
            corpus.append({
                "title": page.title,
                "url": page.fullurl,
                "content": page.summary,  # 建议先爬 Summary 验证逻辑，后续可扩充至全文本
                "categories": list(page.categories.keys())
            })

    with open('data/raw_docs.json', 'w', encoding='utf-8') as f:
        json.dump(corpus, f, ensure_ascii=False, indent=4)

    print(f"成功保存 {len(corpus)} 篇文章到 data/raw_docs.json")


if __name__ == "__main__":
    pages = get_relevant_pages("Alan Turing", limit=100)
    scrape_and_save(pages)
