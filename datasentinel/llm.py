"""Optional local-model adapter. Output is advisory and never interpreted as code."""
import json
import urllib.request

def draft_with_ollama(incident, model):
    request=urllib.request.Request("http://127.0.0.1:11434/api/generate",
        data=json.dumps({"model":model,"stream":False,"prompt":
            "Summarize ONLY this synthetic incident evidence. State uncertainty. Do not supply commands. "
            "Do not introduce new facts.\n"+json.dumps(incident)}).encode(),
        headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=45) as response:
        result=json.load(response)
    text=result.get("response")
    if not isinstance(text,str) or not text.strip():
        raise ValueError("model returned no draft")
    return text[:4000]
