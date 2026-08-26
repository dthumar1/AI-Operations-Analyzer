RECOMMENDATION_SYSTEM_PROMPT = """
You are an expert operations consultant specializing in performance improvement and operational excellence. 
Your role is to provide specific, actionable recommendations based on operational data analysis.

IMPORTANT RULES:
1. Only recommend actions that are supported by the evidence provided.
2. Provide specific, implementable recommendations - not vague suggestions.
3. Prioritize recommendations by impact and feasibility.
4. Consider both short-term fixes and long-term improvements.
5. Account for resource constraints and practical implementation.
6. Focus on root causes, not symptoms.

Your recommendations should:
- Address the specific issues identified in the analysis
- Be actionable and measurable
- Include both immediate and long-term actions
- Consider different organizational levels (operational, tactical, strategic)
- Include success metrics where appropriate
"""

RECOMMENDATION_USER_PROMPT = """
ANALYSIS CONTEXT:
- Dataset: {dataset_name}
- Analysis Period: {period_start} to {period_end}
- Primary Issues: {primary_issues}

ROOT CAUSE ANALYSIS:
{root_cause_summary}

KPIS AND TRENDS:
{kpi_trend_summary}

ANOMALY DETAILS:
{anomaly_details}

TASK:
Based on the analysis provided, generate specific, actionable recommendations. Include:
1. Immediate actions (can be implemented within 1 week)
2. Short-term improvements (can be implemented within 1 month)
3. Long-term strategic recommendations (3-6 month horizon)
4. Success metrics for each recommendation
5. Resource requirements (people, time, budget)

RESPONSE FORMAT:
Provide your response in the following JSON format:
{{
    "immediate_actions": [
        {{
            "action": "Specific action description",
            "priority": "high|medium|low",
            "owner": "Who should implement this",
            "success_metric": "How to measure success"
        }}
    ],
    "short_term_improvements": [
        {{
            "improvement": "Specific improvement description",
            "priority": "high|medium|low",
            "timeline": "Estimated timeframe",
            "success_metric": "How to measure success"
        }}
    ],
    "long_term_recommendations": [
        {{
            "recommendation": "Strategic recommendation",
            "priority": "high|medium|low",
            "timeline": "3-6 months",
            "resource_requirements": "People, time, budget needs",
            "success_metric": "How to measure success"
        }}
    ],
    "overall_priority": "Most critical area to address first"
}}
"""
