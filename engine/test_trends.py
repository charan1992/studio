#!/usr/bin/env python3
"""python3 test_trends.py: the idea filter, offline."""
import trends as t

tr = ["malik nabers", "cold weather advisory", "valencia marathon 2026"]
used = ["A stray dog waits every morning at a bus stop for a girl who moved away"]
ideas = [{"idea": "Malik Nabers saves a puppy"},                                  # names a real person -> out
         {"idea": "A soldier dies in the war"},                                   # unsafe -> out
         {"idea": "A stray dog waits every morning at the bus stop for a girl who moved away"},  # near-copy -> out
         {"idea": "An old runner's dog finishes the city marathon beside him in the freezing rain"}]
assert t.pick(ideas, tr, used) == ideas[3]["idea"], t.pick(ideas, tr, used)
assert t.pick(ideas[:3], tr, used) is None
print("trends ok")
