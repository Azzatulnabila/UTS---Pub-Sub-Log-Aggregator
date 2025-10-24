from flask import Flask, request, jsonify
import os, json, time, threading

app = Flask(__name__)
EVENT_FILE = "/app/data/events.json"
DEDUP_FILE = "/app/data/dedup.json"
STATS_FILE = "/app/data/stats.json"

os.makedirs("/app/data", exist_ok=True)
for path, init in [(EVENT_FILE, []), (DEDUP_FILE, {}), (STATS_FILE, {"received":0,"unique_processed":0,"duplicate_dropped":0,"start_time":time.time()})]:
    if not os.path.exists(path):
        with open(path,"w") as f:
            json.dump(init,f)

lock = threading.Lock()

def load(p): 
    with open(p,"r") as f: 
        return json.load(f)

def save(p, d):
    with open(p,"w") as f:
        json.dump(d,f, indent=2)

def is_valid(ev):
    keys = ["topic","event_id","timestamp","source","payload"]
    return all(k in ev for k in keys)

@app.route("/publish", methods=["POST"])
def publish():
    body = request.get_json()
    items = body if isinstance(body, list) else [body]
    stats = load(STATS_FILE)
    events = load(EVENT_FILE)
    dedup = load(DEDUP_FILE)
    added, duplicates = 0, 0

    for ev in items:
        stats["received"] += 1
        if not is_valid(ev):
            return jsonify({"error":"invalid schema"}), 400
        key = f"{ev['topic']}|{ev['event_id']}"
        with lock:
            if key in dedup:
                duplicates += 1
                stats["duplicate_dropped"] += 1
            else:
                dedup[key] = {"timestamp": ev["timestamp"], "source": ev["source"]}
                events.append(ev)
                added += 1
                stats["unique_processed"] += 1

    save(DEDUP_FILE, dedup)
    save(EVENT_FILE, events)
    save(STATS_FILE, stats)
    return jsonify({"received": len(items), "added": added, "duplicates": duplicates}), 201

@app.route("/events", methods=["GET"])
def get_events():
    topic = request.args.get("topic")
    data = load(EVENT_FILE)
    if topic:
        data = [e for e in data if e["topic"] == topic]
    return jsonify(data), 200

@app.route("/stats", methods=["GET"])
def stats():
    s = load(STATS_FILE)
    s["uptime_seconds"] = round(time.time() - s["start_time"],2)
    s["topics"] = list({k.split("|")[0] for k in load(DEDUP_FILE)})
    return jsonify(s), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
