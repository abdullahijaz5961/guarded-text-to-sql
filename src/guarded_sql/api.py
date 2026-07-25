from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from .core import TextToSQL,SQLGuardError,health_summary
app=FastAPI(title='Guarded Text-to-SQL'); engine=TextToSQL()
class Query(BaseModel): question:str
@app.get('/health')
def health(): return health_summary()
@app.get('/v1/schema')
def schema(): return engine.schema()
@app.post('/v1/query')
def query(req:Query):
 try:return engine.query(req.question)
 except SQLGuardError as e: raise HTTPException(400,str(e))
