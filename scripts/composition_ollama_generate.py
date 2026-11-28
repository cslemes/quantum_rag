"""Generate e2e answers through the Ollama GGUF model, same prompts, greedy, same output format as composition_val_generate."""
import json, sys, urllib.request
src, out, model = sys.argv[1], sys.argv[2], sys.argv[3]
rows = [json.loads(l) for l in open(src, encoding="utf-8")]
with open(out, "w", encoding="utf-8", newline="\n") as f:
    for i, r in enumerate(rows):
        body = json.dumps({"model": model, "messages": r["messages"], "stream": False,
                           "options": {"temperature": 0, "num_ctx": 16384, "num_predict": 2048, "seed": 1}}).encode()
        req = urllib.request.Request("http://localhost:11434/api/chat", body, {"Content-Type": "application/json"})
        res = json.loads(urllib.request.urlopen(req, timeout=600).read())
        finish = "stop" if res.get("done_reason") == "stop" else "length"
        f.write(json.dumps({"id": r["id"], "schema_id": r["schema_id"], "finish": finish,
                            "n_new": res.get("eval_count"), "text": res["message"]["content"]}, ensure_ascii=False) + "\n")
        print(i, r["schema_id"], finish, res.get("eval_count"), flush=True)
