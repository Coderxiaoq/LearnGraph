import spacy
import json
from tqdm import tqdm

# 加载英文自然语言模型
nlp = spacy.load("en_core_web_sm")


def extract_triples_classic(text):
    doc = nlp(text)
    triples = []

    for sent in doc.sents:
        subject = ""
        relation = ""
        obj = ""

        for token in sent:
            # 寻找谓语动词 (ROOT)
            if token.pos_ == "VERB" and token.dep_ == "ROOT":
                relation = token.lemma_  # 使用动词原型，如 was -> be

                # 在动词周围寻找主语
                for left in token.lefts:
                    if left.dep_ in ["nsubj", "nsubjpass"]:
                        subject = "".join([w.text + " " for w in left.subtree]).strip()

                # 在动词周围寻找宾语
                for right in token.rights:
                    if right.dep_ in ["attr", "dobj", "pobj"]:
                        obj = "".join([w.text + " " for w in right.subtree]).strip()

        if subject and relation and obj:
            triples.append({
                "subject": subject,
                "predicate": relation,
                "object": obj
            })
    return triples


def main():
    with open('data/raw_docs.json', 'r', encoding='utf-8') as f:
        docs = json.load(f)

    all_results = []
    for doc in tqdm(docs, desc="NLP 抽取中"):
        # 对每篇文章的摘要进行抽取
        triples = extract_triples_classic(doc['content'])
        for t in triples:
            t['source'] = doc['title']
            all_results.append(t)

    with open('data/raw_triples.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=4)

    print(f"抽取完成，共获得 {len(all_results)} 条原始三元组。")


if __name__ == "__main__":
    main()
