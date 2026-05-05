from services.chat_service import chat_service

class ConversationalAgent:

    async def handle(self, messages):

        return await chat_service.get_chat_response(messages)