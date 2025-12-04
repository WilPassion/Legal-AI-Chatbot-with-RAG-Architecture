<img align="center" src="assets/banner_squad-3.PNG" alt="Banner Squad 3" width="1000">   

                                                        LEGAL RAG CHATBOT

Este projeto consiste em um chatbot jurídico baseado em RAG (Retrieval-Augmented Generation), executado em uma instância Amazon EC2 e integrado ao Amazon Bedrock para geração de respostas. O sistema permite que usuários consultem, via Telegram, um acervo de documentos jurídicos armazenados em um bucket Amazon S3.

* Para acesso à versão **Inglês** deste documento [clique aqui](./README-EN.md).
* Link de acesso ao chatbot no [Telegram](https://t.me/LegalChatbotSquad3_bot).  
    
---------------------------------------------------------------------------------------------------
<!-- Badges -->
<div align="center">  

  <img src="https://img.shields.io/badge/AWS-CloudWatch-a94949?style=flat&logo=icloud&logoColor=%23FFFFFF" alt="AWS Cloudwatch"/>  
  <img src="https://img.shields.io/badge/AWS-S3-EA52E2?style=flat&logo=icloud&logoColor=white" alt="AWS S3 Badge"/>    
  <img src="https://img.shields.io/badge/AWS-Bedrock-9328D9?style=flat&logo=icloud&logoColor=white" alt="AWS Bedrock Badge"/>  
  <img src="https://img.shields.io/badge/AWS-EC2-4A326E?style=flat&logo=icloud&logoColor=white" alt="AWS EC2"/>  
  <img src="https://img.shields.io/badge/AWS-Lambda-48507F?style=flat&logo=icloud&logoColor=white" alt="AWS Lambda Badge"/>  
  <img src="https://img.shields.io/badge/Telegram_Bot_API-3E6582?style=flat&logo=telegram&logoColor=white" alt="Telegram Bot API"/>     
  <img src="https://img.shields.io/badge/LangChain-2f4c29?style=flat&logo=Langchain&logoColor=white" alt="LangChain"/>   
  <img src="https://img.shields.io/badge/ChromaDB-2b6216?style=flat&logo=chromadb" alt="ChromaDB"/>    
  <img src="https://img.shields.io/badge/Python-2D8E7D?style=flat&logo=python&logoColor=white" alt="Python Badge"/> 

</div><br>  

<!-- Architecture -->  
<div align="center">  
  <<img src="assets/arquitetura.gif" alt="Architecture" width="860"/>  
  <p>Arquitetura da Aplicação</p>  
</div>  

> ### 📁 **Estrutura de Diretórios:**  
> A organização deste repositório foi planejada para manter o código limpo, modular e fácil de navegar. Os diretórios principais separam os assets visuais, o núcleo do chatbot e o dataset utilizado no processamento. Além disso, arquivos essenciais como documentação e dependências estão na raiz do projeto, garantindo uma estrutura simples e objetiva para desenvolvimento, manutenção e futuras extensões:  


    📂 legal-rag-chatbot/  
    │  
    ├── 📂 assets/  
    │  
    ├── 📂 chatbot/  
    │  
    ├── 📂 dataset/  
    │  
    ├── 🚫 .gitignore  
    │  
    ├── 📘 README-EN.md  
    │  
    ├── 📘 README.md  
    │  
    └── 📦 requirements.txt  

----------------------------------------------------------------------------------------------------

> ### 🛠️ **Desenvolvimento do Projeto:**  
> Foi realizada a preparação do ambiente na EC2, incluindo instalação de dependências, configuração de acesso AWS e criação do pipeline de execução. Em seguida, foi implementado o fluxo completo de RAG (Retrieval-Augmented Generation), envolvendo:  

🟣 Extração e processamento dos documentos jurídicos enviados ao bucket S3.  

🟣 Geração de embeddings utilizando o modelo **amazon.titan-embed-text-v2:0**.  
  
🟣 Indexação das representações vetoriais no banco vetorial ChromaDB.  
  
🟣 Configuração da cadeia de consulta, integrando busca semântica + geração de resposta.  
  
🟣 Implementação do chatbot via API do Telegram, permitindo interação direta com o usuário.    
   
> Para a etapa de geração e compreensão de texto foi utilizado o modelo **us.amazon.nova-micro-v1:0** da Bedrock.  

> ### ☁️ **Infraestrutura Cloud:**  
> 
> O desenvolvimento do Chatbot Jurídico RAG foi estruturado em etapas para garantir a integração fluida entre todos os componentes da arquitetura AWS. O projeto foi construído para rodar em uma instância Amazon EC2, responsável por orquestrar todo o fluxo de processamento, desde a recepção da mensagem no Telegram até a consulta aos documentos hospedados na Amazon S3.  
>
> * Role IAM criada com as devidas permissões: BedrockLangChainEC2Role
> * As seguintes tags foram utilizadas nas ferramentas da console AWS:  
>
>    🟣 Key: Project | Value: Projeto-4    
>    🟣 Key: Squad | Value: Squad-3  
>    🟣 Key: Class | Value: AI-T1-JUL-25    
  
<!-- EC2 settings -->
<details>  
<summary><strong>Configuração da EC2:</strong></summary><br>    

<div align="center"> 
<img src="assets/instance.png" alt="Instance" width="850">  
<p><strong>👉🏼Instância: legal-rag-chatbot-ec2</strong></p>  
</div>
  
* *Máquina Virtual:* Amazon Linux 2023 kernel-6.1 AMI.       
🟢 Acesso à maquina feito via SSH;    
🟢 Códigos executados pela EC2 foram clonados desse repositório.<br>        

<div align="center"> 
<img src="assets/virtual-machine.png" alt="Linux Virtual Machine" width="700">
</div>   

* *Security Group:* legal-rag-chatbot-group.     

* *Tipo da Instância:* t2.micro

</details>

<!-- S3 settings -->
<details>  
<summary><strong>Bucket S3:</strong></summary><br>    

<div align="center">  
<img src="assets/bucket.png" alt="S3 Bucket" width="850">   
<p><strong>👉🏼Bucket: legal-rag-chatbot-squad3 <br> 👉🏼Caminho Dataset: s3://legal-rag-chatbot-squad3/dataset/</strong></p>  
</div>  

</details>  

<!-- API Gateway -->
<details>  
<summary><strong>API Gateway:</strong></summary><br>    

🟢 Foi criada a rota POST /webhook, responsável por receber as requisições enviadas pelo bot do Telegram.
Essa rota está integrada ao backend (FastAPI rodando na EC2), permitindo que as mensagens recebidas sejam processadas pelo chatbot:  
<div align="center">   
  <img src="assets/api-routes.png" alt="API Route" width="850">   
  <p><strong>👉🏼API: legal-rag-chatbot-api <br> 👉🏼Rota: POST /webhook</strong></p>  
</div>   

🟢A imagem apresenta o stage criado que expõe automaticamente a URL pública de invocação utilizada pelo Telegram para enviar atualizações ao webhook. O stage também mostra o deployment ativo, garantindo que alterações feitas na API sejam publicadas sem necessidade de deploy manual:
<div align="center">   
  <img src="assets/api-stages.PNG" alt="API Stage" width="850">   
  <p><strong>👉🏼Stage: $default</strong></p>  
</div>   

</details>  

<!-- CloudWatch Logs -->  
<details>  
<summary><strong>CloudWatch:</strong></summary><br>    

🟢 A imagem mostra o grupo de logs criado no Amazon CloudWatch Logs, em que são enviados os registros gerados pela aplicação. Há dois streams principais:

* uvicorn-logs – registra logs do servidor FastAPI.

* app-logs – contém logs da aplicação, incluindo requisições, respostas e possíveis erros.

Esses logs permitem monitorar o comportamento do chatbot, diagnosticar falhas e acompanhar eventos em tempo real.

<div align="center">   
  <img src="assets/cloudwatch.PNG" alt="CloudWath Logs" width="850">   
  <p><strong>👉🏼Grupo logs: ChatbotJuridico-Sprint7-8</strong></p>  
</div>   

</details>  

---------------------------------------------------------------------------------------------------------------------------

> ### ⚠️ **Desafio Encontrados:**    
> Durante o desenvolvimento do projeto, alguns desafios foram encontrados:    

* *Segurança e IAM:*   
🟣 Permissões IAM, comunicação entre EC2/S3, geração de logs no Cloudwatch e parametrização do Bedrock exigiram atenção. Cada serviço precisou de permissões mínimas necessárias para manter segurança e funcionalidade.  

* *Integração - EC2 > Telegram Webhook > API Gateway:*   
🟣 Configurar o webhook do Telegram para comunicar com a aplicação rodando na EC2 foi um dos maiores desafios. O Telegram exige um endpoint público HTTPS, então foi necessário utilizar o API Gateway como intermediário para receber o webhook e encaminhar para a EC2.  

* *Ajustes no sistema RAG:*    
🟣 Ajustes foram feitos na chunkização, tamanho da janela de contexto e número de documentos retornados durante o retrieval.  
  
* *Prevenção de alucinações no Chatbot:*    
🟣 Ajustar prompt templates para instruir o modelo a responder somente com base no RAG.        
🟣 Implementação de fallback quando nenhum documento pertinente fosse encontrado.  
🟣 Prompt totalmente reescrito com foco anti-alucinação.  
🟣 Refatoração completa do código inicial referente ao core da IA.  

---------------------------------------------------------------------------------------------------
  
> ### 🤖 **Como Utilizar o Chatbot:**  
> Esta seção explica, de forma simples e objetiva, como interagir com o chatbot jurídico desenvolvido:   

🟣 No Telegram pesquise pelo bot:        
<img src="assets/localiza-bot.PNG" alt="Pesquisando Bot" width="250"></br>   

🟣 Saudação inicial:     
<img src="assets/saudacao-bot.PNG" alt="Saudação Bot" width="450"></br>         

🟣 Recuperando documento pelo número de processo:       
<img src="assets/recupera_doc-bot.PNG" alt="Busca Processo Bot" width="450"></br>    

---------------------------------------------------------------------------------------------------

> ### 👨‍💻 **Desenvolvedores:**  
<!-- Developers Table -->
<table>

  <tr>
      <td><a href="https://www.linkedin.com/in/emillysalmeida/"><img src="assets/developer-emilly.png" alt="Emilly Almeida" width="140"/></a><br><b>Emilly Almeida</b></td>  
      <td><a href="https://www.linkedin.com/in/guilherme-luca-650b0233a/"><img src="assets/developer-guilherme.png" alt="Guilherme Silva" width="140"/></a><br><b>Guilherme Silva</b></td>  
      <td><a href="https://www.linkedin.com/in/victor-fernando-de-souza-munk-aa33b530b/"><img src="assets/developer-victor.png" alt="Victor Munk" width="140"/></a><br><b>Victor Munk</b></td>  
      <td><a href="https://www.linkedin.com/in/william-santos-194a76131/"><img src="assets/developer-william.png" alt="William Santos" width="140"/></a><br><b>William Santos</b></td>     
  </tr>

</table>    