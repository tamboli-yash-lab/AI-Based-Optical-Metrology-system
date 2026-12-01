from data_engine import DataEngine
from ri_updater import RIUpdater
from ml_engine import MLEngine
from reasoning_engine import ReasoningEngine

# =========================
# STEP 1: LOAD DATA
# =========================
data_engine = DataEngine()
df = data_engine.process()

# =========================
# STEP 2: UPDATE RI
# =========================
ri_engine = RIUpdater()
ri_engine.run()

# Reload data after RI update
df = data_engine.process()

# =========================
# STEP 3: ML ENGINE
# =========================
ml = MLEngine()

# ⚠️ TRAIN ONLY FIRST TIME (COMMENT AFTER FIRST RUN)
# ml.train(df)

# =========================
# STEP 4: PREDICT
# =========================
df = ml.predict(df)

# =========================
# STEP 5: REASONING ENGINE 🔥
# =========================
reason_engine = ReasoningEngine()
df = reason_engine.apply_reasoning(df)

# =========================
# FINAL OUTPUT
# =========================
print(df[['time', 'temp', 'anomaly', 'score', 'reason']].tail())