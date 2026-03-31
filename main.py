import spacy
import networkx as nx
import matplotlib.pyplot as plt
from collections import defaultdict
import requests
from bs4 import BeautifulSoup


# --- 第一步：数据采集 ---
# 1. 获取艾伦·图灵的维基百科页面内容
def fetch_wikipedia_content(url):
    print("正在抓取数据...")
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')

    # 提取所有的段落文本
    paragraphs = []
    for p in soup.find_all('p'):
        text = p.get_text().strip()
        if len(text) > 50:  # 过滤掉太短的段落
            paragraphs.append(text)
    return " ".join(paragraphs[:10])  # 只取前10段，防止文本过长


# --- 第二步：信息抽取 ---
# 2. 加载NLP模型
nlp = spacy.load("en_core_web_sm")


# 3. 定义关系提取逻辑（简化版）
# --- 第二步：信息抽取 (改进版) ---
def extract_relationships(text):
    doc = nlp(text)
    relationships = []

    # 定义我们感兴趣的动词
    target_verbs = ['invent', 'create', 'develop', 'work', 'study', 'join', 'award', 'design', 'propose', 'serve']

    for sent in doc.sents:
        for token in sent:
            # 检查是否是目标动词且为核心词
            if token.lemma_.lower() in target_verbs and token.pos_ == 'VERB' and token.dep_ == 'ROOT':
                subject = None
                object = None

                # 1. 寻找主语 (nsubj)
                for child in token.children:
                    if child.dep_ == 'nsubj':
                        # 寻找主语的核心名词（例如 "Alan Turing" 中的 "Turing"）
                        subject = child.text
                        # 如果有复合名词，如 "Alan Turing"，尝试获取完整名称
                        for left_sibling in child.lefts:
                            if left_sibling.dep_ == 'compound':
                                subject = left_sibling.text + " " + child.text
                                break
                        break

                # 2. 寻找宾语
                # 情况A: 直接宾语 (dobj)，例如 "invented the machine"
                for child in token.children:
                    if child.dep_ == 'dobj':
                        object = child.text
                        # 尝试获取更完整的宾语，如 "the Turing machine"
                        for left_sibling in child.lefts:
                            if left_sibling.dep_ in ['det', 'compound']:
                                object = left_sibling.text + " " + object
                        break

                # 情况B: 介词宾语 (pobj)，例如 "worked at Bletchley Park"
                if not object:
                    for child in token.children:
                        if child.dep_ == 'prep':  # 找到介词，如 "at", "for", "in"
                            for grandchild in child.children:
                                if grandchild.dep_ == 'pobj':  # 找到介词的宾语
                                    object = grandchild.text
                                    # 尝试获取完整名称，如 "Bletchley Park"
                                    for left_sibling in grandchild.lefts:
                                        if left_sibling.dep_ == 'compound':
                                            object = left_sibling.text + " " + object
                                            break
                                    break
                            if object: break

                # 3. 实体过滤：只保留主语或宾语是人名(PROPN)或包含"Turing"的关系
                # 我们需要重新查找主语和宾语实体以检查其词性
                subject_entity = None
                object_entity = None
                for ent in doc.ents:
                    if subject and ent.text == subject:
                        subject_entity = ent
                    if object and ent.text == object:
                        object_entity = ent

                # 如果主语或宾语是人名或专有名词，或者包含"Turing"，我们就认为这是一个有效关系
                is_valid = False
                if subject_entity and subject_entity.label_ in ['PERSON', 'ORG', 'GPE']:
                    is_valid = True
                if object_entity and object_entity.label_ in ['PERSON', 'ORG', 'GPE']:
                    is_valid = True
                if (subject and "Turing" in subject) or (object and "Turing" in object):
                    is_valid = True

                if subject and object and is_valid:
                    relationships.append((subject, token.text, object))

    return relationships

# --- 第三步：构建知识图谱 ---
def build_knowledge_graph(relationships):
    G = nx.Graph()

    for subj, rel, obj in relationships:
        # 添加节点
        G.add_node(subj, type='Entity')
        G.add_node(obj, type='Entity')

        # 添加边（关系），权重用来控制连线的粗细
        if G.has_edge(subj, obj):
            G[subj][obj]['weight'] += 1
        else:
            G.add_edge(subj, obj, relation=rel, weight=1)

    return G


# --- 第四步：可视化 ---
def visualize_graph(G):
    plt.figure(figsize=(12, 8))

    # 布局算法
    pos = nx.spring_layout(G, k=0.5, iterations=50)

    # 绘制节点
    node_colors = ['lightblue' if 'Turing' in node else 'lightgreen' for node in G.nodes()]
    nx.draw_networkx_nodes(G, pos, node_size=3000, node_color=node_colors, alpha=0.8)

    # 绘制连线
    edge_colors = 'gray'
    nx.draw_networkx_edges(G, pos, width=2, edge_color=edge_colors, alpha=0.5)

    # 绘制标签
    nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold')

    # 绘制关系标签
    edge_labels = nx.get_edge_attributes(G, 'relation')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=9, font_color='red')

    plt.title("Knowledge Graph: Alan Turing", size=15)
    plt.axis('off')
    plt.show()


# --- 主程序 ---
if __name__ == "__main__":
    # 维基百科链接
    url = "https://en.wikipedia.org/wiki/Alan_Turing"

    # 1. 获取文本
    content = fetch_wikipedia_content(url)

    # 2. 提取关系
    print("正在提取关系...")
    relations = extract_relationships(content)

    print(f"提取到 {len(relations)} 条关系。")

    # 打印前几条关系供检查
    for r in relations[:5]:
        print(f"{r[0]} --({r[1]})--> {r[2]}")

    # 3. 构建图谱
    kg = build_knowledge_graph(relations)

    # 4. 可视化
    visualize_graph(kg)