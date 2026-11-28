class FeasibilityChecker:
    def classify(self, total, budget):
        if total < budget: return 'Within Budget'
        if total == budget: return 'Exactly Within Budget'
        return 'Over Budget'

    def check(self, costs, budget):
        status = self.classify(costs['total'], budget)
        return {'status': status, 'balance': budget - costs['total'], 'shortage': max(0, costs['total'] - budget)}
