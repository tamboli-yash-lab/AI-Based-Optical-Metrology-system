"""
ADVANCED REASONING ENGINE (LLM-STYLE)
------------------------------------
- Generates human-like explanations
- Combines multiple parameters
- Context-aware reasoning
"""

import random

class ReasoningEngine:

    def __init__(self):
        pass

    def generate_reason(self, row):
        reasons = []

        temp = row.get('temp', 0)
        humidity = row.get('humidity', 0)
        pressure = row.get('pressure', 0)
        ri = row.get('ri', 0)
        anomaly = row.get('anomaly', 0)

        # =========================
        # CONDITION ANALYSIS
        # =========================
        if temp > 38:
            reasons.append("elevated temperature levels")

        if humidity < 25:
            reasons.append("low humidity conditions")

        if pressure < 990:
            reasons.append("reduced atmospheric pressure")

        if anomaly:
            reasons.append("statistical anomaly detected by ML model")

        # =========================
        # LLM STYLE SENTENCE BUILD
        # =========================
        if not reasons:
            return "All environmental parameters are within expected operating ranges, indicating stable system behavior."

        intro = random.choice([
            "The system analysis indicates",
            "Current sensor observations suggest",
            "Based on environmental conditions,"
        ])

        impact = random.choice([
            "which may influence refractive index variation",
            "potentially affecting optical path stability",
            "leading to measurable deviations in system alignment"
        ])

        explanation = f"{intro} {', '.join(reasons)}, {impact}."

        return explanation

    # =========================
    # APPLY TO DATAFRAME
    # =========================
    def apply_reasoning(self, df):
        df = df.copy()

        df['reason'] = df.apply(self.generate_reason, axis=1)

        return df