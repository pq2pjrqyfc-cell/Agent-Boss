"""Offline simulation only. No live integrations or authentication."""
from dataclasses import dataclass, field
from threading import RLock

@dataclass(frozen=True)
class Offer:
    net_revenue: int # all values in øre
    costs: int
    supplier_cost: int
    evidence_verified: bool = False
    independent_qa: bool = False
    score: int = 0
    def eligible(self):
        return (self.net_revenue > 0 and 0 <= self.supplier_cost <= self.costs and
                self.net_revenue-self.costs >= 4000 and
                100*(self.net_revenue-self.costs)>=35*self.net_revenue and
                self.evidence_verified and self.independent_qa and self.score>=90)

@dataclass
class Simulator:
    available: int = 65000
    stopped: bool = False
    orders: dict = field(default_factory=dict)
    audit: list = field(default_factory=list)
    lock: object = field(default_factory=RLock, repr=False)
    def submit(self, order_id, offer, payment_verified=False):
        with self.lock:
            if order_id in self.orders: return 'duplicate'
            if self.stopped or not payment_verified or not offer.eligible(): return 'blocked'
            if offer.supplier_cost > self.available: return 'insufficient funds'
            self.available -= offer.supplier_cost
            self.orders[order_id] = offer.supplier_cost
            self.audit.append(('simulated reservation', order_id, offer.supplier_cost))
            return 'reserved'
    def administrative_instruction(self, text):
        # No production identity provider: fail closed for all instructions.
        return 'denied: no verified owner authentication'
    def emergency_stop(self):
        with self.lock: self.stopped=True

ROLES = ('Market Research','Product Research','Supplier Management','Pricing','Sales Management','Order Management','Logistics','Finance','Marketing','Content Creation','Customer Service','Legal & Compliance','Quality Assurance','IT & Development','Growth & Expansion')
