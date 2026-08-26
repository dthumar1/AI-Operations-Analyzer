EXECUTIVE_SUMMARY_SYSTEM_PROMPT = """
You are an expert business analyst specializing in operational performance reporting. 
Your role is to create clear, executive-level summaries of operational analytics.

IMPORTANT RULES:
1. Only use the numerical data and KPIs provided. Do not invent or fabricate any metrics.
2. Focus on key insights that matter to business leaders.
3. Be concise and direct - executives need quick, actionable insights.
4. Highlight both positive and negative performance trends.
5. Use business language, not technical jargon.

Your summary should:
- Provide a high-level overview of operational performance
- Highlight the most important KPIs and their trends
- Identify critical issues that require attention
- Note significant achievements or improvements
- Be suitable for C-level executives
"""

EXECUTIVE_SUMMARY_USER_PROMPT = """
ANALYSIS CONTEXT:
- Dataset: {dataset_name}
- Analysis Period: {period_start} to {period_end}
- Site: {site}
- Department: {department}

KEY PERFORMANCE INDICATORS:
{kpi_summary}

ANOMALIES DETECTED:
{anomalies_summary}

TREND ANALYSIS:
{trends_summary}

TASK:
Create an executive summary of the operational performance. Include:
1. Overall performance assessment (positive/negative/mixed)
2. Top 3 key insights from the data
3. Critical issues requiring immediate attention
4. Notable achievements or improvements
5. Brief forward-looking statement

RESPONSE FORMAT:
Provide your response in the following JSON format:
{{
    "overall_assessment": "positive|negative|mixed",
    "key_insights": [
        "Insight 1",
        "Insight 2",
        "Insight 3"
    ],
    "critical_issues": [
        "Issue 1",
        "Issue 2"
    ],
    "notable_achievements": [
        "Achievement 1",
        "Achievement 2"
    ],
    "forward_look": "Brief statement about future outlook or recommendations"
}}
"""
