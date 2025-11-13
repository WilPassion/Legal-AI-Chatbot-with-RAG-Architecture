import boto3
import os
from langchain_aws import ChatBedrock, BedrockEmbeddings
from .logger import logger

# Lê a região da variável de ambiente ou usa 'us-east-2' como padrão
AWS_REGION = os.getenv("AWS_REGION", "us-east-2")

# Inicializa cliente do Bedrock dinamicamente conforme a região
bedrock_runtime_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=AWS_REGION
)

logger.info(f"Cliente Bedrock inicializado na região: {AWS_REGION}")

def get_bedrock_llm(model_id="us.amazon.nova-micro-v1:0"):
    """Retorna uma instância do LLM do Bedrock usando o Nova Micro"""
    logger.info(f"Carregando LLM: {model_id}")
    llm = ChatBedrock(
        client=bedrock_runtime_client,
        model_id=model_id,
        model_kwargs={
            "temperature": 0.5,
            "max_tokens": 1024
        }
    )
    return llm

def get_bedrock_embeddings(model_id="amazon.titan-embed-text-v2:0"):
    """Retorna a instância de embeddings usando Titan (free tier)."""
    logger.info(f"Carregando Embeddings: {model_id}")
    embeddings = BedrockEmbeddings(
        client=bedrock_runtime_client,
        model_id=model_id
    )
    return embeddings
