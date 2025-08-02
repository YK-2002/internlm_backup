import json
from tqdm import tqdm

input_path = "./arxiv-metadata-oai-snapshot-26categories-drop-multi.jsonl"
output_path = "./arxiv-metadata-oai-snapshot-26categories-drop-multi-sft-ultra.jsonl"

# 类别字母映射
category_map = [
    "quant-ph","physics.chem-ph","physics.atom-ph","cond-mat.soft","cs.RO","cs.CL","cs.SE","cs.IR",
    "hep-th","hep-ph","physics.optics","cs.AI","cs.CV","nucl-th","astro-ph","math.PR","cs.OS",
    "eess.SP","math.OC","math.DS","math.DG","math.MP","cs.MM","stat.ME","math.CO","cs.NE"
]
category_letter = {cat: chr(ord('A')+i) for i,cat in enumerate(category_map)}

# 统计总行数
with open(input_path, "r") as fin:
    total_lines = sum(1 for _ in fin)

with open(input_path, "r") as fin, open(output_path, "w") as fout:
    for line in tqdm(fin, total=total_lines, desc="转换为SFT格式"):
        try:
            record = json.loads(line)
            title = record.get("title", "").replace('\n', ' ').replace('"', "'")
            authors = record.get("authors", "").replace('\n', ' ').replace('"', "'")
            abstract = record.get("abstract", "").replace('\n', ' ').replace('"', "'")
            cat = record.get("categories", "").split()[0] if record.get("categories") else ""
            letter = category_letter.get(cat, "?")
            # 构造SFT格式
            sft_obj = {
                "system": "你是个优秀的论文分类师",
                "conversation": [
                    {
                        "human": f"Based on the title '{title}', authors '{authors}', and abstract '{abstract}', please determine the scientific category of this paper.\n\nA. quant-ph\nB. physics.chem-ph\nC. physics.atom-ph\nD. cond-mat.soft\nE. cs.RO\nF. cs.CL\nG. cs.SE\nH. cs.IR\nI. hep-th\nJ. hep-ph\nK. physics.optics\nL. cs.AI\nM. cs.CV\nN. nucl-th\nO. astro-ph\nP. math.PR\nQ. cs.OS\nR. eess.SP\nS. math.OC\nT. math.DS\nU. math.DG\nV. math.MP\nW. cs.MM\nX. stat.ME\nY. math.CO\nZ. cs.NE",
                        "assistant": letter
                    }
                ]
            }
            fout.write(json.dumps(sft_obj, ensure_ascii=False) + "\n")
        except Exception:
            continue
print(f"转换完成，结果已保存到: {output_path}") 