import pandas as pd
from operator import itemgetter
from itertools import combinations

min_support = float(input("\nEnter min support (%): "))
min_confidence = float(input("Enter min confidence (%): "))

data = pd.read_excel("Horizontal_Format.xlsx")
data = data.dropna(subset=["items"]).reset_index(drop=True)

transactions = []
for i in range(len(data)):
    items = data["items"][i].split(",")
    clean = []
    for item in items:
        item = item.strip()
        if item not in clean:
            clean.append(item)
    transactions.append(clean)

print("\nTransactions:")
for i in range(len(transactions)):
    print("T" + str(data["TiD"][i]), ":", transactions[i])

n = len(transactions)
min_count = min_support / 100 * n
print("\nMin support count = ", min_count, "\n")


support_dict = {}

for row in transactions:
    for item in row:
        if item not in support_dict:
            support_dict[item] = 1
        else:
            support_dict[item] += 1

support_dict = dict(sorted(support_dict.items(), key=itemgetter(1), reverse=True))
clean_supp_dict = {}

for i in support_dict:
    if support_dict[i] >= min_count:
        clean_supp_dict[i] = support_dict[i]



for i in clean_supp_dict:
    print("Support count of ", i, " = ", clean_supp_dict[i])

sorted_transactions = []
for row in transactions:
    filtered_row = [item for item in row if item in clean_supp_dict]
    # sort by count (high -> low), and if two items have the same count
    # sort them by name, so all transactions use the same order
    sorted_row = sorted(
        filtered_row,
        key=lambda item: (-clean_supp_dict[item], item),
    )
    sorted_transactions.append(sorted_row)

print("\nSorted Transactions:")
for i in range(len(sorted_transactions)):
    print("T" + str(data["TiD"][i]), ":", sorted_transactions[i])

class Node:
    def __init__(self, item, parent):
        self.item = item
        self.count = 0
        self.parent = parent
        self.children = {}


def build_tree(transactions):
    root = Node(None, None)
    header_table = {}
    for transaction in transactions:
        current_node = root
        for item in transaction:
            if item not in current_node.children:
                new_node = Node(item, current_node)
                current_node.children[item] = new_node
                if item not in header_table:
                    header_table[item] = []
                header_table[item].append(new_node)
            current_node = current_node.children[item]
            current_node.count += 1
    return root, header_table

def print_tree(node, level=0):
    if node.item is not None:
        print("  " * level + f"{node.item} ({node.count})")
    for child in node.children.values():
        print_tree(child, level + 1)

root, header_table = build_tree(sorted_transactions)
print("\nFP-Tree:")
print("root")
print_tree(root)

print("\nHeader Table:")
for item in header_table:
    print(item, " -> ", len(header_table[item]), " node(s)")


frequent_itemsets = {}


def get_prefix_path(node):
    path = []
    parent = node.parent
    while parent.item is not None:
        path.append(parent.item)
        parent = parent.parent
    path.reverse()
    return path


def fp_growth(transactions, suffix):
    count_dict = {}
    for row in transactions:
        for item in row:
            if item not in count_dict:
                count_dict[item] = 1
            else:
                count_dict[item] += 1

    freq_dict = {}
    for i in count_dict:
        if count_dict[i] >= min_count:
            freq_dict[i] = count_dict[i]

    sorted_rows = []
    for row in transactions:
        filtered_row = [item for item in row if item in freq_dict]
        sorted_row = sorted(filtered_row, key=lambda item: (-freq_dict[item], item))
        sorted_rows.append(sorted_row)

    useless_root_var, tree_header = build_tree(sorted_rows)


    items_order = sorted(freq_dict, key=lambda item: (-freq_dict[item], item))
    items_order.reverse()

    for item in items_order:
        new_itemset = tuple(sorted(suffix + [item]))
        frequent_itemsets[new_itemset] = freq_dict[item]

        # conditional pattern base = the paths that end with this item
        pattern_base = []
        for node in tree_header[item]:
            path = get_prefix_path(node)
            if len(path) > 0:
                for i in range(node.count):
                    pattern_base.append(path)

        # print conditional pattern base for main tree only
        if suffix == []:
            print("\nItem", item, "-> Conditional pattern base:")
            if len(pattern_base) == 0:
                print("   empty (", item, "is under the root )")
            for node in tree_header[item]:
                path = get_prefix_path(node)
                if len(path) > 0:
                    print("  ", path, ":", node.count)

        if len(pattern_base) > 0:
            fp_growth(pattern_base, suffix + [item])


print("\nConditional Pattern Bases:")
fp_growth(transactions, [])


print("\nFrequent Item Sets:")
k = 1
while True:
    level = []
    for itemset in frequent_itemsets:
        if len(itemset) == k:
            level.append(itemset)
    if len(level) == 0:
        break
    print("L" + str(k) + ":")
    for itemset in sorted(level):
        print("  ", list(itemset), " = ", frequent_itemsets[itemset])
    print()
    k += 1


print("Association Rules:")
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
                  " support = ", round(support * 100), "%",
                  " confidence = ", round(confidence * 100), "%",
                  " lift = ", round(lift, 2))

            if confidence * 100 >= min_confidence:
                strong_rules.append([A, B, confidence, lift])

print("\nStrong Rules (confidence >=", min_confidence, "%):")
if len(strong_rules) == 0:
    print("No strong rules")

for rule in strong_rules:
    A = rule[0]
    B = rule[1]
    confidence = rule[2]
    lift = rule[3]

    if lift > 1:
        dependency = "positive dependency"
    elif lift < 1:
        dependency = "negative dependency"
    else:
        dependency = "independent"

    print(list(A), "->", list(B),
          " confidence = ", round(confidence * 100), "%",
          " lift = ", round(lift, 2), " -> ", dependency)