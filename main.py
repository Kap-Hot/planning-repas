import itertools
import json
from collections import Counter
from constraint import Problem

try:
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
except FileNotFoundError:
    print("ERREUR: Le fichier 'config.json' est manquant.")
    exit()

people = config["people"]
avaibility = config["avaibility"]
nbr_weeks = config["weeks"]
diver_weight = config["diversification"]
days = config["days"]


def max_once_per_week(pair_lun, pair_mar, pair_mer, pair_jeu):
    people_this_week = []
    people_this_week.extend(pair_lun)
    people_this_week.extend(pair_mar)
    people_this_week.extend(pair_mer)
    people_this_week.extend(pair_jeu)

    return len(people_this_week) == len(set(people_this_week))


def week_cost(week, person_ctr, pair_ctr):
    person_cost = 0
    pair_cost = 0

    for _, (p1, p2) in week.items():
        person_cost += person_ctr[p1] + person_ctr[p2]
        sorted_pair = tuple(sorted((p1, p2)))
        pair_cost += pair_ctr[sorted_pair]

    return person_cost + (pair_cost * diver_weight)


problem = Problem()

domain = {}

for day in days:
    people_available = [p for p in people if day in avaibility.get(p, [])]

    pairs = list(itertools.combinations(people_available, 2))

    domain[day] = [p for p in pairs]

    problem.addVariable(day, domain[day])

if len(people) >= 2 * len(days):
    problem.addConstraint(max_once_per_week, days)
solutions = problem.getSolutions()

if not solutions:
    print("Aucune solution trouvée avec ces contraintes !")
    exit(1)

print(f"Nombre de plannings possibles : {len(solutions)}\n")
planning = []
pool = list(solutions)
person_counters = Counter({person: 0 for person in people})
pair_counters = Counter()

for i in range(nbr_weeks):
    if not pool:
        pool = list(solutions)

    best_week = min(
        pool, key=lambda week: week_cost(week, person_counters, pair_counters)
    )

    planning.append(best_week)
    pool.remove(best_week)

    for _, (p1, p2) in best_week.items():
        person_counters[p1] += 1
        person_counters[p2] += 1

        sorted_pair = tuple(sorted((p1, p2)))
        pair_counters[sorted_pair] += 1


for i, week_plan in enumerate(planning, start=1):
    print(f"--- Semaine {i} ---\n")
    for day, (p1, p2) in week_plan.items():
        print(f"\t{day}: {p1} et {p2}")
    print()

print("Nombre de participations par personne :")
for person, count in person_counters.items():
    print(f"\t{person}: {count} fois")

print("\nNombre de participations par paire :")
for pair, count in pair_counters.most_common():
    if count > 0:
        print(f"\t{pair[0]} et {pair[1]} : {count} fois")
