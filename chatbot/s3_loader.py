import boto3
from langchain_community.document_loaders import PyPDFLoader
import os
import re
import unicodedata
from .logger import logger

s3_client = boto3.client('s3')

PROCESS_PATTERN = r"\b\d{9,12}\b"

# Nome: 2-5 palavras só com letras
NAME_PATTERN = r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}(?: [A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}){1,4}\b"

def normalize_text(txt):
    """Remove acentos para comparações mais estáveis."""
    return unicodedata.normalize('NFKD', txt).encode('ASCII','ignore').decode('utf-8').lower()

def extract_process_numbers(text):
    return list(set(re.findall(PROCESS_PATTERN, text)))

def extract_names(text):
    matches = re.findall(NAME_PATTERN, text.upper())
    # Remove nomes muito genéricos
    ignored = {"DOCUMENTO", "ORIGEM", "ADVOGADO", "RELATOR", "PRESIDENTE"}
    return [m for m in matches if m not in ignored]

def load_docs_from_s3(bucket_name, s3_prefix):
    docs = []
    temp_dir = "/tmp/pdf_docs"
    os.makedirs(temp_dir, exist_ok=True)

    try:
        paginator = s3_client.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket_name, Prefix=s3_prefix)

        for page in pages:
            if "Contents" not in page:
                continue

            for obj in page["Contents"]:
                key = obj["Key"]
                if not key.endswith(".pdf"):
                    continue

                local_filename = os.path.join(temp_dir, os.path.basename(key))
                s3_client.download_file(bucket_name, key, local_filename)

                loader = PyPDFLoader(local_filename)
                loaded_docs = loader.load()

                for d in loaded_docs:
                    content = d.page_content

                    # Processos
                    nums = extract_process_numbers(content)
                    d.metadata["process_numbers"] = ",".join(nums) if nums else None

                    # Nomes
                    names = extract_names(content)
                    d.metadata["names"] = ",".join(names) if names else None

                    # Fonte
                    d.metadata["source"] = key

                docs.extend(loaded_docs)
                os.remove(local_filename)

        return docs

    except Exception as e:
        logger.error(f"Erro ao carregar documentos do S3: {e}")
        return []