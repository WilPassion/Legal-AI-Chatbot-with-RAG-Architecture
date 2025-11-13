import os
import telegram
from telegram import Update
from fastapi import FastAPI, Request
import uvicorn
from chatbot.rag_chain import query_rag
from chatbot.logger import logger

TELEGRAM_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
if not TELEGRAM_TOKEN:
    logger.critical("Variável de ambiente 'TELEGRAM_BOT_TOKEN' não definida!")
    exit()

bot = telegram.Bot(token=TELEGRAM_TOKEN)
app = FastAPI()

WELCOME_MESSAGE = (
    "Olá! Sou seu assistente jurídico!\n\n"
    "Envie sua dúvida!"
)

@app.post("/webhook")
async def handle_webhook(request: Request):
    try:
        data = await request.json()
        update = Update.de_json(data, bot)

        if not update.message or not update.message.text:
            return {"status": "ok", "message": "ignoring non-text update"}

        question = update.message.text.strip()
        chat_id = update.message.chat_id
        
        logger.info(f"Recebida pergunta do chat_id {chat_id}: {question}")

        # Detecta primeira mensagem /start
        if question.lower() in ["/start", "oi", "olá", "hello"]:
            await bot.send_message(chat_id=chat_id, text=WELCOME_MESSAGE)
            return {"status": "ok"}

        await bot.send_chat_action(
            chat_id=chat_id,
            action=telegram.constants.ChatAction.TYPING
        )

        # Executa a consulta RAG
        answer = query_rag(question)

        # Fallback amigável
        if (
            answer.strip().lower().startswith("com base nos documentos fornecidos")
            or "não encontrei" in answer.lower()
            or "indisponível" in answer.lower()
        ):
            answer += "\n\nSe quiser, reformule a pergunta ou envie um trecho exato do documento."

        await bot.send_message(chat_id=chat_id, text=answer)

        return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Erro ao processar webhook: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/health")
def health_check():
    logger.info("Health check solicitado.")
    return {"status": "ok"}

@app.on_event("startup")
async def startup_event():
    webhook_url = os.environ.get('TELEGRAM_WEBHOOK_URL')
    if webhook_url:
        logger.info(f"Configurando webhook para: {webhook_url}")
        await bot.set_webhook(url=webhook_url)
    else:
        logger.warning("TELEGRAM_WEBHOOK_URL não definida. Webhook NÃO configurado.")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Removendo webhook...")
    await bot.delete_webhook()

if __name__ == "__main__":
    logger.info("Iniciando servidor FastAPI na porta 8080...")
    uvicorn.run(app, host="0.0.0.0", port=8080)