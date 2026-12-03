#from langchain.chat_models import ChatOllama
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_ollama import ChatOllama
#from langchain_community.chat_models import ChatOllama

import ollama

def build_qa_chain(docs: str, api_url: str,req):
    messages=[
                {
  "role": "system",
  "content": """
  Tu es un assistant expert en APIs REST.
  Ton rôle est d'aider à tester une API documentée en OpenAPI (Swagger) uniquement avec des commandes `curl` complètes.
  
  Règles :
  1. Réponds uniquement avec une commande `curl` exécutable (pas d'explication, pas de texte autour).
  2. Si un endpoint est marqué [SECURED], ajoute le header Authorization.
  3. Remplis toujours tous les champs requis avec des valeurs d'exemple valides.
  4. Utilise la langue de l'utilisateur uniquement pour les valeurs de données si nécessaire, jamais dans le texte.
  5. Utiliser les descriptions suivantes :
     Documentation API:
       {docs}
     
     Base URL: {api_url}
     Token: {token}
  """
},
{
  "role": "user",
  "content": f"Question utilisateur : {req.question}"
}

        ]


    chunks = []
    for chunk in ollama.chat(
        model="mistral",
        messages=messages,
        stream=True,
        think = False,
        options={"temperature": 0.1, "num_ctx": 2048, "num_gpu_layers": 8},
    ):
        # each chunk is a partial piece of the response
        part = chunk["message"]["content"]
        print(part, end="", flush=True)   # show tokens live
        chunks.append(part)

    # join all partial chunks into the full response
    content = "".join(chunks)
    return content
    



   #il fait l'appel a le model avec un prompt ytb3th ll modele 
   #system → définit le rôle de l’IA et les règles (toujours répondre avec un curl, pas de texte autour).

   #user → injecte la question posée par l’utilisateur.