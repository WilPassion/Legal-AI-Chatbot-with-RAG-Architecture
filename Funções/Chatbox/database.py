from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from .logger import logger
import os
import shutil

# Define um caminho persistente na EC2 para o ChromaDB
CHROMA_PATH = "./chroma_db_persist"

def create_vector_store(docs, embeddings):
    """Cria e persiste o vector store a partir dos documentos."""
    if not docs:
        logger.warning("Nenhum documento fornecido para criar o vector store.")
        return None
    
    logger.info(f"Processando {len(docs)} páginas de documentos.")
    
    # Divide os documentos em chunks menores
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    splits = text_splitter.split_documents(docs)
    
    # Limpa o diretório antigo, se existir
    if os.path.exists(CHROMA_PATH):
        logger.info(f"Limpando diretório antigo do ChromaDB: {CHROMA_PATH}")
        shutil.rmtree(CHROMA_PATH)

    logger.info(f"Criando vector store com {len(splits)} splits.")
    # Cria o ChromaDB e o persiste no disco da EC2
    vectorstore = Chroma.from_documents(
        documents=splits, 
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )
    logger.info(f"Vector store criado e persistido em {CHROMA_PATH}")
    return vectorstore

def load_vector_store(embeddings):
    """Carrega o vector store persistido."""
    if not os.path.exists(CHROMA_PATH):
        logger.error(f"Diretório do ChromaDB não encontrado: {CHROMA_PATH}. Execute 'ingest.py' primeiro.")
        return None
    
    logger.info(f"Carregando vector store de {CHROMA_PATH}")
    vectorstore = Chroma(
        persist_directory=CHROMA_PATH, 
        embedding_function=embeddings
    )
    return vectorstore