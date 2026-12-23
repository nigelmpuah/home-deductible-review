"""Deductible is applied separately to each covered loss."""
def payment(loss, deductible, cap=100000):
    return min(max(loss - deductible, 0), cap)

claims = [300, 2000]
paid = sum(payment(x,500) for x in claims)
retained = sum(claims) - paid
assert (paid,retained) == (1500,800)
assert payment(500,500) == 0
assert payment(150000,500) == 100000
assert payment(2000,1000) <= payment(2000,500)
assert round((600+80)/(1-0.15-0.05),2) == 850
print(f"Insurer pays {paid}. Customer pays {retained}. Required premium in pricing example is 850.")
