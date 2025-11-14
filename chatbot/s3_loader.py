import boto3
from langchain_community.document_loaders import PyPDFLoader
import os
import re
from .logger import logger

s3_client = boto3.client('s3')

def extract_process_numbers(text):
    return re.findall(r'\b\d{7,14}\b', text)

def load_docs_from_s3(bucket_name, s3_prefix):
    docs = []
    temp_dir = "/tmp/pdf_docs"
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
                    s3_client.download_file(bucket_name, key, local_filename)

                    loader = PyPDFLoader(local_filename)
                    loaded = loader.load_and_split()

                    for d in loaded:
                        nums = extract_process_numbers(d.page_content)
                        if nums:
                            d.metadata["process_numbers"] = nums
                        d.metadata["source"] = key
                        docs.append(d)

                    os.remove(local_filename)

        return docs

    except Exception as e:
        logger.error(f"Erro ao carregar documentos do S3: {e}")
        return []