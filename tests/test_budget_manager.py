import pytest
from services.web_budget_service import create_budget,get_budget,add_category,update_category,delete_category,record_expense,update_expense,delete_expense

def test_create_and_summary_defaults(db_path,user_id):
 bid=create_budget(db_path,user_id,"2026-11","Home & Kitchen",100000)
 s=get_budget(db_path,user_id,"2026-11")
 assert bid and len(s["categories"])==11
 assert s["actual_total"]==0 and s["remaining"]==100000

def test_expense_add_update_delete_and_savings(db_path,user_id):
 bid=create_budget(db_path,user_id,"2026-11","Personal Finance",100000)
 s=get_budget(db_path,user_id,"2026-11"); category=s["categories"][0]
 record_expense(db_path,bid,category["id"],2000,"Test purchase","2026-11-20","exp-1")
 s=get_budget(db_path,user_id,"2026-11"); assert s["actual_total"]==2000
 update_expense(db_path,"exp-1",category["id"],3000,"Updated","2026-11-21")
 assert get_budget(db_path,user_id,"2026-11")["actual_total"]==3000
 delete_expense(db_path,"exp-1"); assert get_budget(db_path,user_id,"2026-11")["actual_total"]==0

def test_category_management_and_protect_used_category(db_path,user_id):
 bid=create_budget(db_path,user_id,"2026-12","Home & Kitchen",50000)
 add_category(db_path,bid,"Custom",5000)
 s=get_budget(db_path,user_id,"2026-12"); c=next(x for x in s["categories"] if x["name"]=="Custom")
 update_category(db_path,c["id"],"Updated Custom",8000)
 assert next(x for x in get_budget(db_path,user_id,"2026-12")["categories"] if x["name"]=="Updated Custom")["planned_amount"]==8000
 delete_category(db_path,c["id"])
 assert not any(x["name"]=="Updated Custom" for x in get_budget(db_path,user_id,"2026-12")["categories"])
 c2=get_budget(db_path,user_id,"2026-12")["categories"][0]
 record_expense(db_path,bid,c2["id"],100,"used category","2026-12-01","used-1")
 with pytest.raises(ValueError): delete_category(db_path,c2["id"])

def test_invalid_expenses_and_missing_updates(db_path,user_id):
 bid=create_budget(db_path,user_id,"2026-10","Home & Kitchen",25000); c=get_budget(db_path,user_id,"2026-10")["categories"][0]
 with pytest.raises(ValueError): record_expense(db_path,bid,c["id"],0,"Bad","2026-10-03","bad")
 with pytest.raises(ValueError): record_expense(db_path,bid,c["id"],100,"Bad","bad-date","bad2")
 with pytest.raises(ValueError): update_expense(db_path,"missing",c["id"],10,"x","2026-10-02")
 record_expense(db_path,bid,c["id"],20,"valid","2026-10-03","cross-date")
 with pytest.raises(ValueError): update_expense(db_path,"cross-date",c["id"],30,"wrong month","2026-11-02")
 with pytest.raises(ValueError): delete_expense(db_path,"missing")

def test_planned_actual_overspend_and_unallocated(db_path,user_id):
 bid=create_budget(db_path,user_id,"2026-09","Home & Kitchen",50000); s=get_budget(db_path,user_id,"2026-09")
 c=s["categories"][0]; add_category(db_path,bid,"Planned",1000)
 record_expense(db_path,bid,c["id"],1500,"overspend","2026-09-01","id-overspend")
 s=get_budget(db_path,user_id,"2026-09")
 assert s["overspending_categories"] and s["unallocated"]==49000
