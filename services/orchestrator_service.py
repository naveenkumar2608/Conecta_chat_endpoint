from services.agents.classifier_agent import ClassifierAgent
from services.agents.conversational_agent import ConversationalAgent
from services.agents.insights_agent import InsightsAgent
from services.agents.recommendation_agent import RecommendationAgent
from services.agents.technical_agent import TechnicalAgent


class OrchestratorService:

    def __init__(self):
        self.classifier = ClassifierAgent()
        self.conversational = ConversationalAgent()
        self.insights = InsightsAgent()
        self.recommendation = RecommendationAgent()
        self.technical = TechnicalAgent()

    async def handle(self, messages):

        # 1. classify
        category = await self.classifier.classify(messages)

        # 2. route
        if "conversational" in category:
            return await self.conversational.handle(messages)

        elif "insights" in category:
            return await self.insights.handle(messages)

        elif "recommendation" in category:
            return await self.recommendation.handle(messages)

        elif "technical" in category:
            return await self.technical.handle(messages)

        # fallback
        return await self.conversational.handle(messages)


orchestrator_service = OrchestratorService()