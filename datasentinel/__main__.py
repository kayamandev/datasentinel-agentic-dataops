import argparse
import json
from pathlib import Path
from .agent import investigate,approve
from .llm import draft_with_ollama

def main():
    p=argparse.ArgumentParser(description="Investigate synthetic data reliability incidents")
    p.add_argument("--input",type=Path,default=Path("data/snapshots.json"))
    p.add_argument("--runbooks",type=Path,default=Path("data/runbooks.json"))
    p.add_argument("--output",type=Path,default=Path("output"))
    p.add_argument("--approve",help="Approve an incident plan by ID, not execute it")
    p.add_argument("--approver",default="")
    p.add_argument("--ollama-model",help="Optional local Ollama model for advisory draft, synthetic inputs only")
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    dest=args.output/"incidents.json"
    if args.approve:
        incidents=approve(json.loads(dest.read_text()),args.approve,args.approver)
    else:
        incidents=investigate(json.loads(args.input.read_text()),json.loads(args.runbooks.read_text()))
        if args.ollama_model:
            for incident in incidents:
                incident["unverified_model_draft"]=draft_with_ollama(incident,args.ollama_model)
    dest.write_text(json.dumps(incidents,indent=2)+"\n")
    print(json.dumps(incidents,indent=2))
if __name__=="__main__":
    main()
