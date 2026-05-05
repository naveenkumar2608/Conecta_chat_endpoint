from openai import AzureOpenAI
from core.config import settings
from typing import List, Dict, Union

from core.constants import DEFAULT_TEMPERATURE, MAX_OUTPUT_TOKENS
from core.logger import get_logger

logger = get_logger(__name__)


class ChatService:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version="2025-04-01-preview",
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
        )

        self.model = settings.AZURE_OPENAI_DEPLOYMENT_NAME

    async def get_chat_response(
        self,
        messages: Union[str, List[Dict[str, str]]]
    ) -> str:

        try:
            # Normalize input
            if isinstance(messages, list):
                input_text = "\n".join([m["content"] for m in messages])
            else:
                input_text = messages

            logger.info("Sending request to Azure OpenAI")

            response = self.client.responses.create(
                model=self.model,
                input=input_text,
                temperature=DEFAULT_TEMPERATURE,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            )

            logger.info("Received response from Azure OpenAI")

            return response.output_text

        except Exception as e:
            logger.error(f"ChatService error: {str(e)}", exc_info=True)
            raise
        

chat_service = ChatService()