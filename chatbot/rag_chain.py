from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from .bedrock import get_bedrock_llm, get_bedrock_embeddings
from .database import load_vector_store
from .logger import logger

try:
    llm = get_bedrock_llm()
    embeddings = get_bedrock_embeddings()
    vectorstore = load_vector_store(embeddings)

    if vectorstore is None:
        raise RuntimeError("Falha ao carregar o vector store. Execute o ingest.py.")

    # k=2 reduz chance de alucinação
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

except Exception as e:
    logger.error(f"Erro fatal ao inicializar componentes do RAG: {e}")
    llm, retriever = None, None

# PROMPT ANTI-ALUCINAÇÃO (VERSÃO RÍGIDA)
prompt_template = """
Você é um assistente jurídico extremamente rigoroso.
Responda exclusivamente com base no CONTEXTO fornecido.
Se a resposta não estiver claramente presente no contexto, responda exatamente:

"Com base nos documentos fornecidos, não encontrei a informação."

⚠️ Não invente nada.
⚠️ Não faça inferências.
⚠️ Não complete trechos.
⚠️ Não utilize conhecimento externo.
⚠️ Se houver qualquer dúvida, responda que não encontrou.

---

CONTEXTOS RELEVANTES:
{context}

---

PERGUNTA:
{question}

---

RESPOSTA (baseada 100% no contexto):
"""

PROMPT = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)

def get_rag_chain():
    if not llm or not retriever:
        logger.error("Componentes do RAG não estão inicializados.")
        return None
        
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="map_reduce",  # EVITA ALUCINAÇÃO
        retriever=retriever,
        chain_type_kwargs={"prompt": PROMPT},
        return_source_documents=True
    )
    return qa_chain

rag_chain = get_rag_chain()

def query_rag(question_text):
    if not rag_chain:
        return "Desculpe, o sistema de consulta está indisponível."

    try:
        logger.info(f"Processando query: '{question_text}'")
        response = rag_chain.invoke({"query": question_text})
        
        answer = response.get('result', 'Não foi possível gerar uma resposta.')

        logger.info(f"Resposta gerada: '{answer}'")

        # Log das fontes
        sources = response.get('source_documents', [])
        if sources:
            source_files = list(set([doc.metadata.get('source', 'N/A') for doc in sources]))
            logger.info(f"Fontes utilizadas: {source_files}")

        return answer
    
    except Exception as e:
        logger.error(f"Erro ao processar query no RAG: {e}")
        return "Ocorreu um erro ao processar sua pergunta."