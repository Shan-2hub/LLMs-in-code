import json
from pathlib import Path
from collections import Counter
from tokens import client, SMALL

PROMPT=("A payment request failed. Explain when retrying is safe. Your answer must explicitly discuss idempotency. "
        "State that retrying is safe only when the operation is idempotent or protected by an idempotency key.")

def run():
    rows=[]
    for temperature in (0,0.7,1.2):
        for top_p in (1.0,0.3):
            outputs=[]
            for _ in range(20):
                response=client.chat.completions.create(model=SMALL,temperature=temperature,top_p=top_p,
                  max_tokens=120,messages=[{"role":"user","content":PROMPT}])
                outputs.append((response.choices[0].message.content or "").strip())
            counts=Counter(outputs)
            accuracy=sum("idempot" in answer.lower() and any(w in answer.lower() for w in ("only","if","when"))
                         for answer in outputs)/20
            result={"temperature":temperature,"top_p":top_p,"runs":20,"unique":len(counts),
              "unique_rate":round(len(counts)/20,3),"modal_share":round(max(counts.values())/20,3),
              "rubric_accuracy":round(accuracy,3),"outputs":outputs}
            rows.append(result); print({k:v for k,v in result.items() if k!="outputs"})
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/sampling.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    print("Sampling experiment completed:",len(rows),"configurations;",sum(r["runs"] for r in rows),"generations")

if __name__ == "__main__":
    run()
