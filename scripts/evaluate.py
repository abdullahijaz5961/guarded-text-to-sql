from guarded_sql.core import TextToSQL,SQLGuardError
e=TextToSQL(); cases=['What is paid revenue?','Show order count by status','Which customer has highest revenue?']
for q in cases: print(q,e.query(q)['confidence'])
try:e.query('DELETE FROM orders')
except SQLGuardError: print('guardrail: PASS')
