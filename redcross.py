import numpy as np
from scipy.optimize import linprog


def optimize_red_cross_logistics():
    """Solves the minimum-cost emergency relief distribution problem

    from supply warehouses to affected disaster zones.
    """
    # 1. DEFINE SUPPLY HUBS (Available units of relief kits)
    # Example: Nairobi Hub, Mombasa Hub, Kisumu Hub
    hubs = ["Nairobi Hub", "Mombasa Hub", "Kisumu Hub"]
    supply = [500, 700, 400]  # Total available = 1,600 kits

    # 2. DEFINE DISASTER ZONES (Minimum required units)
    zones = ["Zone A (Floods)", "Zone B (Drought)", "Zone C (Conflict)"]
    demand = [600, 500, 400]  # Total needed = 1,500 kits

    # 3. TRANSPORT COST PER KIT (Rows = Hubs, Columns = Zones)
    # Represents fuel, security, and road difficulty costs
    cost_matrix = [,  # Costs from Nairobi to Zone A, B, C,  # Costs from Mombasa to Zone A, B, C,  # Costs from Kisumu to Zone A, B, C
    ]

    # Flatten the cost matrix for the solver
    c = np.array(cost_matrix).flatten()

    num_hubs = len(hubs)
    num_zones = len(zones)

    # 4. SUPPLY CONSTRAINTS (Shipments from each hub <= Hub Supply)
    A_ub = []
    b_ub = []
    for i in range(num_hubs):
        row = [0] * (num_hubs * num_zones)
        for j in range(num_zones):
            row[i * num_zones + j] = 1
        A_ub.append(row)
        b_ub.append(supply[i])

    # 5. DEMAND CONSTRAINTS (Shipments to each zone >= Zone Demand)
    # Note: linprog uses <=, so we multiply demand constraints by -1
    for j in range(num_zones):
        row = [0] * (num_hubs * num_zones)
        for i in range(num_hubs):
            row[i * num_zones + j] = -1
        A_ub.append(row)
        b_ub.append(-demand[j])

    # 6. SOLVE THE OPTIMIZATION PROBLEM
    result = linprog(c, A_ub=A_ub, b_ub=b_ub, method="highs")

    # 7. OUTPUT THE DISPATCH PLAN
    if result.success:
        print("=== OPTIMAL RED CROSS DISPATCH PLAN ===")
        print(f"Total Minimum Logistics Cost: ${result.fun:,.2f}\n")

        shipments = result.x.reshape((num_hubs, num_zones))
        for i, hub in enumerate(hubs):
            for j, zone in enumerate(zones):
                units = round(shipments[i][j])
                if units > 0:
                    print(f"Send {units:>4} kits from {hub} ---> {zone}")
    else:
        print(
            "Optimization failed: Total demand may exceed available supply."
        )


if __name__ == "__main__":
    optimize_red_cross_logistics()
