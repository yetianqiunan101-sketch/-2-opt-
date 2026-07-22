`python
import math
import random
from typing import List, Tuple

class Location:
    def __init__(self, name: str, x: float, y: float, demand: float):
        self.name = name
        self.x = x
        self.y = y
        self.demand = demand  # 配送量（重量 or 容積）

class Vehicle:
    def __init__(self, vehicle_id: int, capacity: float, fixed_cost: float, cost_per_km: float):
        self.vehicle_id = vehicle_id
        self.capacity = capacity
        self.fixed_cost = fixed_cost      # 車両1台あたりの固定費（人件費・車両費など）
        self.cost_per_km =cost_per_km    # 1kmあたりの走行コスト

def calculate_distance(loc1: Location, loc2: Location) -> float:
    return math.sqrt((loc1.x - loc2.x) ** 2 + (loc1.y - loc2.y) ** 2)

class LogisticsSolver:
    def __init__(self, depot: Location, customers: List[Location], vehicle_spec: Vehicle):
        self.depot = depot
        self.customers = customers
        self.vehicle_spec = vehicle_spec

    def _evaluate_routes(self, routes: List[List[Location]]) -> float:
        """総コスト = (車両固定費 × 台数) + (全走行距離 × 走行単価)"""total_cost = len(routes) * self.vehicle_spec.fixed_cost
        total_distance = 0.0

        for route in routes:
            current = self.depot
            for customer in route:
                total_distance += calculate_distance(current, customer)
                current = customer
            total_distance += calculate_distance(current, self.depot) # デポへ帰還

        total_cost += total_distance * self.vehicle_spec.cost_per_km
        return total_cost

    def build_initial_routes(self) -> List[List[Location]]:
        """積載制限を考慮した貪欲法（Greedy）による初期ルート構築"""
        unvisited = self.customers.copy()
        routes = []
while unvisited:
            current_route = []
            current_load = 0.0
            current_loc = self.depot

            while unvisited:
                # 訪問可能（積載容量を超えない）な一番近い顧客を探す
                feasible = [c for c in unvisited if current_load + c.demand <= self.vehicle_spec.capacity]
                if not feasible:
                    break
                
                next_customer = min(feasible, key=lambda c: calculate_distance(current_loc, c))
                current_route.append(next_customer)
                current_load += next_customer.demandcurrent_loc = next_customer
                unvisited.remove(next_customer)

            routes.append(current_route)
        return routes

    def optimize_2opt(self, routes: List[List[Location]], iterations: int = 500) -> List[List[Location]]:
        """2-opt（ルート交差の解消アルゴリズム）による局所探索改善"""
        best_routes = [r.copy() for r in routes]
        best_cost = self._evaluate_routes(best_routes)

        for _ in range(iterations):
            # ランダムに1つのルートを選んで交差を解く
            route_idx = random.randint(0, len(best_routes) - 1)
            route = best_routes[route_idx]
            if len(route) < 4:
                continue

            i, j = sorted(random.sample(range(len(route)), 2))
            # ルートの一部を反転（交差を解消）
            new_route = route[:i] + route[i:j+1][::-1] + route[j+1:]
            
            temp_routes = [r.copy() for r in best_routes]
            temp_routes[route_idx] = new_route
            
            new_cost = self._evaluate_routes(temp_routes)
            if new_cost < best_cost:best_cost = new_cost
                best_routes = temp_routes

        return best_routes

# --- 動作確認テスト ---
if __name__ == "__main__":
    # 拠点の定義（例: 物流センター）
    depot_center = Location("物流センター", x=50, y=50, demand=0)

    # 15か所の配送先顧客（ランダム配置・配送リクエスト付き）
    random.seed(42)
    customer_list = [
        Location(f"店舗_{i+1}", x=random.uniform(0, 100), y=random.uniform(0, 100), demand=random.randint(10, 30))
        for i in range(15)
    ]
# 車両スペック（最大積載量 60、1台あたり固定費 15,000円、1kmあたり走行費 150円）
    truck_spec = Vehicle(vehicle_id=1, capacity=60, fixed_cost=15000, cost_per_km=150)

    solver = LogisticsSolver(depot=depot_center, customers=customer_list, vehicle_spec=truck_spec)

    # 初期配車ルート（貪欲法）
    initial_routes = solver.build_initial_routes()
    initial_cost = solver._evaluate_routes(initial_routes)

    # 2-opt アルゴリズムで最適化
    optimized_routes = solver.optimize_2opt(initial_routes, iterations=2000)
    optimized_cost = solver._evaluate_routes(optimized_routes)# 結果表示
    print("=== 物流コスト最適化シミュレーション ===")
    print(f"【最適化前】必要車両数: {len(initial_routes)}台 / 推定総コスト: {initial_cost:,.0f}円")
    print(f"【最適化後】必要車両数: {len(optimized_routes)}台 / 推定総コスト: {optimized_cost:,.0f}円")
    print(f"【削減効果】コスト削減額: {initial_cost - optimized_cost:,.0f}円 ({(1 - optimized_cost/initial_cost)*100:.1f}% 削減)\n")

    for idx, r in enumerate(optimized_routes, 1):
        names = " -> ".join([c.name for c in r])
        load = sum([c.demand for c in r])
        print(f"トラック{idx} (積載量: {load}/{truck_spec.capacity}): 物流センター -> {names} -> 物流センター")

```
