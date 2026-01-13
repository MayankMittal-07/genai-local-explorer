from fastapi import FastAPI
from langchain_community.llms import Ollama

app = FastAPI()
llm = Ollama(model="phi3:latest")

from fastapi.responses import StreamingResponse

@app.api_route("/chat", methods=["GET", "POST"])
async def chat(query: str):
    """
    Streaming Chat endpoint using local Ollama.
    """
    def stream_response():
        try:
            for chunk in llm.stream(query):
                yield chunk
        except Exception as e:
            yield f"Error: {str(e)}"

    return StreamingResponse(stream_response(), media_type="text/plain")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
