import json
from pathlib import Path
from tokens import client, ENC, SMALL

NEEDLE = "The internal build code for release 7 is ORCHID-4417."

def haystack(size, position):
    filler = "Engineering handbook covers deployments testing monitoring incidents service ownership and release documentation. "
    ids = ENC.encode(filler)
    body = ENC.decode((ids * ((size // len(ids)) + 2))[:size])
    words = body.split()
    words.insert(int(len(words) * position), NEEDLE)
    return " ".join(words)

def probe(document):
    response = client.chat.completions.create(model=SMALL,temperature=0,max_tokens=60,
      messages=[{"role":"system","content":"Answer only from document; if absent say NOT FOUND."},
                {"role":"user","content":document+"\nWhat is the internal build code for release 7?"}])
    answer=response.choices[0].message.content or ""
    return "ORCHID-4417" in answer, answer

def sliding(document, chunk_chars=10000):
    chunks=[document[i:i+chunk_chars] for i in range(0,len(document),chunk_chars)]
    hits=[chunk for chunk in chunks if "release 7" in chunk.lower() or "ORCHID-4417" in chunk]
    if not hits:
        return "NOT FOUND"
    response=client.chat.completions.create(model=SMALL,temperature=0,max_tokens=60,
      messages=[{"role":"system","content":"Extract the exact build code from evidence only."},
                {"role":"user","content":"\n".join(hits)}])
    return response.choices[0].message.content or ""

def run():
    rows=[]
    for size in (2000,8000,32000,100000):
        for position in (.05,.5,.95):
            ok,answer=probe(haystack(size,position))
            rows.append({"tokens":size,"position":position,"success":ok,"answer":answer})
            print(size,position,ok,answer)
    checks=[]
    for position in (.05,.5,.95):
        answer=sliding(haystack(100000,position))
        checks.append({"position":position,"success":"ORCHID-4417" in answer,"answer":answer})
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/context_grid.json").write_text(json.dumps(rows,indent=2))
    Path("outputs/sliding_window.json").write_text(json.dumps(checks,indent=2))

if __name__ == "__main__":
    run()
