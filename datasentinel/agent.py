import hashlib
import json
import math
import re
from collections import Counter
from datetime import datetime, timezone

def tokenize(text):
    return re.findall(r"[a-z0-9_]+",text.lower())

def rank_runbooks(query, runbooks):
    """Corpus-dependent TF-IDF cosine retrieval, stable tie-breaking."""
    docs=[tokenize(r["title"]+" "+r["keywords"]+" "+r["action"]) for r in runbooks]
    vocabulary=set(tokenize(query))
    for doc in docs:
        vocabulary.update(doc)
    idf={w:math.log((1+len(docs))/(1+sum(w in doc for doc in docs)))+1 for w in vocabulary}
    def vector(words):
        return {w:n*idf[w] for w,n in Counter(words).items()}
    q=vector(tokenize(query))
    def similarity(doc):
        d=vector(doc)
        norm=math.sqrt(sum(x*x for x in q.values())*sum(x*x for x in d.values()))
        return sum(q[w]*d.get(w,0) for w in q)/norm if norm else 0
    return sorted([dict(r,score=round(similarity(d),6)) for r,d in zip(runbooks,docs)],
                  key=lambda r:(-r["score"],r["id"]))

def signals(snapshot):
    findings=[]
    if snapshot["status"]=="failed":
        findings.append("job failure")
    if snapshot["freshness_minutes"]>snapshot["sla_minutes"]:
        findings.append("freshness SLA breached")
    if set(snapshot["required_columns"])-set(snapshot["columns"]):
        findings.append("schema drift missing columns")
    baseline=snapshot["baseline_rows"]
    if baseline>0 and abs(snapshot["row_count"]-baseline)/baseline>0.4:
        findings.append("volume anomaly")
    return findings

def upstream(name, graph):
    seen={name}
    pending=list(graph.get(name,[]))
    result=[]
    while pending:
        parent=pending.pop(0)
        if parent in seen:
            continue
        seen.add(parent)
        result.append(parent)
        pending.extend(graph.get(parent,[]))
    return sorted(result)

def investigate(data,runbooks):
    graph=data["lineage"]
    evidence={s["pipeline"]:signals(s) for s in data["snapshots"]}
    if len(evidence)!=len(data["snapshots"]):
        raise ValueError("duplicate pipeline snapshot")
    groups={}
    for pipeline, findings in sorted(evidence.items()):
        if not findings:
            continue
        parents=upstream(pipeline,graph)
        failing=[x for x in parents if evidence.get(x)]
        # Prefer an upstream failure with no known failing ancestors, when possible.
        roots=[x for x in failing if not any(y in failing for y in upstream(x,graph))]
        root=(roots or sorted(set(failing + [pipeline])))[0]
        groups.setdefault(root,set()).add(pipeline)
        groups[root].add(root)
    incidents=[]
    for root,pipelines in sorted(groups.items()):
        facts={p:evidence[p] for p in sorted(pipelines)}
        query=" ".join(f"{p} {' '.join(f)}" for p,f in facts.items())
        candidates=rank_runbooks(query,runbooks)
        best=next((r for r in candidates if r["score"]>0),None)
        proposal=best["action"] if best else "Inspect pipeline metadata with the on-call owner."
        identity=hashlib.sha256(json.dumps(facts,sort_keys=True).encode()).hexdigest()[:16]
        incidents.append({"incident_id":identity,"root_hypothesis":root,"evidence":facts,
            "runbook_id":best["id"] if best else None,"retrieval_score":best["score"] if best else 0,
            "proposal":proposal,"state":"pending_review",
            "remediation_executed":False})
    return incidents

def approve(incidents, incident_id, approver):
    if not approver.strip():
        raise ValueError("approver required")
    result=[]
    found=False
    for incident in incidents:
        if incident["incident_id"]==incident_id:
            found=True
            if incident["state"]!="pending_review":
                raise ValueError("incident is not pending")
            incident=dict(incident,state="plan_approved",approved_by=approver,
                          approved_at=datetime.now(timezone.utc).isoformat())
        result.append(incident)
    if not found:
        raise ValueError("incident not found")
    return result
