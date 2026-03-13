from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi_clerk_auth import ClerkConfig, ClerkHTTPBearer, HTTPAuthorizationCredentials
import uvicorn
import openai
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Business-Idea-Genarator")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

clerk_config = ClerkConfig(jwks_url=os.getenv("CLERK_JWKS_URL"))
clerk_gurd = ClerkHTTPBearer(config=clerk_config)

@app.get('/health')
def health():
    return {"messasge": "ok"}


@app.get("/api/generate")
def generate(cred: HTTPAuthorizationCredentials = Depends(clerk_gurd)):
    
    print(cred)
    user_id = cred.decoded["sub"]
    # We now know which user is making the request! 
    # You could use user_id to:
    # - Track usage per user
    # - Store generated ideas in a database
    # - Apply user-specific limits or customization
    subscription_plan = creds.decoded.get("subscription", "free")
    if subscription_plan == "premium_subscription":
        # Unlimited or high limit
        pass
    else:
        # Limited access
        return []

    client = openai.OpenAI()  
    message = [ 
            {"role": "user", "content": "give me some new Sass Agent Ideas"} 
        ] 
    stream  = client.chat.completions.create( 
        model="openai.gpt-oss-120b", 
        messages=message,
        stream=True,
    )  
    def event_stream():
        for chunk in stream:
            text = chunk.choices[0].delta.content
            if text:
                yield f"data: {text}\n\n"

    headers = {
        "Cache-Control": "no-cache, no-transform",
        "X-Accel-Buffering": "no",
        "Connection": "keep-alive",
    }
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers=headers,
    )



if __name__ == "__main__":
    uvicorn.run(app=app,host="0.0.0.0",port=8000)
