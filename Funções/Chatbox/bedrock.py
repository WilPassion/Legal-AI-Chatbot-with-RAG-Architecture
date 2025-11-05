import boto3
from langchain_aws import BedrockLLM, BedrockEmbeddings
from .logger import logger

# Garanta que sua EC2 tenha uma IAM Role com permissões para
# 'bedrock:InvokeModel' nos modelos desejados.
# 'us-east-1' é uma região comum para o Bedrock. Ajuste se necessário.
bedrock_runtime_client = boto3.client(
    service_name='bedrock-runtime', 
    region_name='us-east-1' 
)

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