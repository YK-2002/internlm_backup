import json
from collections import Counter, defaultdict
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif']=['SimHei'] #用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False #用来正常显示负号

# 从opt_processor.py获取的类别映射
category_to_option = {
    'quant-ph': 'A',
    'physics.chem-ph': 'B', 
    'physics.atom-ph': 'C',
    'cond-mat.soft': 'D',
    'cs.RO': 'E',
    'cs.CL': 'F',
    'cs.SE': 'G',
    'cs.IR': 'H',
    'hep-th': 'I',
    'hep-ph': 'J',
    'physics.optics': 'K',
    'cs.AI': 'L',
    'cs.CV': 'M',
    'nucl-th': 'N',
    'astro-ph': 'O',
    'math.PR': 'P',
    'cs.OS': 'Q',
    'eess.SP': 'R',
    'math.OC': 'S',
    'math.DS': 'T',
    'math.DG': 'U',
    'math.MP': 'V',
    'cs.MM': 'W',
    'stat.ME': 'X',
    'math.CO': 'Y',
    'cs.NE': 'Z'
}

print("🔍 分析原始ArXiv数据分布...")
print("=" * 60)

raw_categories = []
total_papers = 0
valid_papers = 0
multi_category_papers = 0
missing_category_papers = 0

# 统计各种情况
category_stats = defaultdict(int)

with open('F:/Project/Interstudio/go/arxiv-metadata-oai-snapshot-26categories-drop-multi.jsonl', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i % 10000 == 0:
            print(f"处理进度: {i:,} 行...")
        
        try:
            paper = json.loads(line)
            total_papers += 1
            
            categories = paper.get('categories', '').split()
            
            # 找到目标类别
            target_categories = [cat for cat in categories if cat in category_to_option]
            
            if not target_categories:
                missing_category_papers += 1
                continue
            
            if len(target_categories) > 1:
                multi_category_papers += 1
            
            # 取第一个匹配的类别
            target_category = target_categories[0]
            raw_categories.append(target_category)
            category_stats[target_category] += 1
            valid_papers += 1
            
        except json.JSONDecodeError:
            continue

print(f"\n📊 原始数据统计:")
print(f"总论文数: {total_papers:,}")
print(f"有效论文数: {valid_papers:,}")
print(f"缺少目标类别的论文: {missing_category_papers:,}")
print(f"多类别论文: {multi_category_papers:,}")

# 按字母顺序显示分布
print(f"\n📋 原始数据类别分布 (A-Z):")
print("-" * 50)
total_target = 0
for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    for cat, opt in category_to_option.items():
        if opt == letter:
            count = category_stats[cat]
            total_target += count
            print(f"{letter}: {cat:<20} - {count:>6,} 篇")
            break

print(f"\n目标类别总计: {total_target:,} 篇")

# 创建可视化
categories_sorted = []
counts_sorted = []
letters_sorted = []

for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    for cat, opt in category_to_option.items():
        if opt == letter:
            categories_sorted.append(cat)
            counts_sorted.append(category_stats[cat])
            letters_sorted.append(letter)
            break

# 绘制分布图
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12))

# 1. 原始分布
bars1 = ax1.bar(letters_sorted, counts_sorted, color='lightcoral', alpha=0.7)
ax1.set_title('原始ArXiv数据类别分布 (A-Z)', fontsize=16, fontweight='bold')
ax1.set_xlabel('类别字母')
ax1.set_ylabel('论文数量')
ax1.grid(True, alpha=0.3)

# 在柱子上显示数值
for i, bar in enumerate(bars1):
    height = bar.get_height()
    if height > 0:
        ax1.text(bar.get_x() + bar.get_width()/2., height + max(counts_sorted)*0.01,
                f'{int(height):,}', ha='center', va='bottom', fontsize=8, rotation=45)

# 2. 对数尺度显示
ax2.bar(letters_sorted, counts_sorted, color='lightblue', alpha=0.7)
ax2.set_yscale('log')
ax2.set_title('原始数据分布 (对数尺度)', fontsize=16, fontweight='bold')
ax2.set_xlabel('类别字母')
ax2.set_ylabel('论文数量 (对数尺度)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# 分析不平衡程度
max_count = max(counts_sorted)
min_count = min([c for c in counts_sorted if c > 0])
print(f"\n⚖️  数据不平衡分析:")
print(f"最多的类别: {max_count:,} 篇")
print(f"最少的类别: {min_count:,} 篇")
print(f"最大/最小比例: {max_count/min_count:.1f}:1")

# 计算需要多少样本才能平衡
target_per_category = 400
print(f"\n🎯 平衡化分析 (目标每类{target_per_category}样本):")
sufficient_categories = sum(1 for c in counts_sorted if c >= target_per_category)
print(f"样本充足的类别: {sufficient_categories}/26")
print(f"需要数据增强的类别: {26 - sufficient_categories}/26")