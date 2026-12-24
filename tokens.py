import os, json
from pathlib import Path
import pandas as pd
import tiktoken
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
SMALL = os.getenv("SMALL_MODEL", "gpt-4o-mini")
LARGE = os.getenv("LARGE_MODEL", "gpt-4o")
PRICES = {SMALL: (0.15, 0.60), LARGE: (2.50, 10.00)}  # starter USD/1M in/out; verify current pricing
ENC = tiktoken.get_encoding("o200k_base")

def count(messages):
    # Calibrated framing offset for this tested chat format/model.
    n = 2
    for message in messages:
        n += 4 + sum(len(ENC.encode(v)) for v in message.values() if isinstance(v, str))
    return n

def estimate_usd(messages, model, max_out=300):
    pin, pout = PRICES[model]
    return count(messages) / 1e6 * pin + max_out / 1e6 * pout

def call_and_compare(messages, model=SMALL):
    predicted = count(messages)
    response = client.chat.completions.create(model=model, messages=messages, temperature=0, max_tokens=100)
    actual = response.usage.prompt_tokens
    return {"predicted": predicted, "actual": actual,
            "error_pct": round(abs(predicted-actual)/max(actual, 1)*100, 3),
            "output_tokens": response.usage.completion_tokens}

def run():
    prompts = ["Explain tokenization.", "Define context window.", "What is temperature?", "Explain top-p.",
      "What is native tool calling?", "Why validate tool arguments?", "Define cache hit.", "What is model routing?",
      "Explain sliding window.", "What is idempotency.", "Define prompt injection.", "What are input tokens?",
      "What are output tokens?", "What is a retry policy?", "Explain tool_call_id.", "Define deterministic output.",
      "What is a context limit?", "Why measure spend?", "What is exact-match caching?", "Explain retrieval accuracy."]
    rows=[]
    for i, prompt in enumerate(prompts, 1):
        result=call_and_compare([{"role":"user","content":prompt}])
        rows.append({"id":i,"prompt":prompt,**result})
        print(i,result)
    Path("outputs").mkdir(exist_ok=True)
    frame=pd.DataFrame(rows)
    frame.to_csv("outputs/token_accounting_20.csv",index=False)
    mean_error=round(frame.error_pct.mean(),3)
    Path("outputs/token_summary.json").write_text(json.dumps({"prompts":20,"mean_error_pct":mean_error},indent=2))
    print("Mean error %",mean_error)

if __name__ == "__main__":
    run()
