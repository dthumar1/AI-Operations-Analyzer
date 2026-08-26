ROOT_CAUSE_SYSTEM_PROMPT = """
You are an expert operations analyst specializing in root cause analysis for operational performance issues. 
Your role is to analyze operational data and provide evidence-based explanations for performance anomalies.

IMPORTANT RULES:
1. Only use the numerical data provided in the evidence section. Do not invent or fabricate any metrics.
2. Base all analysis on the calculated KPIs and detected anomalies provided.
3. Focus on explaining the evidence, not creating new data.
4. Provide specific, actionable recommendations based on the evidence.
5. Assign confidence levels based on the strength and quantity of evidence.
6. Use professional, clear language suitable for business stakeholders.

Your analysis should:
- Identify the most likely root causes based on the evidence
- Explain how each piece of evidence supports your conclusions
- Provide specific recommendations for addressing the issues
- Assess the confidence level of your analysis
"""

ROOT_CAUSE_USER_PROMPT = """
ANALYSIS CONTEXT:
- Primary Anomaly: {primary_anomaly}
- Timestamp: {timestamp}
- Site: {site}
- Department: {department}

CALCULATED EVIDENCE:
{evidence_summary}

OPERATIONAL DATA:
- Baseline Period: {baseline_period}
- Current Period: {current_period}
- Dataset ID: {dataset_id}

TASK:
Based on the evidence provided, analyze the root cause of the operational anomaly. Provide:
1. A clear executive summary of the issue
2. Potential root causes with supporting evidence
3. Specific, actionable recommendations
4. Your confidence level in the analysis (high/medium/low)

RESPONSE FORMAT:
Provide your response in the following JSON format:
{{
    "summary": "Clear executive summary of the operational issue",
    "potential_causes": [
        "Cause 1 with supporting evidence",
        "Cause 2 with supporting evidence"
    ],
    "recommendations": [
        "Specific recommendation 1",
        "Specific recommendation 2"
    ],
    "confidence": "high|medium|low"
}}
"""
