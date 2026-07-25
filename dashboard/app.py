import streamlit as st
from guarded_sql.core import TextToSQL,SQLGuardError
st.title('Guarded Text-to-SQL'); e=TextToSQL(); q=st.text_input('Ask the database')
if q:
 try:
  r=e.query(q); st.json(r.get('signals',{})); st.code(r.get('sql') or 'Clarification required','sql'); st.dataframe(r.get('rows',[]));
  if r.get('clarification'): st.warning(r['clarification'])
 except SQLGuardError as x: st.error(str(x))
