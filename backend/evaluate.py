"""Compare the Random Forest with simple baselines on the synthetic hold-out."""
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier

from app.ml.model import ml_model

ml_model.train()
X, y = ml_model._generate_training_data()
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
models = {"Random Forest": ml_model.pipeline, "Logistic regression": LogisticRegression(max_iter=5000),
          "Naive Bayes": GaussianNB(), "Decision tree (depth 3)": DecisionTreeClassifier(max_depth=3, random_state=0)}
for name, model in models.items():
    if name != "Random Forest":
        model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    print(f"{name:26s} accuracy={accuracy_score(yte, pred):.3f} macro-F1={f1_score(yte, pred, average='macro'):.3f}")
