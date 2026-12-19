"""Reproduce the synthetic experiment and embed the forest in the offline app."""
from pathlib import Path
import json
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.dummy import DummyClassifier

root = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
topics = [0,0,1,1,0,2,1,0,2,2,2,2,1,0,2]
rows = []
for uid in range(2000):
    skill = rng.normal()
    strengths = rng.normal(0, .7, 3)
    history = []
    for case in rng.permutation(15):
        topic = topics[case]
        level = case // 5
        group = [a for a in history if a[0] == topic]
        n = len(history)
        # Only observations available BEFORE the next task.
        features = [level, topic, n, (sum(a[1] for a in history)+2)/(n+4),
                    (sum(a[1] for a in group)+1)/(len(group)+2),
                    sum(a[2] for a in history)/n if n else 50,
                    sum(a[3] for a in history)/max(n,1)]
        ability = skill + strengths[topic]
        p = 1/(1+np.exp(-(.95+ability-.85*level+.025*n)))
        correct = int(rng.random() < p)
        rows.append((features, correct))
        seconds = np.clip(rng.normal(50+12*level-10*ability,18),1,300)
        hints = min(5,rng.poisson(np.exp(-.9+.3*level-.4*ability)))
        history.append((topic,correct,seconds,hints))
X,y = map(np.array,zip(*rows))
split = 1600*15
forest = RandomForestClassifier(n_estimators=40,max_depth=6,min_samples_leaf=55,random_state=42)
metrics = {}
for name,model in [('baseline',DummyClassifier(strategy='prior')),('forest',forest)]:
    model.fit(X[:split],y[:split])
    pred = model.predict_proba(X[split:])[:,1]
    metrics[name] = dict(auc=roc_auc_score(y[split:],pred),brier=brier_score_loss(y[split:],pred))
print(metrics)
root.joinpath('ml/metrics.json').write_text(json.dumps(metrics,indent=2))
def export(t,i=0):
    if t.children_left[i]<0:
        return float(t.value[i,0,1])
    return [int(t.feature[i]),float(t.threshold[i]),export(t,t.children_left[i]),export(t,t.children_right[i])]
trees = [export(m.tree_) for m in forest.estimators_]
payload = json.dumps(trees,separators=(',',':'))
template = root.joinpath('ml/template.html').read_text()
if '/*FOREST*/' in template:
    root.joinpath('dist/index.html').write_text(template.replace('/*FOREST*/',payload))
    sample = X[split::37]
    root.joinpath('ml/reference.json').write_text(json.dumps([sample.tolist(),forest.predict_proba(sample)[:,1].tolist()]))
