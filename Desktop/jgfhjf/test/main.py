import os
from dotenv import load_dotenv
from langchain_community.llms import Ollama
from langchain_groq import ChatGroq
from fastapi.responses import StreamingResponse

load_dotenv()

app = FastAPI()

# Hybrid Model Selection
# Uses Groq (Cloud) if API Key is present, otherwise falls back to Local Ollama
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if GROQ_API_KEY:
    llm = ChatGroq(model_name="llama-3.1-70b-versatile", groq_api_key=GROQ_API_KEY)
    print("Using Cloud LLM: Groq (Llama 3.1 70B)")
else:
    llm = Ollama(model="phi3:latest")
    print("Using Local LLM: Ollama (Phi-3)")

@app.api_route("/chat", methods=["GET", "POST"])
async def chat(query: str):
    """
    Streaming Chat endpoint.
    Automatically switches between Cloud (Groq) and Local (Ollama).
    """
    def stream_response():
        try:
            # ChatGroq uses .stream(), Ollama (LangChain Community) uses .stream()
            for chunk in llm.stream(query):
                # ChatGroq yields objects, Ollama yields strings
                content = chunk.content if hasattr(chunk, 'content') else str(chunk)
                yield content
        except Exception as e:
            yield f"Error: {str(e)}"

    return StreamingResponse(stream_response(), media_type="text/plain")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
