from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from .bedrock import get_bedrock_llm, get_bedrock_embeddings
from .database import load_vector_store
from .logger import logger

# Tenta carregar os componentes na inicialização
try:
    llm = get_bedrock_llm()
    embeddings = get_bedrock_embeddings()
    vectorstore = load_vector_store(embeddings)
    
    if vectorstore is None:
        raise RuntimeError("Falha ao carregar o vector store. Execute o ingest.py.")
    
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3}) # Busca os 3 chunks mais relevantes
except Exception as e:
    logger.error(f"Erro fatal ao inicializar componentes do RAG: {e}")
    llm, retriever = None, None

# Template do prompt otimizado para RAG e em português
prompt_template = """
Use os seguintes trechos de contexto para responder à pergunta no final.
Você é um assistente especializado em documentos jurídicos. Sua resposta deve ser baseada *apenas* no contexto fornecido.
Se a resposta não estiver no contexto, diga "Com base nos documentos fornecidos, não encontrei a informação."
Não tente inventar uma resposta.

Contexto:
{context}

Pergunta:
{question}

Resposta (em português):
"""

PROMPT = PromptTemplate(
    template=prompt_template, input_variables=["context", "question"]
)

def get_rag_chain():
    """Monta e retorna a RAG chain."""
    if not llm or not retriever:
        logger.error("Componentes do RAG não estão inicializados.")
        return None
        
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff", # "stuff" insere todo o contexto no prompt
        retriever=retriever,
        chain_type_kwargs={"prompt": PROMPT},
        return_source_documents=True
    )
    return qa_chain

# Inicializa a chain globalmente
rag_chain = get_rag_chain()

def query_rag(question_text):
    """Executa uma consulta na RAG chain."""
    if not rag_chain:
        return "Desculpe, o sistema de consulta está indisponível."

    try:
        logger.info(f"Processando query: '{question_text}'")
        response = rag_chain.invoke({"query": question_text})
        
        answer = response.get('result', 'Não foi possível gerar uma resposta.')
        
        # Loga a resposta e as fontes no CloudWatch
        logger.info(f"Resposta gerada: '{answer}'")
        
        sources = response.get('source_documents', [])
        if sources:
            source_files = list(set([doc.metadata.get('source', 'N/A') for doc in sources]))
            logger.info(f"Fontes utilizadas: {source_files}")

        return answer
    
    except Exception as e:
        logger.error(f"Erro ao processar query no RAG: {e}")
        return "Ocorreu um erro ao processar sua pergunta."