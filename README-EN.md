<img align="center" src="assets/banner_squad-3.PNG" alt="Banner Squad 3" width="1000">   

                                                        LEGAL RAG CHATBOT

This project ia a legal chatbot based on RAG (Retrieval-Augmented Generation), running on an Amazon EC2 instance and integrated with Amazon Bedrock for text generation. The system allows users to query a collection of legal documents stored in an Amazon S3 bucket via Telegram.

* To access the **Portuguese** version of this document [click here](./README.md).
* Access the chatbot on [Telegram](https://t.me/LegalChatbotSquad3_bot).
  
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
  <img src="assets/arquitetura.gif" alt="Architecture" width="860"/>  
  <p>Application Architecture</p>  
</div>  

> ### **📁 Folder and File Structure:**  
> The repository is organized to keep the code clean, modular and easy to navigate. The main folders set apart visual assets, chatbot core and the dataset used in processing. Essential files such as documentation and dependencies remain at the project root, ensuring a simple and efficient structure for development, maintenance and future extensions:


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

> ### 🛠️ **Project Development:**
> The environment was made on a EC2 instance, including dependency installations, AWS access configuration and pipeline exectution. Then, the RAG flow (Retrieval-Augmented Generation) was fully implemented involving:

🟣 Extraction and processing of legal documents uploaded to the S3 bucket.  
🟣 Embedding generation using the **amazon.titan-embed-text-v2:0** model.  
🟣 Indexing of vector representations in the ChromaDB vector database.
🟣 Settings of the retrieval chain integrating semantic search + response generation.  
🟣 Implementation of the chatbot via the Telegram API, enabling direct user interaction.    

> For the text generation and comprehension was used the **us.amazon.nova-micro-v1:0** model from Bedrock.

> ### ☁️ **Cloud Infrastructure:** 
> The development of the Legal RAG Chatbot was structured to ensure fluid integration across all AWS components. The project runs on an Amazon EC2 instance responsible for orchestrating the entire pipeline - from receiving messages in Telegram to querying documents stored in Amazon S3.  
>
> * IAM Role created with the required permissions: **BedrockLangChainEC2Role**  
> * The following tags were applied across AWS tools:
>
>    🟣 Key: Project | Value: Projeto-4    
>    🟣 Key: Squad | Value: Squad-3  
>    🟣 Key: Class | Value: AI-T1-JUL-25           

<!-- EC2 settings -->
<details>
<summary><strong>EC2 Setup:</strong></summary><br>

<div align="center"> 
<img src="assets/instance.png" alt="Instance" width="850">  
<p><strong>👉🏼Instance: legal-rag-chatbot-ec2</strong></p>  
</div>

* *Virtual Machine:* Amazon Linux 2023 kernel-6.1 AMI.  
🟢 Access to the machine made via SSH.  
🟢 The executing code on the EC2 instance was cloned from this repository.<br>

<div align="center"> 
<img src="assets/virtual-machine.png" alt="Linux Virtual Machine" width="700">
</div>   

* *Security Group:* legal-rag-chatbot-group.  
* *Instance Type:* t2.micro

</details>

<!-- S3 settings -->
<details>
<summary><strong>S3 Bucket:</strong></summary><br>

<div align="center">  
<img src="assets/bucket.png" alt="S3 Bucket" width="850">   
<p><strong>👉🏼Bucket: legal-rag-chatbot-squad3 <br> 👉🏼Dataset path: s3://legal-rag-chatbot-squad3/dataset/</strong></p>  
</div>

</details>

<!-- API Gateway -->
<details>
<summary><strong>API Gateway:</strong></summary><br>

🟢 The POST /webhook route was created to receive requests sent by the Telegram bot. The route is integrated with the backend (FastAPI running on EC2), allowing incoming messages to be processed by the chatbot:

<div align="center">   
  <img src="assets/api-routes.png" alt="API Route" width="850">   
  <p><strong>👉🏼API: legal-rag-chatbot-api <br> 👉🏼Route: POST /webhook</strong></p>  
</div>

🟢 The image shows the stage that automatically exposes the public Invoke URL used by Telegram to send webhook updates. The stage also displays the active deployment, ensuring that changes made to the API are published without requiring manual deployment:

<div align="center">   
  <img src="assets/api-stages.PNG" alt="API Stage" width="850">   
  <p><strong>👉🏼Stage: $default</strong></p>  
</div>

</details>

<!-- CloudWatch Logs -->
<details>
<summary><strong>CloudWatch:</strong></summary><br>

🟢 The image shows the log group created in Amazon CloudWatch Logs, where all application logs are stored. There are two main streams:

* uvicorn-logs – logs from the FastAPI server.  
* app-logs – application logs including requests, responses, and possible errors.

These logs help monitor chatbot behavior, diagnose issues and track events in real time.

<div align="center">   
  <img src="assets/cloudwatch.PNG" alt="CloudWatch Logs" width="850">   
  <p><strong>👉🏼Log group: ChatbotJuridico-Sprint7-8</strong></p>  
</div>

</details>

---------------------------------------------------------------------------------------------------

> ### ⚠️ **Challenges Faced:**    
> During the development of the project, some challenges were faced:  

* *Security and IAM:*  
🟣 IAM permissions, EC2/S3 communication, CloudWatch logging and Bedrock settings required careful attention. Each service needed the least necessary permissions to maintain security and functionality.

* *Integration – EC2 > Telegram Webhook > API Gateway:*  
🟣 Setting the Telegram webhook to communicate with the application running on EC2 was one of the greatest challenges. Telegram requires a public HTTPS endpoint, so API Gateway was used as an intermediary to receive the webhook and forward it to the EC2.

* *RAG System Adjustments:*  
🟣 Adjusts were made for chunking, context window size and number of documents returned during retrieval.

* *Hallucination Prevention in the Chatbot:*  
🟣 Adjusted prompt templates to ensure the model answered only based on RAG sources.  
🟣 Implemented fallback behavior when no relevant document was found.  
🟣 Anti-hallucination prompt fully rebuilt.  
🟣 Complete refactor of the first implemented core AI code.

---------------------------------------------------------------------------------------------------
  
> ### 🤖 **How to Use the Chatbot:**  
> This section explains in a simple and objective way how to interact with the legal chatbot:

🟣 Search for the bot on Telegram:  
<img src="assets/localiza-bot.PNG" alt="Searching Bot" width="250"></br>

🟣 Initial greeting:  
<img src="assets/saudacao-bot.PNG" alt="Greeting Bot" width="450"></br>

🟣 Retrieving documents by legal case number:  
<img src="assets/recupera_doc-bot.PNG" alt="Case Search Bot" width="450"></br>

---------------------------------------------------------------------------------------------------
  
> ### 👨‍💻 **Developers:**  
<!-- Developers Table -->
<table>

  <tr>
      <td><a href="https://www.linkedin.com/in/emillysalmeida/"><img src="assets/developer-emilly.png" alt="Emilly Almeida" width="140"/></a><br><b>Emilly Almeida</b></td>  
      <td><a href="https://www.linkedin.com/in/guilherme-luca-650b0233a/"><img src="assets/developer-guilherme.png" alt="Guilherme Silva" width="140"/></a><br><b>Guilherme Silva</b></td>  
      <td><a href="https://www.linkedin.com/in/victor-fernando-de-souza-munk-aa33b530b/"><img src="assets/developer-victor.png" alt="Victor Munk" width="140"/></a><br><b>Victor Munk</b></td>  
      <td><a href="https://www.linkedin.com/in/william-santos-194a76131/"><img src="assets/developer-william.png" alt="William Santos" width="140"/></a><br><b>William Santos</b></td>     
  </tr>

</table>  