
def plan(b):
    need=["what","who","where","cost","price","marketing"]; miss=[k for k in need if not b.get(k)]
    if miss: return {"complete":False,"next_question":miss[0]}
    cost,price=float(b["cost"]),float(b["price"])
    return {"complete":True,"idea":b["what"],"customer":b["who"],"pricing":{"price":price,"profit_per_item":price-cost,"warning":"Price is below cost." if price<=cost else None},
            "marketing":b["marketing"],"actions_30_days":[f"Week 1: make 3 samples of {b['what']}",f"Week 2: show them to 5 people like {b['who']}",f"Week 3: start selling at {b['where']}","Week 4: count sales, ask feedback, adjust price"]}
