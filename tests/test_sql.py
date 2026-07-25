import pytest
from guarded_sql.core import TextToSQL,SQLGuardError

def test_query(tmp_path):
 e=TextToSQL(tmp_path/'x.duckdb'); r=e.query('What is paid revenue?'); assert r['row_count']==1; assert r['confidence']>0

def test_guard_blocks_write(tmp_path):
 e=TextToSQL(tmp_path/'x.duckdb')
 with pytest.raises(SQLGuardError): e.guard('DELETE FROM orders')

def test_ambiguity(tmp_path):
 e=TextToSQL(tmp_path/'x.duckdb'); assert e.query('What is revenue?').get('clarification')
