# run_comparison.py
import pandas as pd
import os
import json
import random

from generator import BreezeGenerator, LlamaGenerator, GroqLlama318B
from prompts import BasicPromptBuilder1, DataPromptBuilder1
from huggingface_hub import login
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HUGGINGFACE_TOKEN") or os.getenv("HF_TOKEN")
if hf_token:
    login(token=hf_token)

# === 參數設定 ===
current_dir = os.path.dirname(os.path.abspath(__file__))

# === 加載資料集 ===
def load_sentences_from_dataset(batch_size=189):
    parent_dir = os.path.dirname(current_dir)
    dataset_path = os.path.join(parent_dir, "src", "data", "dataset_test_generator.jsonl")
    
    sentences = []
    with open(dataset_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                sentences.append({
                    "original_text": data["text"],
                    "target_level": int(data["target"])
                })

    if not sentences:
        return []

    batch = min(batch_size, len(sentences))
    return random.sample(sentences, batch)

SENTENCES = load_sentences_from_dataset()

def main():
    breeze_gen = BreezeGenerator() 
    llama_gen = LlamaGenerator()
    groq_8b_gen = GroqLlama318B()

    basic_prompter = BasicPromptBuilder1()
    data_prompter = DataPromptBuilder1()
    
    models = {
        "Groq-8B": groq_8b_gen,
        "Breeze": breeze_gen,
        "Llama": llama_gen
    }
    
    results = []
    print(f"開始執行，共 {len(SENTENCES)} 句...")
    
    for i, sentence_dict in enumerate(SENTENCES, 1):
        original_text = sentence_dict["original_text"]
        target_level = sentence_dict["target_level"]
        
        seq_id = f"S{i:03d}"
        print(f"\n{'='*60}")
        print(f"Processing {seq_id}: {original_text}")
        print(f"  → 目標等級: {target_level}級")
        print(f"{'='*60}")

        for model_name, generator in models.items():
            print(f"\n  >>> 模型：{model_name}")

            for use_data in [False, True]:
                prompt_type = "Basic" if not use_data else "Data"
                prompter = basic_prompter if not use_data else data_prompter

                prompt = prompter.build_prompt(
                    original_text,
                    target_level=target_level
                )

                output_text = generator.generate(custom_prompt=prompt)
                print(f"    [{target_level}級 - {prompt_type}]: {output_text}")
                
                results.append({
                    "原句": original_text,
                    "等級": target_level,
                    "新句子": output_text,
                    "使用模型": model_name,
                    "Prompt類型": prompt_type
                })
        
        print(f"\n  ✓ {seq_id} 完成")

    df = pd.DataFrame(results)
    
    base_filename = "results"
    counter = 1
    current_output_file = os.path.join(current_dir, f"{base_filename}_{counter}.csv")
    
    while os.path.exists(current_output_file):
        counter += 1
        current_output_file = os.path.join(current_dir, f"{base_filename}_{counter}.csv")
    
    df.to_csv(current_output_file, index=False, header=False, encoding="utf-8-sig")
    print(f"\n結果已存至: {current_output_file}")

if __name__ == "__main__":
    main()
