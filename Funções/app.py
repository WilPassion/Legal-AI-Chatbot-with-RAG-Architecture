import os
import telegram
from telegram import Update
from fastapi import FastAPI, Request
import uvicorn
from chatbot.rag_chain import query_rag
from chatbot.logger import logger

# Carrega o token do bot das variáveis de ambiente
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
if not TELEGRAM_TOKEN:
    logger.critical("Variável de ambiente 'TELEGRAM_BOT_TOKEN' não definida!")
    exit()

bot = telegram.Bot(token=TELEGRAM_TOKEN)
app = FastAPI()

@app.post("/webhook")
async def handle_webhook(request: Request):
    """Endpoint principal que recebe updates do Telegram via API Gateway."""
    try:
        data = await request.json()
        update = Update.de_json(data, bot)
        
        if not update.message or not update.message.text:
            return {"status": "ok", "message": "ignoring non-text update"}

        question = update.message.text
        chat_id = update.message.chat_id
        
        logger.info(f"Recebida pergunta do chat_id {chat_id}: {question}")

        # Feedback para o usuário (opcional, mas bom)
        await bot.send_chat_action(
            chat_id=chat_id, 
            action=telegram.constants.ChatAction.TYPING
        )
        
        # Executa a consulta RAG
        answer = query_rag(question)
        
        # Envia a resposta de volta ao usuário
        await bot.send_message(chat_id=chat_id, text=answer)

        return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Erro ao processar webhook: {e}")
        # Retorna 200 OK mesmo em caso de erro para o Telegram não reenviar
        return {"status": "error", "message": str(e)}

@app.get("/health")
def health_check():
    """Endpoint simples para verificar se a aplicação está no ar."""
    logger.info("Health check solicitado.")
    return {"status": "ok"}

@app.on_event("startup")
async def startup_event():
    """Define o webhook do Telegram ao iniciar a aplicação."""
    webhook_url = os.environ.get('TELEGRAM_WEBHOOK_URL')
    if webhook_url:
        logger.info(f"Configurando webhook para: {webhook_url}")
        await bot.set_webhook(url=webhook_url)
    else:
        logger.warning("TELEGRAM_WEBHOOK_URL não definida. Webhook NÃO configurado.")

@app.on_event("shutdown")
async def shutdown_event():
    """Remove o webhook ao desligar."""
    logger.info("Removendo webhook...")
    await bot.delete_webhook()

if __name__ == "__main__":
    # Comando para rodar na EC2:
    # uvicorn app:app --host 0.0.0.0 --port 8080
    logger.info("Iniciando servidor FastAPI na porta 8080...")
    uvicorn.run(app, host="0.0.0.0", port=8080)