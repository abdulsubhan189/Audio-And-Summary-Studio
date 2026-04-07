import torch
from transformers import T5Tokenizer, T5ForConditionalGeneration

class FlanT5Summarizer:
    def __init__(self, model_name="google/flan-t5-small"):
        print(f"Loading {model_name} for summarization...")
        self.tokenizer = T5Tokenizer.from_pretrained(model_name)
        self.model = T5ForConditionalGeneration.from_pretrained(
            model_name,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True
        )
        print("✅ Flan-T5 summarizer ready")

    def summarize(self, text, length="medium", format_type="paragraph"):
    # Map length to explicit word / sentence targets
        length_config = {
            "short":   {"target": "exactly 1 sentence (15-25 words)",   "max_tokens": 60},
            "medium":  {"target": "2 to 3 sentences (40-60 words)",     "max_tokens": 120},
            "detailed":{"target": "4 to 6 sentences (80-120 words)",    "max_tokens": 200}
    }
        cfg = length_config.get(length, length_config["medium"])
        
        prompt = f"""
        You are a strict summarization system.

        Task:
        Summarize the text in {cfg["target"]}.

        Rules:
        - Use ONLY information from the input text.
        - Do NOT repeat phrases or sentences.
        - Combine similar information instead of repeating it.
        - The summary MUST contain 2-5 sentences (unless target = "short").
        - Each sentence should add new information.
        - Use clear, natural language (no redundancy).
        - Avoid copying exact phrases multiple times.
        - Output ONLY the final summary.

        Text:
        {text}

        Summary:
        """
        
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        
        with torch.no_grad():
            outputs = self.model.generate(
                inputs.input_ids,
                max_new_tokens=cfg["max_tokens"],
                min_new_tokens=30 if length != "short" else 10,   # prevent 1‑word outputs
                temperature=0.7,          # moderate randomness for longer, natural output
                do_sample=True,           # enables temperature
                top_p=0.9,
                repetition_penalty=1.2,
                num_beams=2               # gentle beam search
            )
        summary = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Formatting (unchanged)...
        if format_type == "bullet_points":
            sentences = [s.strip() for s in summary.split('.') if s.strip()]
            return '\n'.join(f"• {s}." for s in sentences)
        elif format_type == "key_takeaways":
            sentences = [s.strip() for s in summary.split('.') if s.strip()][:3]
            return '\n'.join(f"✓ {s}." for s in sentences)
        else:
            return summary

# Singleton instance
summarizer = FlanT5Summarizer()