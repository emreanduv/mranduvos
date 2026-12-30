#!/usr/bin/env python3
"""Bilig ince ayarı (Faz 4): cisimcik-4b'ye LoRA, sonra birleştirip GGUF (Q4_K_M).

Ekran kartı ister (16 GB yeter: Kaggle T4/P100, Colab, Dell RX 580'de ROCm yok; NVIDIA kartta ya da bulutta).
GitHub'ın koşucularında ekran kartı yok; bu yüzden eğitim elle ya da Kaggle iş akışıyla koşar.

Kullanım:
  python3 veri.py veri/
  python3 egit.py --veri veri/egitim.jsonl --cikti cikti/ [--temel cisimcik/cisimcik-4b] [--revizyon <sha>]
Çıktı: cikti/lora (bağdaştırıcı), cikti/birlesik (tam ağırlık), cikti/bilig-ince.f16.gguf.
Sonra llama.cpp ile:  llama-quantize cikti/bilig-ince.f16.gguf cikti/bilig-ince-Q4_K_M.gguf Q4_K_M
ve sinav.py ile eski modelle karşılaştırılır; sınav düşerse yayınlanmaz.

Neden küçük ve kısa: amaç modele yeni bilgi öğretmek değil (bilgi yönergeden gelir), yönergedeki
bilgiyi kısa, Türkçe, kaynaklı ve uydurmadan kullanmasını öğretmek. Yüksek rank ve çok tur modelin
genel Türkçesini bozar; bu yüzden r=16, 2 tur, düşük öğrenme hızı.
"""
import argparse
import json
import os
import subprocess
import sys


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--veri", required=True)
    a.add_argument("--cikti", required=True)
    a.add_argument("--temel", default="cisimcik/cisimcik-4b")
    a.add_argument("--revizyon", default=None, help="Temel modelin HF commit'i (bilig.json'daki surum)")
    a.add_argument("--tur", type=float, default=2)
    a.add_argument("--rank", type=int, default=16)
    a.add_argument("--llama-cpp", default=os.environ.get("LLAMA_CPP", "llama.cpp"))
    s = a.parse_args()

    import torch
    from datasets import load_dataset
    from peft import LoraConfig
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import SFTConfig, SFTTrainer

    if not torch.cuda.is_available():
        sys.exit("Ekran kartı (CUDA) bulunamadı: eğitim Kaggle/Colab ya da NVIDIA kartlı bir bilgisayarda koşar.")
    os.makedirs(s.cikti, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(s.temel, revision=s.revizyon)
    model = AutoModelForCausalLM.from_pretrained(s.temel, revision=s.revizyon, torch_dtype=torch.bfloat16
                                                 if torch.cuda.is_bf16_supported() else torch.float16,
                                                 device_map="auto")
    veri = load_dataset("json", data_files=s.veri, split="train").shuffle(seed=1923)
    ayar = SFTConfig(
        output_dir=os.path.join(s.cikti, "adim"), num_train_epochs=s.tur, per_device_train_batch_size=1,
        gradient_accumulation_steps=8, learning_rate=1e-4, lr_scheduler_type="cosine", warmup_ratio=0.05,
        logging_steps=5, save_strategy="no", report_to=[], seed=1923, max_length=3072,
        assistant_only_loss=True,  # yalnız cevap öğrenilir; yönerge ve soru kayba girmez
        bf16=torch.cuda.is_bf16_supported(), fp16=not torch.cuda.is_bf16_supported(),
        gradient_checkpointing=True)
    lora = LoraConfig(r=s.rank, lora_alpha=2 * s.rank, lora_dropout=0.05, task_type="CAUSAL_LM",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    egitici = SFTTrainer(model=model, args=ayar, train_dataset=veri, processing_class=tok, peft_config=lora)
    egitici.train()
    egitici.model.save_pretrained(os.path.join(s.cikti, "lora"))

    birlesik = os.path.join(s.cikti, "birlesik")
    egitici.model.merge_and_unload().save_pretrained(birlesik, safe_serialization=True)
    tok.save_pretrained(birlesik)
    with open(os.path.join(s.cikti, "egitim.json"), "w", encoding="utf-8") as f:
        json.dump({"temel": s.temel, "revizyon": s.revizyon, "ornek": len(veri), "tur": s.tur, "rank": s.rank,
                   "kayip": [k for k in egitici.state.log_history if "loss" in k]}, f, ensure_ascii=False, indent=1)
    donustur = os.path.join(s.llama_cpp, "convert_hf_to_gguf.py")
    if os.path.exists(donustur):
        subprocess.run([sys.executable, donustur, birlesik, "--outtype", "f16",
                        "--outfile", os.path.join(s.cikti, "bilig-ince.f16.gguf")], check=True)
    else:
        print(f"llama.cpp bulunamadı ({s.llama_cpp}); GGUF'a dönüştürmeyi elle yap.")


if __name__ == "__main__":
    main()
