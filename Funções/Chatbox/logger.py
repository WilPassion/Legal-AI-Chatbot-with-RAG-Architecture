import logging
import watchtower
import os
import sys

# Nome do grupo e stream de logs no CloudWatch
# É uma boa prática passá-los por variáveis de ambiente
LOG_GROUP = os.environ.get('CLOUDWATCH_LOG_GROUP', 'ChatbotJuridico-Sprint7-8')
LOG_STREAM = os.environ.get('CLOUDWATCH_LOG_STREAM', 'app-logs')

def setup_logging():
    """Configura o logger para enviar logs para o CloudWatch."""
    
    # Configura o logger padrão do Python
    logging.basicConfig(stream=sys.stdout, level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Configura o handler do Watchtower
    # A autenticação é feita automaticamente pela IAM Role da EC2
    try:
        cw_handler = watchtower.CloudWatchLogHandler(
            log_group_name=LOG_GROUP,
            log_stream_name=LOG_STREAM,
            send_interval=10 # Envia logs em batch a cada 10 segundos
        )
        logger.addHandler(cw_handler)
        logger.info("Logger do CloudWatch configurado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao configurar logger do CloudWatch: {e}")

    return logger

# Instancia o logger globalmente para ser importado por outros módulos
logger = setup_logging()