import boto3
import os
from langchain_aws import BedrockLLM, BedrockEmbeddings
from .logger import logger

# Lê a região da variável de ambiente ou usa 'us-east-1' como padrão
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# Inicializa cliente do Bedrock dinamicamente conforme a região
bedrock_runtime_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=AWS_REGION
)

logger.info(f"Cliente Bedrock inicializado na região: {AWS_REGION}")

def get_bedrock_llm(model_id="anthropic.claude-3-sonnet-20240229-v1:0"):
    """Retorna uma instância do LLM do Bedrock."""
    logger.info(f"Carregando LLM: {model_id}")
    llm = BedrockLLM(
        client=bedrock_runtime_client,
        model_id=model_id,
        model_kwargs={"max_tokens_to_sample": 1024}
    )
    return llm


def get_bedrock_embeddings(model_id="amazon.titan-embed-text-v1"):
    """Retorna uma instância do modelo de Embeddings do Bedrock."""
    logger.info(f"Carregando Embeddings: {model_id}")
    embeddings = BedrockEmbeddings(
        client=bedrock_runtime_client,
        model_id=model_id
    )
    return embeddings