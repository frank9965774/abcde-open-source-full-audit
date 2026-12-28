"""Phase2.2 标注样本准备：分层抽样400个窗口，盲标文件不含算法预测。
人工标签未完成前，不计算准确率。"""
import json, random, pathlib, collections
random.seed(42)
data=json.load(open(pathlib.Path.home()/"workspace/futu_nvda_1m_raw.json"))
bars=sorted(data["bars"],key=lambda b:b["time_key"])
by_day=collections.defaultdict(list)
for i,b in enumerate(bars):
    if i>=30: by_day[b["date"]].append(i)
samples=[]
for day,idxs in sorted(by_day.items()):
    n=max(5,round(400*len(idxs)/len(bars)))
    for i in random.sample(idxs,min(n,len(idxs))):
        window=bars[i-29:i+1]
        samples.append({"sample_id":len(samples),"date":day,"end_time_key":bars[i]["time_key"],
          "window":[{"time_key":w["time_key"],"open":w["open"],"high":w["high"],"low":w["low"],"close":w["close"]} for w in window],
          "human_label":None})
out=pathlib.Path(__file__).parent.parent/"docs"/"label_samples_blind.json"
out.write_text(json.dumps({"method":"按交易日分层随机抽样seed42,每样本30根已完成K线,无算法预测","count":len(samples),"samples":samples},ensure_ascii=False))
print(len(samples),"samples ->",out)
