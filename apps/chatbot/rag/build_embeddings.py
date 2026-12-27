from openai import OpenAI
from config import get_settings
from pathlib import Path
import os
import json
settings = get_settings()
address_knowledge_base = Path(__file__).parent / "knowledge_base.json"

client = OpenAI(
    base_url=settings.google_base_url,
    api_key=settings.google_api_key,
   
)

def get_embed(content):
        response = client.embeddings.create(
            model=settings.google_embed_model,
            input=content
        )
        return [item.embedding for item in response.data ]
if __name__=="__main__":
    chunks=[]
    def load_knowledge_base(address_knowledge_base):
        with open(address_knowledge_base,"r",encoding="utf-8") as f:
            return json.load(f);

    chunks=load_knowledge_base(address_knowledge_base)
    content=[]
    for chunk in chunks:
        keywords = ", ".join(chunk.get("keywords", []))
        text = f"Topic: {chunk.get('topic', '')}\nKeywords: {keywords}\n{chunk['content']}"
        content.append(text)

   
    vector=get_embed(content)
    def add_embed(chunks,vector):
        for chunk, vec in zip(chunks, vector):
            chunk["vector"]=vec

        return chunks

    final_chunks=add_embed(chunks,vector)

    def add_in_knowledge_base(final_chunks):
        with open(address_knowledge_base,"w",encoding="utf-8") as f:
            return json.dump(final_chunks,f,indent=4);

    final=add_in_knowledge_base(final_chunks)

