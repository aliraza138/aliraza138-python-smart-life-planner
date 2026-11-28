from database.db import connect,init_db
from services.web_budget_service import create_budget,get_budget

def test_sqlite_storage_persists_and_scopes_user(db_path,user_id):
 bid=create_budget(db_path,user_id,"2026-08","Home & Kitchen",45000)
 with connect(db_path) as c: assert c.execute("SELECT COUNT(*) FROM budgets WHERE id=?",(bid,)).fetchone()[0]==1
 assert get_budget(db_path,user_id,"2026-08")["budget"]["total_available"]==45000
 assert get_budget(db_path,9999,"2026-08") is None

def test_database_initialization_is_idempotent(tmp_path):
 p=tmp_path/"db.sqlite"; init_db(p); init_db(p)
 with connect(p) as c: assert c.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]>=5
