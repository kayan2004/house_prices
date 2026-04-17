from fastapi import FastAPI
from routers.llm import router as llm_router    
app = FastAPI()

app.include_router(llm_router)
@app.get('/health')
def get_health():
    return {'status': 'ok'}
