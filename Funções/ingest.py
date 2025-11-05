from chatbot.s3_loader import load_docs_from_s3
from chatbot.database import create_vector_store
from chatbot.bedrock import get_bedrock_embeddings
from chatbot.logger import logger
import os

# Configure via variáveis de ambiente na EC2
S3_BUCKET = os.environ.get('S3_BUCKET_NAME')
DATASET_FOLDER = os.environ.get('DATASET_FOLDER', 'dataset/') # Prefixo/Pasta no S3

if __name__ == "__main__":
    if not S3_BUCKET:
        logger.error("Variável de ambiente 'S3_BUCKET_NAME' não definida.")
    else:
        logger.info("Iniciando processo de ingestão de dados...")
        
        # 1. Carregar modelo de embeddings
        embeddings = get_bedrock_embeddings()
        
        # 2. Carregar documentos do S3
        docs = load_docs_from_s3(S3_BUCKET, DATASET_FOLDER)
        
        # 3. Criar e persistir o vector store
        if docs:
            vs = create_vector_store(docs, embeddings)
            logger.info("Ingestão de dados concluída com sucesso.")
        else:
            logger.warning("Nenhum documento foi carregado. Vector store não foi criado.")