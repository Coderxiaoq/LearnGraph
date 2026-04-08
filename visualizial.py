import pandas as pd
from pyvis.network import Network
import os

def generate_interactive_graph():
    # 1. 加载数据
    input_file = 'data/refined_triples.csv'
    if not os.path.exists(input_file):
        print(f"错误：找不到文件 {input_file}，请先运行 processor.py")
        return

    df = pd.read_csv(input_file)

    # 2. 初始化网络
    # bgcolor: 背景颜色, font_color: 文字颜色
    net = Network(
        height="800px",
        width="100%",
        bgcolor="#222222",
        font_color="white",
        directed=True,
        select_menu=True, # 开启选择菜单
        filter_menu=True  # 开启过滤器
    )

    # 3. 设置物理引擎参数（让图谱布局更稀疏、美观）
    net.force_atlas_2based(
        gravity=-50,
        central_gravity=0.01,
        spring_length=150,
        spring_strength=0.08,
        damping=0.4
    )

    # 4. 构建节点和边
    # 我们根据节点的度（连接数）来设置大小，这样重要的实体（如 Alan Turing）会更大
    node_weights = {}
    for _, row in df.iterrows():
        s, o = str(row['subject']), str(row['object'])
        node_weights[s] = node_weights.get(s, 0) + 1
        node_weights[o] = node_weights.get(o, 0) + 1

    for _, row in df.iterrows():
        subj = str(row['subject'])
        obj = str(row['object'])
        pred = str(row['predicate'])

        # 添加主体节点
        net.add_node(
            subj,
            label=subj,
            title=f"实体: {subj}",
            size=10 + node_weights.get(subj, 1) * 2, # 动态调整大小
            color="#00f2ff" # 科技青
        )
        # 添加客体节点
        net.add_node(
            obj,
            label=obj,
            title=f"实体: {obj}",
            size=10 + node_weights.get(obj, 1) * 2,
            color="#ffcf00" # 琥珀金
        )
        # 添加关系边
        net.add_edge(subj, obj, label=pred, color="#555555", arrowStrikethrough=False)

    # 5. 生成并打开网页
    # --- 修改这里：手动写入文件以确保编码正确 ---
    output_path = "turing_graph.html"

    # 获取 pyvis 生成的 HTML 字符串
    html_content = net.generate_html()

    # 使用 utf-8 编码手动写入文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"🎉 可视化成功！已强制使用 UTF-8 编码保存。")
    print(f"请在浏览器中打开: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    generate_interactive_graph()
