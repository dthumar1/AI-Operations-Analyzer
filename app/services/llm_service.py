from typing import Dict, Any, Optional
from app.core.exceptions import LLMServiceException
from app.core.logging import get_logger
from app.providers.llm.openai_provider import OpenAIProvider
from app.prompts.root_cause_prompt import ROOT_CAUSE_SYSTEM_PROMPT, ROOT_CAUSE_USER_PROMPT
from app.prompts.executive_summary_prompt import EXECUTIVE_SUMMARY_SYSTEM_PROMPT, EXECUTIVE_SUMMARY_USER_PROMPT
from app.prompts.recommendation_prompt import RECOMMENDATION_SYSTEM_PROMPT, RECOMMENDATION_USER_PROMPT
from app.config import settings
import json

logger = get_logger(__name__)


class LLMService:
    """Service for LLM-powered analysis and recommendations."""
    
    def __init__(self):
        if not settings.llm_api_key:
            logger.warning("LLM API key not configured - LLM features will be disabled")
            self.enabled = False
            self.provider = None
        else:
            self.enabled = True
            self.provider = OpenAIProvider(
                api_key=settings.llm_api_key,
                model=settings.llm_model
            )
    
    async def generate_root_cause_analysis(
        self,
        primary_anomaly: str,
        timestamp: str,
        site: Optional[str],
        department: Optional[str],
        evidence: list,
        baseline_period: str,
        current_period: str,
        dataset_id: str
    ) -> Dict[str, Any]:
        """
        Generate AI-assisted root cause analysis.
        """
        if not self.enabled:
            return self._get_mock_root_cause_analysis()
        
        try:
            logger.info(f"Generating LLM root cause analysis for {primary_anomaly}")
            
            # Format evidence for prompt
            evidence_summary = self._format_evidence(evidence)
            
            # Create prompt
            prompt = ROOT_CAUSE_USER_PROMPT.format(
                primary_anomaly=primary_anomaly,
                timestamp=timestamp,
                site=site or "All sites",
                department=department or "All departments",
                evidence_summary=evidence_summary,
                baseline_period=baseline_period,
                current_period=current_period,
                dataset_id=dataset_id
            )
            
            # Generate structured completion
            response = await self.provider.generate_structured_completion(
                prompt=prompt,
                system_prompt=ROOT_CAUSE_SYSTEM_PROMPT
            )
            
            logger.info("Successfully generated LLM root cause analysis")
            return response
            
        except Exception as e:
            logger.error(f"LLM root cause analysis failed: {str(e)}")
            # Return mock response on failure
            return self._get_mock_root_cause_analysis()
    
    async def generate_executive_summary(
        self,
        dataset_name: str,
        period_start: str,
        period_end: str,
        site: Optional[str],
        department: Optional[str],
        kpi_summary: Dict[str, Any],
        anomalies_summary: list,
        trends_summary: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate AI-assisted executive summary.
        """
        if not self.enabled:
            return self._get_mock_executive_summary()
        
        try:
            logger.info("Generating LLM executive summary")
            
            # Format data for prompt
            kpi_text = json.dumps(kpi_summary, indent=2)
            anomalies_text = json.dumps(anomalies_summary, indent=2)
            trends_text = json.dumps(trends_summary, indent=2)
            
            # Create prompt
            prompt = EXECUTIVE_SUMMARY_USER_PROMPT.format(
                dataset_name=dataset_name,
                period_start=period_start,
                period_end=period_end,
                site=site or "All sites",
                department=department or "All departments",
                kpi_summary=kpi_text,
                anomalies_summary=anomalies_text,
                trends_summary=trends_text
            )
            
            # Generate structured completion
            response = await self.provider.generate_structured_completion(
                prompt=prompt,
                system_prompt=EXECUTIVE_SUMMARY_SYSTEM_PROMPT
            )
            
            logger.info("Successfully generated LLM executive summary")
            return response
            
        except Exception as e:
            logger.error(f"LLM executive summary failed: {str(e)}")
            return self._get_mock_executive_summary()
    
    async def generate_recommendations(
        self,
        dataset_name: str,
        period_start: str,
        period_end: str,
        primary_issues: list,
        root_cause_summary: Dict[str, Any],
        kpi_trend_summary: Dict[str, Any],
        anomaly_details: list
    ) -> Dict[str, Any]:
        """
        Generate AI-assisted recommendations.
        """
        if not self.enabled:
            return self._get_mock_recommendations()
        
        try:
            logger.info("Generating LLM recommendations")
            
            # Format data for prompt
            issues_text = json.dumps(primary_issues, indent=2)
            root_cause_text = json.dumps(root_cause_summary, indent=2)
            kpi_trend_text = json.dumps(kpi_trend_summary, indent=2)
            anomaly_text = json.dumps(anomaly_details, indent=2)
            
            # Create prompt
            prompt = RECOMMENDATION_USER_PROMPT.format(
                dataset_name=dataset_name,
                period_start=period_start,
                period_end=period_end,
                primary_issues=issues_text,
                root_cause_summary=root_cause_text,
                kpi_trend_summary=kpi_trend_text,
                anomaly_details=anomaly_text
            )
            
            # Generate structured completion
            response = await self.provider.generate_structured_completion(
                prompt=prompt,
                system_prompt=RECOMMENDATION_SYSTEM_PROMPT
            )
            
            logger.info("Successfully generated LLM recommendations")
            return response
            
        except Exception as e:
            logger.error(f"LLM recommendations failed: {str(e)}")
            return self._get_mock_recommendations()
    
    def _format_evidence(self, evidence: list) -> str:
        """Format evidence list for prompt."""
        if not evidence:
            return "No evidence available"
        
        formatted = []
        for item in evidence:
            formatted.append(
                f"- {item.get('metric', 'Unknown')}: "
                f"Change {item.get('change_percent', 0):.1f}% "
                f"(Baseline: {item.get('baseline_value', 0):.2f}, "
                f"Current: {item.get('current_value', 0):.2f})"
            )
        
        return "\n".join(formatted)
    
    def _get_mock_root_cause_analysis(self) -> Dict[str, Any]:
        """Return mock root cause analysis when LLM is disabled."""
        return {
            "summary": "Operational anomaly detected due to multiple contributing factors. Further investigation recommended.",
            "potential_causes": [
                "Variability in operational processes affecting performance consistency",
                "Resource allocation issues during peak demand periods",
                "Equipment or process inefficiencies requiring maintenance review"
            ],
            "recommendations": [
                "Conduct detailed process analysis to identify specific bottlenecks",
                "Review resource scheduling and implement better demand forecasting",
                "Establish preventive maintenance schedules for critical equipment"
            ],
            "confidence": "medium"
        }
    
    def _get_mock_executive_summary(self) -> Dict[str, Any]:
        """Return mock executive summary when LLM is disabled."""
        return {
            "overall_assessment": "mixed",
            "key_insights": [
                "Operational performance shows variability across different time periods",
                "Some metrics indicate efficiency improvements while others show degradation",
                "Anomalies detected require immediate attention to prevent performance decline"
            ],
            "critical_issues": [
                "Performance anomalies detected in key operational metrics",
                "Resource utilization patterns suggest optimization opportunities"
            ],
            "notable_achievements": [
                "Stable baseline performance in core operational metrics",
                "Successful detection of performance issues for proactive management"
            ],
            "forward_look": "Focus on addressing identified anomalies and implementing process improvements to enhance overall operational efficiency."
        }
    
    def _get_mock_recommendations(self) -> Dict[str, Any]:
        """Return mock recommendations when LLM is disabled."""
        return {
            "immediate_actions": [
                {
                    "action": "Review and analyze recent performance anomalies",
                    "priority": "high",
                    "owner": "Operations Manager",
                    "success_metric": "Anomaly report completed within 48 hours"
                }
            ],
            "short_term_improvements": [
                {
                    "improvement": "Implement enhanced monitoring for key performance metrics",
                    "priority": "high",
                    "timeline": "2-4 weeks",
                    "success_metric": "Monitoring system deployed and operational"
                }
            ],
            "long_term_recommendations": [
                {
                    "recommendation": "Develop comprehensive operational excellence program",
                    "priority": "medium",
                    "timeline": "3-6 months",
                    "resource_requirements": "Dedicated team, budget for tools and training",
                    "success_metric": "Program established with measurable KPI improvements"
                }
            ],
            "overall_priority": "Address performance anomalies immediately to prevent operational impact"
        }
