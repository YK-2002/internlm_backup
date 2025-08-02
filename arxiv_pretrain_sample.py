import json
import random
import argparse
from collections import defaultdict
from tqdm import tqdm

input_path = "./arxiv-metadata-oai-snapshot-26categories-drop-multi.jsonl"
prompt_path = "./pretrain-prompt.txt"
output_path = "./arxiv-metadata-oai-snapshot-pretrain-400_each.jsonl"

categories_list = [
    "quant-ph","physics.chem-ph","physics.atom-ph","cond-mat.soft","cs.RO","cs.CL","cs.SE","cs.IR",
    "hep-th","hep-ph","physics.optics","cs.AI","cs.CV","nucl-th","astro-ph","math.PR","cs.OS",
    "eess.SP","math.OC","math.DS","math.DG","math.MP","cs.MM","stat.ME","math.CO","cs.NE"
]

parser = argparse.ArgumentParser(description="按类别抽样生成预训练数据")
parser.add_argument('-n', type=int, default=500, help='每个类别抽取样本数，默认500')
parser.add_argument('-f', '--full', action='store_true', help='不抽样，全部转换')
parser.add_argument('-p', '--pretrain', action='store_true', help='转换为pretrain格式')
args = parser.parse_args()

# 读取所有模板
with open(prompt_path, 'r', encoding='utf-8') as f:
    prompt_templates = [line.strip() for line in f if line.strip()]

cat_samples = defaultdict(list)
with open(input_path, 'r', encoding='utf-8') as fin:
    for line in tqdm(fin, desc="读取样本"):
        try:
            record = json.loads(line)
            cats = record.get("categories", "").split()
            # 只取第一个类别且在26类中
            if cats and cats[0] in categories_list:
                cat_samples[cats[0]].append(record)
        except Exception:
            continue

final_samples = []
if args.full:
    # 不抽样，全部转换
    for cat in categories_list:
        final_samples.extend(cat_samples[cat])
else:
    # 按类别抽样
    for cat in categories_list:
        samples = cat_samples[cat]
        if len(samples) > args.n:
            chosen = random.sample(samples, args.n)
        else:
            chosen = samples
        final_samples.extend(chosen)

random.shuffle(final_samples)

# 写入新jsonl
with open(output_path, 'w', encoding='utf-8') as fout:
    for rec in tqdm(final_samples, desc="写入输出"):
        if args.pretrain:
            title = rec.get("title", "").replace('\n', ' ')
            authors = rec.get("authors", "").replace('\n', ' ')
            abstract = rec.get("abstract", "").replace('\n', ' ')
            categories = rec.get("categories", "")
            prompt = random.choice(prompt_templates)
            content = prompt.format(title=title, authors=authors, abstract=abstract, categories=categories)
            out_obj = {"messages": [{"role": "assistant", "content": content}]}
            fout.write(json.dumps(out_obj, ensure_ascii=False) + "\n")
        else:
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")

print(f"已完成，输出文件: {output_path}，共{len(final_samples)}条样本") 