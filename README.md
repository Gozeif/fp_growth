# FP-Growth Algorithm (Python)

A Python implementation of the **FP-Growth** algorithm. It reads transactions from an Excel file, builds the FP-tree, finds all frequent item sets, and generates association rules with support, confidence and lift.

## Setup

### Clone the public repository (no authentication required) using:

```bash
git clone https://github.com/Gozeif/fp_growth.git
```

### Requirements

- Python 3
- pandas
- openpyxl (used by pandas to read `.xlsx` files)

```bash
pip install pandas openpyxl
```

## Input file

The program reads `test_data.xlsx` from the same folder as the script. The data must be in **horizontal format**: one row per transaction, with these two columns, for example:

| TiD | items        |
|-----|--------------|
| 1   | M,O,N,K,E,Y  |
| 2   | D,O,N,K,E,Y  |
| 3   | M,A,K,E      |
| 4   | M,U,C,K,Y    |
| 5   | C,O,O,K,I,E  |

- Items are separated by commas.
- If an item is repeated in the same transaction (like `O` in `C,O,O,K,I,E`), it is counted once.
- Empty rows are skipped.

## How to run

```bash
python fp_growth.py
```

The program asks for the two thresholds first, as percentages:

```
Enter min support (%): 60
Enter min confidence (%): 80
```

To try different values, run the program again and enter new numbers.

## What the program does

1. **Reads the transactions** from the Excel file and removes repeated items in each transaction.
2. **Converts min support to a count.** For example, 60% of 5 transactions = 3.
3. **Counts every item** and keeps only the frequent ones.
4. **Sorts every transaction** by item count, from high to low. Items with the same count are sorted by name, so all transactions use the same order.
5. **Builds the FP-tree.** Each transaction is added starting from the root. If its path already exists, the counts on that path go up by 1. If not, a new branch is created.
6. **Builds the header table**, which keeps a list of all the nodes of each item in the tree.
7. **Mines the tree (FP-Growth).** For each item, starting from the bottom of the header table:
   - it gets the **conditional pattern base**, meaning all the paths from the root to that item;
   - it builds a conditional FP-tree from those paths;
   - it repeats the same steps on that tree (recursion).
8. **Prints all frequent item sets**, grouped as L1, L2, …, Lk.
9. **Generates association rules** from every frequent item set with 2 or more items, and calculates support, confidence and lift for each one.
10. **Prints the strong rules** (confidence ≥ min confidence), with the type of dependency between the items.

## Formulas

| Measure    | Formula                              |
|------------|--------------------------------------|
| Support    | count(A and B) / number of transactions |
| Confidence | count(A and B) / count(A)            |
| Lift       | confidence(A → B) / support(B)       |

How to read the lift:
- **Lift > 1:** positive dependency. A makes B more likely.
- **Lift = 1:** independent. A has no effect on B.
- **Lift < 1:** negative dependency. A makes B less likely.

## Example output (min support = 60%, min confidence = 80%)

**FP-tree**
```
root
  K (5)
    E (4)
      M (2)
        O (1)
          Y (1)
      O (2)
        Y (1)
    M (1)
      Y (1)
```

**Conditional pattern bases**
```
Item Y -> [K, E, M, O]:1   [K, E, O]:1   [K, M]:1
Item O -> [K, E, M]:1   [K, E]:2
Item M -> [K, E]:2   [K]:1
Item E -> [K]:4
Item K -> empty (K is under the root)
```

**Frequent item sets**
```
L1: {E}:4  {K}:5  {M}:3  {O}:3  {Y}:3
L2: {E,K}:4  {E,O}:3  {K,M}:3  {K,O}:3  {K,Y}:3
L3: {E,K,O}:3
```

**Some strong rules**
```
['O'] -> ['E']        confidence = 100 %   lift = 1.25  -> positive dependency
['K', 'O'] -> ['E']   confidence = 100 %   lift = 1.25  -> positive dependency
['M'] -> ['K']        confidence = 100 %   lift = 1.0   -> independent
['K'] -> ['E']        confidence = 80 %    lift = 1.0   -> independent
```

## Code structure

| Part                | What it does                                                      |
|---------------------|-------------------------------------------------------------------|
| `Node`              | One node of the tree: item, count, parent and children            |
| `build_tree()`      | Builds an FP-tree and returns its root and header table           |
| `print_tree()`      | Prints the tree level by level                                    |
| `get_prefix_path()` | Walks from a node up to the root and returns the path             |
| `fp_growth()`       | Finds the frequent item sets, using recursion on conditional trees |
| Last part           | Prints L1…Lk, all the association rules and the strong rules      |
