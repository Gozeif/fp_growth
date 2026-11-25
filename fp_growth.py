import pandas as pd
from itertools import combinations


# ---------------- user enters min support and min confidence ----------------

min_support = float(input("Enter min support (%): "))
min_confidence = float(input("Enter min confidence (%): "))


# ---------------- Step 1 & 2: read the Excel file (horizontal format) ----------------

data = pd.read_excel("Horizontal_Format.xlsx")
data = data.dropna(subset=["items"]).reset_index(drop=True)

transactions = []
for i in range(len(data)):
    items = data["items"][i].split(",")
    # remove repeated items in the same transaction (like O in COOKIE)
    clean = []
    for item in items:
        item = item.strip()
        if item not in clean:
            clean.append(item)
    transactions.append(clean)

print("Transactions:")
for i in range(len(transactions)):
    print("T" + str(data["TiD"][i]), ":", transactions[i])


n = len(transactions)
min_count = min_support / 100 * n      # change percentage to a count
print("Min support count =", min_count)


# ---------------- Step 3: FP-tree ----------------

class Node:
    def __init__(self, item, parent):
        self.item = item
        self.count = 0
        self.parent = parent
        self.children = {}


def build_tree(transactions, counts_list):
    # count each item
    item_count = {}
    for t in range(len(transactions)):
        for item in transactions[t]:
            if item in item_count:
                item_count[item] += counts_list[t]
            else:
                item_count[item] = counts_list[t]

    # keep only frequent items
    frequent = {}
    for item in item_count:
        if item_count[item] >= min_count:
            frequent[item] = item_count[item]

    root = Node(None, None)
    header = {}          # item -> list of nodes of this item
    for item in frequent:
        header[item] = []

    # add every transaction to the tree
    for t in range(len(transactions)):
        # keep frequent items and sort them from highest count to lowest
        ordered = []
        for item in transactions[t]:
            if item in frequent:
                ordered.append(item)
        ordered.sort(key=lambda x: (-frequent[x], x))

        current = root
        for item in ordered:
            if item not in current.children:
                new_node = Node(item, current)
                current.children[item] = new_node
                header[item].append(new_node)
            current = current.children[item]
            current.count += counts_list[t]

    return root, header, frequent


def print_tree(node, space):
    for child in node.children.values():
        print(space + child.item + ":" + str(child.count))
        print_tree(child, space + "    ")


ones = [1] * n            # each transaction counts one time
root, header, frequent = build_tree(transactions, ones)

print("\nFrequent items (sorted):")
for item in sorted(frequent, key=lambda x: (-frequent[x], x)):
    print(item, "=", frequent[item])

print("\nFP-Tree:")
print("root")
print_tree(root, "    ")


# ---------------- Step 4: find frequent item sets ----------------

frequent_itemsets = {}    # tuple of items -> support count


def fp_growth(transactions, counts_list, suffix):
    root, header, frequent = build_tree(transactions, counts_list)

    # start from the item with the lowest count
    for item in sorted(frequent, key=lambda x: (frequent[x], x)):
        new_set = tuple(sorted(suffix + [item]))
        frequent_itemsets[new_set] = frequent[item]

        # conditional pattern base for this item
        paths = []
        path_counts = []
        for node in header[item]:
            path = []
            parent = node.parent
            while parent.item is not None:
                path.append(parent.item)
                parent = parent.parent
            if len(path) > 0:
                paths.append(path)
                path_counts.append(node.count)

        # make a conditional tree and repeat
        if len(paths) > 0:
            fp_growth(paths, path_counts, suffix + [item])


fp_growth(transactions, ones, [])


# ---------------- Step 9: print L1, L2, ..., Lk ----------------

print("\nFrequent item sets:")
k = 1
while True:
    level = []
    for s in frequent_itemsets:
        if len(s) == k:
            level.append(s)
    if len(level) == 0:
        break
    print("\nL" + str(k) + ":")
    for s in sorted(level):
        print("  ", list(s), "support =", frequent_itemsets[s])
    k += 1


# ---------------- Step 5, 6, 7: rules, strong rules and lift ----------------

print("\nAssociation rules:")
strong_rules = []

for itemset in frequent_itemsets:
    if len(itemset) < 2:
        continue
    for size in range(1, len(itemset)):
        for A in combinations(itemset, size):
            B = []
            for item in itemset:
                if item not in A:
                    B.append(item)
            B = tuple(B)

            support = frequent_itemsets[itemset] / n
            confidence = frequent_itemsets[itemset] / frequent_itemsets[A]
            lift = confidence / (frequent_itemsets[B] / n)

            print(list(A), "->", list(B),
                  " support =", round(support * 100), "%",
                  " confidence =", round(confidence * 100), "%",
                  " lift =", round(lift, 2))

            if confidence * 100 >= min_confidence:
                strong_rules.append([A, B, confidence, lift])


print("\nStrong rules (confidence >=", min_confidence, "%):")
if len(strong_rules) == 0:
    print("No strong rules")

for rule in strong_rules:
    A, B, confidence, lift = rule
    if lift > 1:
        meaning = "positive dependency"
    elif lift < 1:
        meaning = "negative dependency"
    else:
        meaning = "independent"
    print(list(A), "->", list(B),
          " confidence =", round(confidence * 100), "%",
          " lift =", round(lift, 2), "(" + meaning + ")")