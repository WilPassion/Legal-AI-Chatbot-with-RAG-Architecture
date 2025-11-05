import boto3
from langchain_community.document_loaders import PyPDFLoader
import os
from .logger import logger

s3_client = boto3.client('s3')

def load_docs_from_s3(bucket_name, s3_prefix):
    """Baixa PDFs de uma pasta no S3 e os carrega na memória."""
    docs = []
    temp_dir = "/tmp/pdf_docs" # Diretório temporário na EC2
    os.makedirs(temp_dir, exist_ok=True)

    try:
        paginator = s3_client.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket_name, Prefix=s3_prefix)

        for page in pages:
            if "Contents" not in page:
                logger.warning(f"Nenhum objeto encontrado em 's3://{bucket_name}/{s3_prefix}'")
                continue
                
            for obj in page['Contents']:
                key = obj['Key']
                if key.endswith('.pdf'):
                    local_filename = os.path.join(temp_dir, os.path.basename(key))
                    
                    logger.info(f"Baixando {key} para {local_filename}")
                    s3_client.download_file(bucket_name, key, local_filename)
                    
                    # Dica 1: Usando PyPDFLoader
                    loader = PyPDFLoader(local_filename)
                    loaded_docs = loader.load_and_split()
                    docs.extend(loaded_docs)
                    logger.info(f"Carregado {len(loaded_docs)} páginas de {key}")
                    
                    os.remove(local_filename) # Limpa o arquivo temporário
        
        return docs
    except Exception as e:
        logger.error(f"Erro ao carregar documentos do S3: {e}")
        return []