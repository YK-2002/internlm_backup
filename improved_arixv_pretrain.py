#!/usr/bin/env python3
"""
分析ArXiv数据中缺失分类的问题并提供解决方案
重点解决math.MP等稀少分类的数据不足问题
"""

import json
from collections import Counter, defaultdict
import random

class MissingCategoryAnalyzer:
    def __init__(self):
        self.target_categories = {
            'quant-ph': 'A', 'physics.chem-ph': 'B', 'physics.atom-ph': 'C', 'cond-mat.soft': 'D',
            'cs.RO': 'E', 'cs.CL': 'F', 'cs.SE': 'G', 'cs.IR': 'H', 'hep-th': 'I', 'hep-ph': 'J',
            'physics.optics': 'K', 'cs.AI': 'L', 'cs.CV': 'M', 'nucl-th': 'N', 'astro-ph': 'O',
            'math.PR': 'P', 'cs.OS': 'Q', 'eess.SP': 'R', 'math.OC': 'S', 'math.DS': 'T',
            'math.DG': 'U', 'math.MP': 'V', 'cs.MM': 'W', 'stat.ME': 'X', 'math.CO': 'Y', 'cs.NE': 'Z'
        }
    
    def analyze_original_data(self, input_file):
        """分析原始数据中各分类的分布情况"""
        print("🔍 分析原始数据中的分类分布...")
        
        category_stats = {
            'single_category': Counter(),    # 单一分类
            'multi_category_main': Counter(), # 多分类中的主分类
            'multi_category_all': Counter(),  # 多分类中的所有分类
            'total_papers': 0
        }
        
        with open(input_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                if line_num % 100000 == 0:
                    print(f"  处理进度: {line_num:,} 条记录...")
                
                try:
                    paper = json.loads(line.strip())
                    categories = paper.get('categories', '').split()
                    category_stats['total_papers'] += 1
                    
                    # 找出在目标映射中的分类
                    target_cats = [cat for cat in categories if cat in self.target_categories]
                    
                    if len(target_cats) == 1:
                        # 单一目标分类
                        category_stats['single_category'][target_cats[0]] += 1
                    elif len(target_cats) > 1:
                        # 多个目标分类
                        category_stats['multi_category_main'][target_cats[0]] += 1
                        for cat in target_cats:
                            category_stats['multi_category_all'][cat] += 1
                    
                except json.JSONDecodeError:
                    continue
        
        return category_stats
    
    def find_missing_categories(self, category_stats):
        """找出缺失或数据量极少的分类"""
        print("\n📊 分类数据统计:")
        print("-" * 60)
        
        missing_categories = []
        low_data_categories = []
        
        for category in self.target_categories.keys():
            single_count = category_stats['single_category'][category]
            multi_main_count = category_stats['multi_category_main'][category]
            multi_all_count = category_stats['multi_category_all'][category]
            
            letter = self.target_categories[category]
            
            print(f"{letter}. {category}:")
            print(f"   单一分类: {single_count:,}")
            print(f"   多分类主类: {multi_main_count:,}")
            print(f"   多分类出现: {multi_all_count:,}")
            
            if single_count == 0:
                if multi_main_count > 0:
                    missing_categories.append((category, multi_main_count, multi_all_count))
                    print(f"   ❌ 缺失：无单一分类数据，但有 {multi_main_count} 个多分类主类")
                else:
                    print(f"   ❌ 完全缺失：无任何数据")
            elif single_count < 100:  # 数据量很少
                low_data_categories.append((category, single_count, multi_main_count))
                print(f"   ⚠️  数据稀少：仅 {single_count} 个单一分类")
            else:
                print(f"   ✅ 数据充足")
            
            print()
        
        return missing_categories, low_data_categories
    
    def create_flexible_filter(self, input_file, output_file, missing_categories, min_samples_per_category=200):
        """创建灵活的过滤策略，为缺失分类保留一些多分类数据"""
        print(f"🔧 使用灵活过滤策略生成数据集...")
        print(f"目标：每个分类至少 {min_samples_per_category} 个样本")
        
        # 收集各分类的样本
        category_samples = defaultdict(list)
        
        with open(input_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                if line_num % 100000 == 0:
                    print(f"  收集样本: {line_num:,} 条记录...")
                
                try:
                    paper = json.loads(line.strip())
                    categories = paper.get('categories', '').split()
                    target_cats = [cat for cat in categories if cat in self.target_categories]
                    
                    if len(target_cats) == 1:
                        # 单一分类，优先使用
                        category_samples[target_cats[0]].append(('single', paper))
                    elif len(target_cats) > 1:
                        # 多分类，主分类是第一个
                        main_cat = target_cats[0]
                        # 只为缺失分类保留多分类样本
                        if any(main_cat == cat for cat, _, _ in missing_categories):
                            category_samples[main_cat].append(('multi', paper))
                
                except json.JSONDecodeError:
                    continue
        
        # 生成平衡数据集
        final_samples = []
        
        print(f"\n📋 样本分配策略:")
        for category in self.target_categories.keys():
            samples = category_samples[category]
            letter = self.target_categories[category]
            
            # 优先使用单一分类样本
            single_samples = [s for s in samples if s[0] == 'single']
            multi_samples = [s for s in samples if s[0] == 'multi']
            
            if len(single_samples) >= min_samples_per_category:
                # 单一分类样本充足
                chosen = random.sample(single_samples, min_samples_per_category)
                final_samples.extend([s[1] for s in chosen])
                print(f"{letter}. {category}: {min_samples_per_category} (全部单一分类)")
            
            elif len(single_samples) > 0:
                # 单一分类样本不足，补充多分类样本
                need_more = min_samples_per_category - len(single_samples)
                final_samples.extend([s[1] for s in single_samples])
                
                if len(multi_samples) >= need_more:
                    chosen_multi = random.sample(multi_samples, need_more)
                    final_samples.extend([s[1] for s in chosen_multi])
                    print(f"{letter}. {category}: {min_samples_per_category} ({len(single_samples)} 单一 + {need_more} 多分类)")
                else:
                    final_samples.extend([s[1] for s in multi_samples])
                    total = len(single_samples) + len(multi_samples)
                    print(f"{letter}. {category}: {total} ({len(single_samples)} 单一 + {len(multi_samples)} 多分类) ⚠️ 不足")
            
            elif len(multi_samples) > 0:
                # 只有多分类样本
                if len(multi_samples) >= min_samples_per_category:
                    chosen = random.sample(multi_samples, min_samples_per_category)
                else:
                    chosen = multi_samples
                final_samples.extend([s[1] for s in chosen])
                print(f"{letter}. {category}: {len(chosen)} (全部多分类) ⚠️ 特殊处理")
            
            else:
                # 完全没有样本
                print(f"{letter}. {category}: 0 ❌ 无数据")
        
        # 打乱并保存
        random.shuffle(final_samples)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for paper in final_samples:
                f.write(json.dumps(paper, ensure_ascii=False) + '\n')
        
        print(f"\n✅ 灵活过滤完成！")
        print(f"输出文件: {output_file}")
        print(f"总样本数: {len(final_samples):,}")
    
    def create_synthetic_samples(self, missing_category, count=100):
        """为完全缺失的分类创建合成样本（示例）"""
        synthetic_samples = []
        
        # math.MP 数学物理的示例模板
        if missing_category == 'math.MP':
            templates = [
                {
                    "title": "Mathematical Methods in {topic} Theory",
                    "authors": "Mathematical Physics Research Group",
                    "abstract": "This paper develops mathematical methods for {topic} using advanced techniques from mathematical physics. We present rigorous proofs and applications to physical systems."
                },
                {
                    "title": "Analytical Solutions for {topic} Problems",
                    "authors": "Theoretical Physics Department",
                    "abstract": "We derive analytical solutions for various {topic} problems using mathematical physics approaches including differential geometry and functional analysis."
                }
            ]
            
            topics = ["quantum field", "statistical mechanics", "continuum mechanics", 
                     "electromagnetic", "gravitational", "thermodynamic"]
            
            for i in range(count):
                template = random.choice(templates)
                topic = random.choice(topics)
                
                sample = {
                    "id": f"synthetic-math-mp-{i:04d}",
                    "title": template["title"].format(topic=topic),
                    "authors": template["authors"],
                    "abstract": template["abstract"].format(topic=topic),
                    "categories": "math.MP"
                }
                synthetic_samples.append(sample)
        
        return synthetic_samples

def main():
    analyzer = MissingCategoryAnalyzer()
    
    # 文件路径
    original_file = "arxiv-metadata-oai-snapshot.jsonl"  # 原始文件
    balanced_output = "arxiv-balanced-with-missing-categories.jsonl"  # 平衡输出
    
    print("🎯 分析缺失分类问题并生成解决方案")
    print("=" * 50)
    
    # 1. 分析原始数据
    category_stats = analyzer.analyze_original_data(original_file)
    
    # 2. 找出缺失分类
    missing_categories, low_data_categories = analyzer.find_missing_categories(category_stats)
    
    if missing_categories:
        print(f"\n❌ 发现 {len(missing_categories)} 个缺失分类:")
        for cat, multi_main, multi_all in missing_categories:
            letter = analyzer.target_categories[cat]
            print(f"  {letter}. {cat} - 可从 {multi_main} 个多分类主类中获取")
    
    if low_data_categories:
        print(f"\n⚠️  发现 {len(low_data_categories)} 个数据稀少分类:")
        for cat, single, multi in low_data_categories:
            letter = analyzer.target_categories[cat]
            print(f"  {letter}. {cat} - {single} 单一分类, {multi} 多分类主类")
    
    # 3. 创建灵活的过滤策略
    print(f"\n🔧 应用解决方案...")
    analyzer.create_flexible_filter(
        original_file, 
        balanced_output, 
        missing_categories,
        min_samples_per_category=200  # 每个分类至少200个样本
    )
    
    print(f"\n💡 建议:")
    print("1. 使用生成的平衡数据集进行训练")
    print("2. 对于仍然数据不足的分类，考虑数据增强")
    print("3. 在模型中加入类别权重平衡")
    print("4. 监控测评结果中各分类的表现")

if __name__ == "__main__":
    main()