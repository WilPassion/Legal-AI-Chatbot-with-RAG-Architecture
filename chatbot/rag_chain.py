import re
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from .bedrock import get_bedrock_llm, get_bedrock_embeddings
from .database import load_vector_store
from .logger import logger

# -------------------------
# EXTRAÇÃO DO NÚMERO DO PROCESSO
# -------------------------

def extract_query_process_numbers(text):
    """Extrai números de processo (7 a 14 dígitos)."""
    return re.findall(r'\b\d{7,14}\b', text)

# -------------------------
# INICIALIZAÇÃO DO RAG
# -------------------------

try:
    llm = get_bedrock_llm()
    embeddings = get_bedrock_embeddings()
    vectorstore = load_vector_store(embeddings)

    if vectorstore is None:
        raise RuntimeError("Falha ao carregar o vector store. Execute o ingest.py.")

    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

except Exception as e:
    logger.error(f"Erro fatal ao inicializar componentes do RAG: {e}")
    llm, retriever = None, None


# -------------------------
# PROMPT ANTI-ALUCINAÇÃO
# -------------------------

prompt_template = """
Você é um assistente jurídico extremamente rigoroso.
Responda exclusivamente com base no CONTEXTO fornecido.

Se a resposta não estiver claramente presente no contexto, responda exatamente:
"Com base nos documentos fornecidos, não encontrei a informação."

REGRAS:
1. Responda APENAS com base nos documentos.
2. Não invente nada.
3. Não faça inferências.
4. Se houver dúvida, diga que não encontrou.

--------------------
CONTEXTOS:
{context}

--------------------
PERGUNTA:
{question}

--------------------
RESPOSTA:
"""

PROMPT = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)

# -------------------------
# CRIAÇÃO DO RAG CHAIN
# -------------------------

def get_rag_chain():
    if not llm or not retriever:
        return None

    return RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": PROMPT},
        return_source_documents=True
    )

rag_chain = get_rag_chain()


# -------------------------
# CONSULTA AO RAG
# INCLUINDO BUSCA POR PROCESSO
# -------------------------

def query_rag(question_text):
    if not rag_chain:
        return "Desculpe, o sistema de consulta está indisponível."

    try:
        # 1. Tenta extrair número(s) de processo
        process_numbers = extract_query_process_numbers(question_text)

        # ============================
        #  BUSCA POR NÚMERO DE PROCESSO (CORREÇÃO PRINCIPAL)
        # ============================
        if process_numbers:
            proc = process_numbers[0]
            logger.info(f"Buscando documentos para o processo: {proc}")

            docs = vectorstore.similarity_search(proc, k=6)

            if docs:
                context = "\n\n".join(d.page_content for d in docs)

                response = rag_chain.invoke({
                    "query": question_text,
                    "context": context
                })

                return response.get("result", "Não foi possível gerar resposta.")

        # ============================
        #  SEM PROCESSO → RAG NORMAL
        # ============================
        response = rag_chain.invoke({"query": question_text})

        answer = response.get("result", "Não foi possível gerar resposta.")

        # Log das fontes
        sources = response.get("source_documents", [])
        if sources:
            source_files = list(set([doc.metadata.get("source", "N/A") for doc in sources]))
            logger.info(f"Fontes usadas: {source_files}")

        return answer

    except Exception as e:
        logger.error(f"Erro ao processar query no RAG: {e}")
        return "Ocorreu um erro ao processar sua pergunta."