import logging
import watchtower
import boto3
import os

# Nome do grupo e stream lidos das variáveis de ambiente
LOG_GROUP = os.environ.get("CLOUDWATCH_LOG_GROUP", "ChatbotJuridico-Sprint7-8")
LOG_STREAM = os.environ.get("CLOUDWATCH_LOG_STREAM", "app-logs")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-2")

logger = logging.getLogger("chatbot")
logger.setLevel(logging.INFO)

# Handler padrão (stdout) → aparece em `journalctl`
console_handler = logging.StreamHandler()
logger.addHandler(console_handler)

# Handler CloudWatch
try:
    cw_handler = watchtower.CloudWatchLogHandler(
        log_group_name=LOG_GROUP,
        log_stream_name=LOG_STREAM,
        boto3_session=boto3.Session(region_name=AWS_REGION),
        send_interval=5,          # envia a cada 5 segundos
        create_log_group=True     # cria automaticamente caso não exista
    )
    logger.addHandler(cw_handler)
    logger.info(f"[CloudWatch] Logs enviados para {LOG_GROUP}/{LOG_STREAM}")

except Exception as e:
    logger.error(f"[CloudWatch] Erro ao inicializar handler: {e}")