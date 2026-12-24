import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tokens import client, SMALL

def get_weather(city):
    return json.dumps({"city":city,"temperature_c":21,"condition":"clear","source":"mock"})

def fx(amount,frm,to):
    rates={("USD","INR"):83.2,("EUR","USD"):1.08}
    rate=rates.get((frm.upper(),to.upper()))
    return json.dumps({"error":"unsupported pair"} if rate is None else
                      {"amount":amount,"from":frm,"to":to,"rate":rate,"result":round(amount*rate,2)})

REG={"get_weather":get_weather,"fx":fx}
TOOLS=[
 {"type":"function","function":{"name":"get_weather","description":"Mock weather for city",
  "parameters":{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}}},
 {"type":"function","function":{"name":"fx","description":"Convert currency",
  "parameters":{"type":"object","properties":{"amount":{"type":"number"},"frm":{"type":"string"},"to":{"type":"string"}},
                "required":["amount","frm","to"]}}}
]

def run():
    messages=[{"role":"user","content":"What is the weather in Chennai and convert 250 USD to INR? Use both tools."}]
    trace=[]; answer="round limit reached"
    for _ in range(5):
        message=client.chat.completions.create(model=SMALL,temperature=0,tools=TOOLS,messages=messages).choices[0].message
        messages.append(message)
        if not message.tool_calls:
            answer=message.content or ""; break
        calls=list(message.tool_calls)
        trace.append({"assistant_calls":[{"id":c.id,"name":c.function.name,"arguments":c.function.arguments} for c in calls]})
        def execute(call):
            try:
                args=json.loads(call.function.arguments)
                if call.function.name not in REG: raise ValueError("Unknown tool")
                return call.id,REG[call.function.name](**args)
            except Exception as exc:
                return call.id,json.dumps({"error":str(exc)})
        with ThreadPoolExecutor(max_workers=len(calls)) as pool:
            results=list(pool.map(execute,calls))
        for call_id,output in results:
            messages.append({"role":"tool","tool_call_id":call_id,"content":output})
            trace.append({"tool_result":{"tool_call_id":call_id,"content":output}})
    Path("traces").mkdir(exist_ok=True)
    Path("traces/native_tools.json").write_text(json.dumps({"answer":answer,"trace":trace},indent=2))
    print(answer)

if __name__ == "__main__":
    run()
