from __future__ import annotations
import re, time, sqlite3
from pathlib import Path

try:
    import duckdb  # type: ignore
except ImportError:  # Lightweight fallback for environments without DuckDB.
    duckdb = None

DANGEROUS = re.compile(r'\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|copy|attach|detach)\b', re.I)

class SQLGuardError(ValueError):
    pass

class TextToSQL:
    def __init__(self, path='runtime/shop.duckdb'):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.backend = 'duckdb' if duckdb is not None else 'sqlite-fallback'
        self.con = duckdb.connect(str(self.path)) if duckdb is not None else sqlite3.connect(str(self.path))
        self.seed()

    def seed(self):
        self.con.execute('create table if not exists customers(customer_id integer,name varchar,country varchar)')
        self.con.execute('create table if not exists orders(order_id integer,customer_id integer,order_date date,status varchar,total double)')
        if self.con.execute('select count(*) from customers').fetchone()[0] == 0:
            self.con.executemany('insert into customers values(?,?,?)', [(1,'Aisha','Pakistan'),(2,'Omar','UAE'),(3,'Sara','Pakistan')])
            self.con.executemany('insert into orders values(?,?,?,?,?)', [(101,1,'2026-01-05','paid',120),(102,1,'2026-02-10','refunded',40),(103,2,'2026-02-11','paid',250),(104,3,'2026-03-01','paid',90)])
            if self.backend != 'duckdb':
                self.con.commit()

    def schema(self):
        out = {}
        if self.backend == 'duckdb':
            tables = [r[0] for r in self.con.execute("select table_name from information_schema.tables where table_schema='main'").fetchall()]
        else:
            tables = [r[0] for r in self.con.execute("select name from sqlite_master where type='table'").fetchall()]
        for table in tables:
            out[table] = [{'name': r[1], 'type': r[2]} for r in self.con.execute(f'pragma table_info({table})').fetchall()]
        return out

    def generate(self, q):
        x = q.lower().strip()
        if 'revenue' in x and not any(k in x for k in ['paid','gross','net']):
            return {'clarification':['paid revenue','gross order value'],'sql':None,'confidence':0.35}
        if any(k in x for k in ['delete','drop','remove all','update']): sql=q
        elif 'top customer' in x or ('customer' in x and 'highest' in x): sql="select c.name, sum(o.total) as revenue from orders o join customers c on c.customer_id=o.customer_id where o.status='paid' group by c.name order by revenue desc limit 10"
        elif 'revenue' in x and 'country' in x: sql="select c.country, sum(o.total) as revenue from orders o join customers c on c.customer_id=o.customer_id where o.status='paid' group by c.country order by revenue desc limit 1000"
        elif 'revenue' in x: sql="select sum(total) as paid_revenue from orders where status='paid' limit 1000"
        elif 'order' in x and 'count' in x: sql='select status, count(*) as order_count from orders group by status order by order_count desc limit 1000'
        elif 'customers' in x and 'pakistan' in x: sql="select * from customers where country='Pakistan' limit 1000"
        else: sql='select * from orders order by order_date desc limit 100'
        return {'sql':sql,'confidence':0.82,'tables':['orders']+(['customers'] if 'customers' in sql else [])}

    def guard(self, sql):
        if DANGEROUS.search(sql) or not re.match(r'^\s*(select|with|explain)\b', sql, re.I):
            raise SQLGuardError('Only read-only SELECT queries are allowed.')
        if len(re.findall(r'\bselect\b', sql, re.I)) > 4:
            raise SQLGuardError('Query nesting exceeds the configured limit.')
        if 'limit' not in sql.lower():
            sql = sql.rstrip(';') + ' LIMIT 1000'
        return sql

    def backtranslate(self, sql):
        s = sql.lower(); parts=[]
        if 'sum(' in s: parts.append('total revenue')
        if 'count(' in s: parts.append('counts')
        if 'group by' in s: parts.append('grouped results')
        if 'customers' in s: parts.append('customers')
        if 'orders' in s: parts.append('orders')
        return 'Question about ' + ', '.join(parts)


    def alternate_sql(self, q, primary):
        x=q.lower()
        if 'revenue' in x and 'customer' not in x:
            return "select sum(case when status='paid' then total else 0 end) as paid_revenue from orders limit 1000"
        if 'customer' in x and ('highest' in x or 'top' in x):
            return "with totals as (select customer_id,sum(total) revenue from orders where status='paid' group by customer_id) select c.name,t.revenue from totals t join customers c on c.customer_id=t.customer_id order by t.revenue desc limit 10"
        return None

    def query(self, q):
        generated = self.generate(q)
        if not generated.get('sql'):
            return generated
        sql = self.guard(generated['sql'])
        start = time.perf_counter()
        cursor = self.con.execute(sql)
        columns = [x[0] for x in cursor.description]
        raw_rows = cursor.fetchall()
        rows = [dict(zip(columns, row)) for row in raw_rows]
        alternate = self.alternate_sql(q, sql)
        agreement = None
        if alternate:
            alt_cursor = self.con.execute(self.guard(alternate))
            alt_columns = [x[0] for x in alt_cursor.description]
            alt_rows = [dict(zip(alt_columns, row)) for row in alt_cursor.fetchall()]
            # Compare values rather than exact SQL text, allowing different valid query plans.
            agreement = rows == alt_rows or [tuple(r.values()) for r in rows] == [tuple(r.values()) for r in alt_rows]
        elapsed = (time.perf_counter()-start)*1000
        q_words=set(re.findall(r'[a-z]+',q.lower())); back_words=set(re.findall(r'[a-z]+',self.backtranslate(sql).lower()))
        alignment=len(q_words & back_words)/(len(q_words) or 1)
        sanity=1.0 if len(rows)<=1000 else .2
        multi = 1.0 if agreement is True else .5 if agreement is None else 0.0
        confidence=round(.35*generated['confidence']+.25*min(1,alignment*3)+.2*sanity+.2*multi,3)
        return {'question':q,'sql':sql,'alternate_sql':alternate,'multi_query_agreement':agreement,'explanation':self.backtranslate(sql),'columns':columns,'rows':rows,'row_count':len(rows),'execution_ms':round(elapsed,2),'confidence':confidence,'backend':self.backend,'signals':{'generation':generated['confidence'],'alignment':round(alignment,3),'sanity':sanity,'multi_query':multi}}

def health_summary():
    return {'status':'ok','project':'Guarded Text-to-SQL'}
