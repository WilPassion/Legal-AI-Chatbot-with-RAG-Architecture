import re
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from .bedrock import get_bedrock_llm, get_bedrock_embeddings
from .database import load_vector_store
from .logger import logger

def extract_query_process_numbers(text):
    return re.findall(r'\b\d{7,14}\b', text)

try:
    llm = get_bedrock_llm()
    embeddings = get_bedrock_embeddings()
    vectorstore = load_vector_store(embeddings)

    if vectorstore is None:
        raise RuntimeError("Falha ao carregar o vector store. Execute o ingest.py.")

    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

except Exception as e:
    logger.error(f"Erro fatal ao inicializar componentes do RAG: {e}")
    llm, retriever = None, None

# PROMPT ANTI-ALUCINAÇÃO
prompt_template = """
Você é um assistente jurídico extremamente rigoroso.
Responda exclusivamente com base no CONTEXTO fornecido.
Se a resposta não estiver claramente presente no contexto, responda exatamente:

"Com base nos documentos fornecidos, não encontrei a informação."

1. Responda APENAS com base nos documentos recuperados.
2. Não invente nada.
3. Se algo não estiver no texto, diga literalmente:
"Com base nos documentos fornecidos, não encontrei a informação."
4. Cite apenas trechos explicitamente presentes, quando aplicável.
5. Priorize correspondências exatas de números de processo.
6. Não faça inferências.
7. Não complete trechos.
8. Não utilize conhecimento externo.
9. Se houver qualquer dúvida, responda que não encontrou.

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
        return None

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": PROMPT},
        return_source_documents=True
    )
    return qa_chain

rag_chain = get_rag_chain()


# ======================================
#      QUERY PRINCIPAL DO RAG
# ======================================

def query_rag(question_text):
    if not rag_chain:
        return "Desculpe, o sistema de consulta está indisponível."

    try:
        # Tenta extrair números de processo
        process_numbers = extract_query_process_numbers(question_text)

        # -----------------------------------------
        # 1) BUSCA DIRETA PELO NÚMERO DO PROCESSO
        # -----------------------------------------
        if process_numbers:
            target = process_numbers[0]
            docs = vectorstore.similarity_search(target, k=4)

            if docs:
                context = "\n\n".join(d.page_content for d in docs)
                
                # Execução usando .invoke() – CORRETA
                response = rag_chain.combine_documents_chain.invoke({
                    "context": context,
                    "question": question_text
                })

                return response

        # -------------------------------------------------
        # 2) BUSCA NORMAL (sem número de processo)
        # -------------------------------------------------
        response = rag_chain.invoke({"question": question_text})

        answer = response.get("result", "Não foi possível gerar uma resposta.")

        # Log das fontes
        sources = response.get("source_documents", [])
        if sources:
            source_files = list(set([doc.metadata.get("source", "N/A") for doc in sources]))
            logger.info(f"Fontes utilizadas: {source_files}")

        return answer

    except Exception as e:
        logger.error(f"Erro ao processar query no RAG: {e}")
        return "Ocorreu um erro ao processar sua pergunta."