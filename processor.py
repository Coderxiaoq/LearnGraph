import json
import pandas as pd
from sentence_transformers import SentenceTransformer, util
import torch

# 加载轻量级语义向量模型
model = SentenceTransformer('all-MiniLM-L6-v2')

def load_data():
    with open('data/raw_triples.json', 'r', encoding='utf-8') as f:
        return json.load(f)


def merge_entities(triples, threshold=0.85):
    """
    自底向上合并相似实体
    """
    # 提取所有唯一的 Subject 和 Object
    all_entities = list(set([t['subject'] for t in triples] + [t['object'] for t in triples]))

    # 向量化
    embeddings = model.encode(all_entities, convert_to_tensor=True)

    # 计算余弦相似度并分组
    clusters = {}
    processed = set()

    for i in range(len(all_entities)):
        if i in processed: continue

        # 寻找相似实体
        cosine_scores = util.cos_sim(embeddings[i], embeddings)[0]
        similar_indices = torch.where(cosine_scores > threshold)[0].tolist()

        # 以第一个出现的实体作为“标准名称”
        canonical_name = all_entities[i]
        for idx in similar_indices:
            clusters[all_entities[idx]] = canonical_name
            processed.add(idx)

    return clusters


def process_triples():
    raw_triples = load_data()
    entity_map = merge_entities(raw_triples)

    processed_triples = []
    for t in raw_triples:
        new_t = {
            "subject": entity_map.get(t['subject'], t['subject']),
            "predicate": t['predicate'].lower().strip(),  # 简单清洗关系
            "object": entity_map.get(t['object'], t['object']),
            "source": t['source']
        }
        # 过滤掉自循环（如 Turing - is - Turing）
        if new_t['subject'] != new_t['object']:
            processed_triples.append(new_t)

    # 转为 DataFrame 进行统计，识别高频关系
    df = pd.DataFrame(processed_triples)

    # 自动归纳本体：看看哪些关系最常出现
    ontology_summary = df.groupby('predicate').size().sort_values(ascending=False)

    print("\n--- 自动归纳的本体关系预览 ---")
    print(ontology_summary.head(10))

    # 保存清洗后的结果
    df.to_csv('data/refined_triples.csv', index=False)
    print(f"\n清洗完成，剩余 {len(df)} 条高质量三元组。")


if __name__ == "__main__":
    process_triples()
