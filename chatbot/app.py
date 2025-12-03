import os
import telegram
from telegram import Update
from fastapi import FastAPI, Request
import uvicorn
import boto3
import tempfile
from chatbot.rag_chain import query_rag
from chatbot.logger import logger

# ------------------------------------------
# Variáveis de ambiente
# ------------------------------------------
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
S3_BUCKET = os.environ.get("S3_BUCKET_NAME")  # obrigatório
S3_BASE_PREFIX = os.environ.get("DATASET_FOLDER", "dataset/")

if not TELEGRAM_TOKEN:
    logger.critical("Variável TELEGRAM_BOT_TOKEN não definida!")
    exit()

if not S3_BUCKET:
    logger.critical("Variável S3_BUCKET_NAME não definida! O bot não conseguirá baixar PDFs.")
    exit()

# ------------------------------------------
# Inicializações
# ------------------------------------------
bot = telegram.Bot(token=TELEGRAM_TOKEN)
app = FastAPI()
s3 = boto3.client("s3")

pending_files = {}   # exemplo: pending_files[chat_id] = ["dataset/x/y/file.pdf"]

WELCOME_MESSAGE = (
    "Olá! Sou seu assistente jurídico 🧐\n\n"
    "Por gentileza, envie sua dúvida."
)

# ------------------------------------------
# Função para baixar PDF do S3
# ------------------------------------------
def download_pdf_from_s3(s3_key: str) -> str:
    """
    Baixa um arquivo PDF do S3 para um arquivo temporário e retorna o caminho.
    """
    try:
        # Gera arquivo temporário seguro
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        tmp_file_path = tmp_file.name
        tmp_file.close()

        logger.info(f"Baixando do S3: s3://{S3_BUCKET}/{s3_key} → {tmp_file_path}")

        s3.download_file(S3_BUCKET, s3_key, tmp_file_path)

        return tmp_file_path

    except Exception as e:
        logger.error(f"Erro ao baixar PDF do S3 ({s3_key}): {e}")
        return None

# ------------------------------------------
# WEBHOOK
# ------------------------------------------
@app.post("/webhook")
async def handle_webhook(request: Request):
    try:
        data = await request.json()
        update = Update.de_json(data, bot)

        if not update.message or not update.message.text:
            return {"status": "ok"}

        text = update.message.text.strip()
        chat_id = update.message.chat_id

        logger.info(f"Pergunta recebida ({chat_id}): {text}")

        # ----------------------------------------------------
        # 1) Usuário está escolhendo um PDF da lista
        # ----------------------------------------------------
        if chat_id in pending_files:
            options = pending_files[chat_id]

            if text.isdigit():
                idx = int(text) - 1

                if 0 <= idx < len(options):
                    s3_key = options[idx]  # exemplo: dataset/ARExxx/arquivo.pdf

                    logger.info(f"Usuário selecionou o arquivo: {s3_key}")

                    # Faz o download do PDF
                    local_path = download_pdf_from_s3(s3_key)

                    if not local_path:
                        await bot.send_message(chat_id, "Erro ao baixar o documento do S3.")
                        return {"status": "ok"}

                    # Envia o PDF
                    try:
                        await bot.send_document(
                            chat_id=chat_id,
                            document=open(local_path, "rb")
                        )
                    except Exception as e:
                        logger.error(f"Erro ao enviar PDF para Telegram: {e}")
                        await bot.send_message(chat_id, "Erro ao enviar o documento.")
                    finally:
                        os.remove(local_path)

                    del pending_files[chat_id]
                    return {"status": "ok"}

            await bot.send_message(chat_id, "Escolha um número válido da lista.")
            return {"status": "ok"}

        # ----------------------------------------------------
        # 2) Mensagem normal → RAG
        # ----------------------------------------------------
        if text.lower() in ["/start", "oi", "olá", "hello"]:
            await bot.send_message(chat_id=chat_id, text=WELCOME_MESSAGE)
            return {"status": "ok"}

        await bot.send_chat_action(chat_id=chat_id, action="typing")

        answer, files = query_rag(text)

        # Envia resposta
        await bot.send_message(chat_id=chat_id, text=answer)

        # Se encontrou PDFs → enviar numeração
        if files:
            pending_files[chat_id] = files

            numbered = "\n".join(
                [f"{i+1}) {path}" for i, path in enumerate(files)]
            )

            await bot.send_message(
                chat_id=chat_id,
                text=f"📄 Documentos encontrados:\n{numbered}\n\n"
                     f"Digite o número do documento que deseja abrir."
            )

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Erro no webhook: {e}")
        return {"status": "error", "message": str(e)}

# ----------------------------------------------------
# Health check
# ----------------------------------------------------
@app.get("/health")
def health_check():
    return {"status": "ok"}

# ----------------------------------------------------
# Startup
# ----------------------------------------------------
if __name__ == "__main__":
    logger.info("Iniciando servidor FastAPI na porta 8080...")
    uvicorn.run(app, host="0.0.0.0", port=8080)