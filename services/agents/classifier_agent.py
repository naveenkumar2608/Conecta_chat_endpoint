from services.chat_service import chat_service

class ClassifierAgent:

    async def classify(self, messages):
        prompt = f"""
Classify the user query into one of the following:
1. conversational
2. technical
3. insights
4. recommendation

Return ONLY one word.

Conversation:
{messages}
"""

        result = await chat_service.get_chat_response(prompt)
        return result.strip().lower()