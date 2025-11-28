# ===================== LOGS DETALHADOS =====================
def log_detailed_search_results(pergunta, results, filtered_docs=None):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(LOG_REFINO_DIR, f"search_log_{timestamp}.txt")
    
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(f"=== LOG DE BUSCA DETALHADO ===\n")
        f.write(f"Timestamp: {datetime.now().isoformat()}\n")
        f.write(f"Pergunta: {pergunta}\n")
        f.write(f"Total de documentos encontrados: {len(results)}\n")
        f.write("\n" + "="*80 + "\n")

        f.write("\n📊 DOCUMENTOS ENCONTRADOS (ORIGINAIS):\n")
        for i, (doc, score) in enumerate(results):
            f.write(f"\n--- Documento {i+1} ---\n")
            f.write(f"Score: {score:.4f}\n")
            f.write(f"Tipo: {analyze_content_type(doc.page_content)}\n")
            f.write(f"Conteúdo: {doc.page_content[:500]}...\n")
            f.write(f"Metadados: {doc.metadata}\n")

        if filtered_docs and filtered_docs != results:
            f.write("\n\n🎯 DOCUMENTOS FILTRADOS:\n")
            for i, (doc, score) in enumerate(filtered_docs):
                f.write(f"\n--- Documento Filtrado {i+1} ---\n")
                f.write(f"Score: {score:.4f}\n")
                f.write(f"Tipo: {analyze_content_type(doc.page_content)}\n")
                f.write(f"Conteúdo: {doc.page_content[:500]}...\n")

        if results:
            scores = [score for _, score in results]
            f.write(f"Score médio: {sum(scores)/len(scores):.4f}\n")
            f.write(f"Score máximo: {max(scores):.4f}\n")
            f.write(f"Score mínimo: {min(scores):.4f}\n")
        
        f.write("\n" + "="*80 + "\n")

    logger.info(f"📄 Log detalhado salvo em: {log_file}")
    logger.info(f"🔍 BUSCA: '{pergunta}' - {len(results)} documentos encontrados")
    
    for i, (doc, score) in enumerate(results):
        preview = doc.page_content[:200].replace('\n',' ')
        logger.info(f"📝 Doc {i+1}: Score={score:.4f} | Tipo={analyze_content_type(doc.page_content)} | Preview={preview}...")


# ===================== LLM DIRETA =====================
# BaseLLM removido — compatível com qualquer LLM
def generate_llm_answer(llm, pergunta: str) -> str:
    PROMPT_LLM_DIRETA = PromptTemplate.from_template("""
Você é um assistente jurídico generalista. Responda à pergunta a seguir com o melhor conhecimento que possui, de forma concisa e avise que a informação é apenas uma visão geral sem base em documentos específicos.
Pergunta: {input}
Resposta:""")
    
    chain = PROMPT_LLM_DIRETA | llm
    
    try:
        response = chain.invoke({"input": pergunta})
        return f"📝 **Resposta Generalista (Sem Documentos Específicos):**\n\n{response.strip()}"
    except Exception as e:
        logger.error(f"❌ Erro na LLM direta: {e}")
        return "Desculpe, não consegui gerar uma resposta generalista agora."


# ===================== RAG PRINCIPAL =====================
def generate_legal_answer(pergunta: str, max_context_docs: int = 6) -> str:
    pergunta_limpa = pergunta.strip()
    pergunta_lower = pergunta_limpa.lower()
    
    global bedrock_llm, qa_chain 

    # --- FILTROS SOCIAIS ---
    if re.match(r'^\s*(olá|ola|oi|bom dia|boa tarde|boa noite)\s*$', pergunta_lower):
        return "Olá! Como posso ajudar com sua dúvida jurídica?"
    if re.match(r'^\s*(obrigado|valeu|agradeço)\s*$', pergunta_lower):
        return "De nada! Sempre à disposição. 😊"

    # --- FILTRO NUMÉRICO / VAGUIDADE ---
    if pergunta_limpa.isdigit() and len(pergunta_limpa) <= 2:
        return "Sua pergunta está muito vaga. Por favor, especifique o artigo, lei ou conceito jurídico completo."

    # --- BUSCA VETORIAL ---
    try:
        results = vectorstore.similarity_search_with_relevance_scores(
            pergunta_limpa, k=max_context_docs
        )
    except Exception as e:
        logger.warning(f"Erro na busca vetorial: {e}")
        return generate_llm_answer(bedrock_llm, pergunta_limpa)

    if not results:
        return generate_llm_answer(bedrock_llm, pergunta_limpa)

    docs = [(doc, score) for doc, score in results]
    log_detailed_search_results(pergunta_limpa, docs)

    # --- FILTRAGEM POR ARTIGO / LEI ---
    artigo_match = re.search(r'art\.?\s*(\d+)', pergunta_lower)
    lei_match = re.search(r'lei\s+(\d+[\.\/]?\d*)', pergunta_lower)

    if artigo_match:
        artigo = artigo_match.group(1)
        pattern = re.compile(fr'art\.?\s*{artigo}', re.IGNORECASE)
        docs = [(d,s) for d,s in docs if pattern.search(d.page_content)]

    elif lei_match:
        lei = lei_match.group(1)
        pattern = re.compile(fr'lei\s+{lei}', re.IGNORECASE)
        docs = [(d,s) for d,s in docs if pattern.search(d.page_content)]

    # Se nada restar, fallback
    if not docs:
        return generate_llm_answer(bedrock_llm, pergunta_limpa)

    # --- MONTAGEM DO CONTEXTO ---
    context = "\n\n".join([d.page_content for d,_ in docs])

    prompt_final = f"""
Você é um assistente jurídico especializado.
Baseie-se **exclusivamente** nos documentos a seguir:

{context}

Pergunta do usuário: {pergunta_limpa}

Forneça uma resposta precisa, cite trechos relevantes e não invente informações.
"""

    try:
        resposta = bedrock_llm.invoke(prompt_final)
        return resposta.strip()
    except Exception as e:
        logger.error(f"Erro final no RAG: {e}")
        return generate_llm_answer(bedrock_llm, pergunta_limpa)
