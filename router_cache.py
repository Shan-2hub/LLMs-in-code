import json, hashlib
from pathlib import Path
from tokens import client, SMALL, LARGE, PRICES

CACHE=Path("cache.json")
data=json.loads(CACHE.read_text()) if CACHE.exists() else {}
stats={"hits":0,"misses":0,"usd":0.0}

def route(messages):
    text=messages[-1]["content"].lower()
    return LARGE if len(text)>800 or any(word in text for word in ("prove","plan","refactor","debug architecture","trade-off")) else SMALL

def ask(messages,force=None):
    model=force or route(messages)
    key=hashlib.sha256((model+json.dumps(messages,sort_keys=True)).encode()).hexdigest()
    if key in data:
        stats["hits"]+=1
        return data[key],model,True
    stats["misses"]+=1
    response=client.chat.completions.create(model=model,messages=messages,temperature=0,max_tokens=160)
    answer=response.choices[0].message.content or ""
    pin,pout=PRICES[model]
    stats["usd"]+=response.usage.prompt_tokens/1e6*pin+response.usage.completion_tokens/1e6*pout
    data[key]=answer
    CACHE.write_text(json.dumps(data,indent=2))
    return answer,model,False

def run():
    questions=["Define a Python list.","What is a dictionary?","Explain context windows.","What is tokenization?","Define API endpoint.",
      "What is a cache hit?","Explain temperature.","What does top-p do?","Define function calling.","What is a retry?",
      "Plan a safe database migration with rollback.","Refactor a distributed monolith and explain trade-offs.",
      "Prove this algorithm is O(n log n).","Debug a race condition in a worker queue.","Compare database consistency models.",
      "Explain idempotency.","Define JSON schema.","What is tool_call_id?","Explain token cost.","Describe sliding window summarization."]
    rows=[]
    for _ in range(5):
        for question in questions:
            _,model,hit=ask([{"role":"user","content":question}])
            rows.append({"q":question,"model":model,"hit":hit})
    summary={**stats,"requests":len(rows),"hit_rate":stats["hits"]/len(rows)}
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/cache_100.json").write_text(json.dumps({"summary":summary,"rows":rows},indent=2))
    cases=[("2+2","4"),("HTTP stands for?","hypertext transfer protocol"),("3*7","21"),("capital of Japan","tokyo"),
      ("10% of 250","25"),("Python tuple","immutable"),("CPU stands for","central processing unit"),("12 squared","144"),
      ("JSON stands for","javascript object notation"),("100 divided by 4","25")]
    evidence=[]
    for question,key in cases:
        messages=[{"role":"user","content":question+" Answer briefly."}]
        baseline,_,_=ask(messages,SMALL)
        routed,model,_=ask(messages,route(messages))
        evidence.append({"q":question,"key":key,"baseline":key in baseline.lower(),
                         "routed":key in routed.lower(),"model":model})
    result={"baseline_accuracy":sum(x["baseline"] for x in evidence)/len(evidence),
            "routed_accuracy":sum(x["routed"] for x in evidence)/len(evidence),"cases":evidence}
    Path("outputs/routing_accuracy.json").write_text(json.dumps(result,indent=2))
    print(summary,result["baseline_accuracy"],result["routed_accuracy"])

if __name__ == "__main__":
    run()
