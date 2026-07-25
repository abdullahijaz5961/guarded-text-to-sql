import argparse,json
from .core import TextToSQL

def main():
 p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True); v=s.add_parser('serve'); v.add_argument('--host',default='127.0.0.1'); v.add_argument('--port',type=int,default=8608); q=s.add_parser('query'); q.add_argument('question'); s.add_parser('schema')
 a=p.parse_args(); e=TextToSQL()
 if a.cmd=='serve': import uvicorn; uvicorn.run('guarded_sql.api:app',host=a.host,port=a.port)
 elif a.cmd=='query': print(json.dumps(e.query(a.question),indent=2,default=str))
 else: print(json.dumps(e.schema(),indent=2))
