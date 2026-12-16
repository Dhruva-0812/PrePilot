from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.learning import LearningPath, Topic


def _build_topic_detail(
    slug: str,
    title: str,
    category: str,
    week: int,
    order: int,
    difficulty: str,
    minutes: int,
    prereqs: List[str],
    objectives: List[str],
    intro: str,
    explanation: str,
    formulas: List[Dict[str, str]],
    diagram_nodes: List[str],
    examples: List[Dict[str, Any]],
    python_code: str,
    c_code: str,
    comparison: List[Dict[str, str]],
    time_c: str,
    space_c: str,
    mistakes: List[str],
    practice: List[Dict[str, str]],
    interview: List[Dict[str, str]],
    gate_pyqs: List[Dict[str, Any]],
    assessment: List[Dict[str, Any]],
    is_gate: bool = False,
) -> Dict[str, Any]:
    return {
        "slug": slug,
        "title": title,
        "week_number": week,
        "order_index": order,
        "difficulty": difficulty,
        "estimated_minutes": minutes,
        "prerequisites": prereqs,
        "learning_objectives": objectives,
        "introduction": intro,
        "explanation": explanation,
        "formulas": formulas,
        "diagram_spec": {"type": "flow", "nodes": diagram_nodes, "category": category},
        "examples": examples,
        "python_code": python_code.strip(),
        "c_code": c_code.strip(),
        "py_vs_c_comparison": comparison,
        "time_complexity": time_c,
        "space_complexity": space_c,
        "common_mistakes": mistakes,
        "practice_questions": practice,
        "interview_questions": interview,
        "gate_pyqs": gate_pyqs,
        "assessment": assessment,
        "is_gate_relevant": is_gate,
    }


# Rich flagship hand-crafted topics + structured domain blueprints for all 55 topics
RICH_TOPIC_OVERRIDES: Dict[str, Dict[str, Any]] = {
    "dsa-arrays": {
        "intro": "Arrays store contiguous elements of the same logical type, enabling O(1) random access via base-address arithmetic. Mastering prefix sums, two pointers, and sliding windows unlocks a massive share of placement and GATE coding problems.",
        "explanation": "In memory, an array of elements of size s starting at base address B places index i at address B + i * s. Because addresses are computed arithmetically in constant time, indexing is O(1), while arbitrary insertion or deletion requires shifting O(n) elements.\n\nTwo foundational patterns transform O(n^2) brute-force array loops into O(n) optimal solutions:\n1. Two Pointers: Maintain left and right indices moving monotonically based on invariants (sorted pair sum, partitioning, trapping rain water).\n2. Prefix Sums & Hash Maps: Precompute cumulative sums P[i] = sum(A[0..i-1]) so any subarray sum A[l..r] is answered in O(1) via P[r+1] - P[l]. Combined with a hash map of seen prefix sums, subarray-sum-equals-K runs in O(n).",
        "formulas": [
            {"title": "Address Calculation", "expression": "Addr(A[i]) = Base + i * sizeof(element)", "note": "Zero-based indexing direct offset"},
            {"title": "Range Sum Query", "expression": "Sum(l..r) = Prefix[r + 1] - Prefix[l]", "note": "O(1) query after O(n) preprocessing"},
            {"title": "Kadane Recurrence", "expression": "dp[i] = max(A[i], dp[i - 1] + A[i])", "note": "Maximum subarray sum in O(n) time, O(1) space"},
        ],
        "diagram_nodes": ["Input Array A[0..n-1]", "Build Prefix / Init Pointers", "Check Window Invariant", "Update Best Result", "Return Optimal Answer"],
        "examples": [
            {
                "title": "Subarray Sum Equals K using Prefix Sum + HashMap",
                "steps": [
                    "Input: nums = [1, 2, 3, -2, 5], k = 5",
                    "Initialize prefix = 0, count = 0, seen = {0: 1}",
                    "i=0 (1): prefix=1, need 1-5=-4 (0), seen={0:1, 1:1}",
                    "i=1 (2): prefix=3, need 3-5=-2 (0), seen={0:1, 1:1, 3:1}",
                    "i=2 (3): prefix=6, need 6-5=1 (1 hit -> count=1), seen={..., 6:1}",
                    "i=3 (-2): prefix=4, need -1 (0); i=4 (5): prefix=9, need 4 (1 hit -> count=2)",
                ],
                "output": "2 subarrays ([2, 3] and [3, -2, 5] or [5]) -> verified count = 2",
            }
        ],
        "python_code": """def subarray_sum_k(nums: list[int], k: int) -> int:
    seen = {0: 1}
    prefix = 0
    count = 0
    for val in nums:
        prefix += val
        count += seen.get(prefix - k, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return count

if __name__ == "__main__":
    print(subarray_sum_k([1, 2, 3, -2, 5], 5))""",
        "c_code": """#include <stdio.h>

int kadane_max_subarray(const int arr[], int n) {
    int current = arr[0];
    int best = arr[0];
    for (int i = 1; i < n; i++) {
        current = (arr[i] > current + arr[i]) ? arr[i] : current + arr[i];
        if (current > best) best = current;
    }
    return best;
}

int main(void) {
    int a[] = {-2, 1, -3, 4, -1, 2, 1, -5, 4};
    int n = (int)(sizeof(a) / sizeof(a[0]));
    printf("Max Subarray Sum = %d\\n", kadane_max_subarray(a, n));
    return 0;
}""",
        "time_c": "O(n) single pass",
        "space_c": "O(n) for prefix map / O(1) for Kadane & two pointers",
        "gate_pyqs": [
            {
                "year": "GATE CS 2021",
                "question": "What is the worst-case time complexity of finding the maximum subarray sum of an n-element integer array using Kadane's algorithm?",
                "options": ["O(log n)", "O(n)", "O(n log n)", "O(n^2)"],
                "answer": "O(n)",
                "explanation": "Kadane's algorithm scans the array once while maintaining current_max and global_max in O(1) per element.",
            }
        ],
    },
    "c-pointers": {
        "intro": "Pointers hold memory addresses instead of raw values, giving C direct control over memory layout, pass-by-reference mutation, dynamic allocation, and efficient array traversal.",
        "explanation": "Every variable lives at a virtual memory address. The address-of operator `&x` yields the pointer to `x`, while the dereference operator `*p` reads or writes the object at address `p`.\n\nPointer arithmetic scales automatically by `sizeof(*p)`: if `int *p` points to `0x1000` on a 32-bit int system, `p + 1` evaluates to `0x1004`.\n\nUnderstanding pointer-to-pointer (`int **pp`), function pointers, and const-correctness (`const int *p` vs `int * const p`) prevents dangling pointers, buffer overflows, and segmentation faults.",
        "formulas": [
            {"title": "Pointer Arithmetic", "expression": "p + k == (char *)p + k * sizeof(*p)", "note": "Scaled automatically by target type size"},
            {"title": "Array-Pointer Equivalence", "expression": "a[i] == *(a + i)", "note": "Array name decays to pointer to first element"},
        ],
        "diagram_nodes": ["Stack Variable x (val=42, addr=0x7ff0)", "Pointer p (val=0x7ff0)", "Dereference *p -> 42", "Pointer Arithmetic p+1 -> next element"],
        "python_code": """# Python passes object references by assignment (no raw pointer arithmetic)
def swap_pair(pair: list[int]) -> None:
    pair[0], pair[1] = pair[1], pair[0]

data = [10, 25]
swap_pair(data)
print("Swapped via mutable reference:", data)""",
        "c_code": """#include <stdio.h>

void swap(int *a, int *b) {
    int temp = *a;
    *a = *b;
    *b = temp;
}

int main(void) {
    int x = 10, y = 25;
    swap(&x, &y);
    printf("x=%d, y=%d\\n", x, y);
    return 0;
}""",
        "time_c": "O(1) dereference and arithmetic",
        "space_c": "O(1) (8 bytes per pointer on 64-bit systems)",
        "gate_pyqs": [
            {
                "year": "GATE CS 2019",
                "question": "If `int a[4][5]` starts at address 1000 and `sizeof(int) = 4`, what is the address of `a[2][3]` in row-major order?",
                "options": ["1052", "1056", "1048", "1060"],
                "answer": "1052",
                "explanation": "Row-major offset = (2 * 5 + 3) * 4 = 13 * 4 = 52. Address = 1000 + 52 = 1052.",
            }
        ],
    },
    "gate-os": {
        "intro": "Operating Systems manage CPU scheduling, process synchronization, deadlocks, virtual memory, and file systems—representing 8 to 11 high-scoring marks in GATE CS every year.",
        "explanation": "Core pillars of GATE OS:\n1. Process & Thread Scheduling: Preemptive vs non-preemptive (FCFS, SJF, SRTF, Round Robin, Priority). Turnaround Time = Completion - Arrival; Waiting Time = Turnaround - Burst.\n2. Synchronization: Race conditions, Peterson's solution, Semaphores (`wait`/`signal`), and classical problems (Producer-Consumer, Readers-Writers, Dining Philosophers).\n3. Deadlocks: Coffman conditions (Mutual Exclusion, Hold & Wait, No Preemption, Circular Wait) and Banker's Algorithm.\n4. Memory Management: Paging, Multi-level Page Tables, TLB Effective Access Time (EAT), and Page Replacement (FIFO, Optimal, LRU).",
        "formulas": [
            {"title": "TLB Effective Access Time", "expression": "EAT = h * (c + m) + (1 - h) * (c + 2m)", "note": "h = hit ratio, c = TLB lookup, m = memory access"},
            {"title": "Turnaround & Waiting Time", "expression": "TAT = CT - AT;  WT = TAT - BT", "note": "Fundamental CPU scheduling metrics"},
            {"title": "Page Table Entries", "expression": "Entries = Virtual Address Space / Page Size", "note": "Size = Entries * Page Table Entry size"},
        ],
        "diagram_nodes": ["CPU Virtual Address (p, d)", "Check TLB Cache", "Hit -> Physical Frame f", "Miss -> Page Table Lookup", "Compute Physical Address (f, d)"],
        "python_code": """def round_robin_avg_wait(bursts: list[int], quantum: int) -> float:
    n = len(bursts)
    rem = bursts[:]
    t = 0
    wt = [0] * n
    while any(r > 0 for r in rem):
        for i in range(n):
            if rem[i] > 0:
                slice_t = min(rem[i], quantum)
                rem[i] -= slice_t
                t += slice_t
                if rem[i] == 0:
                    wt[i] = t - bursts[i]
    return sum(wt) / n

print("Avg WT:", round_robin_avg_wait([10, 5, 8], 2))""",
        "c_code": """#include <stdio.h>

double tlb_eat(double hit_ratio, double tlb_ns, double mem_ns) {
    return hit_ratio * (tlb_ns + mem_ns) + (1.0 - hit_ratio) * (tlb_ns + 2.0 * mem_ns);
}

int main(void) {
    printf("EAT = %.2f ns\\n", tlb_eat(0.9, 10.0, 100.0));
    return 0;
}""",
        "time_c": "O(total_burst / quantum) simulation",
        "space_c": "O(n) process state table",
        "gate_pyqs": [
            {
                "year": "GATE CS 2022",
                "question": "A system uses 32-bit virtual addresses, 4 KB pages, and 4-byte page table entries. What is the size of a single-level page table per process?",
                "options": ["2 MB", "4 MB", "8 MB", "1 MB"],
                "answer": "4 MB",
                "explanation": "Pages = 2^32 / 2^12 = 2^20. Table size = 2^20 * 4 bytes = 4 MB.",
            }
        ],
    },
    "aiml-supervised": {
        "intro": "Supervised learning maps labeled input features X to continuous targets (regression) or discrete classes (classification) by minimizing a regularized empirical loss.",
        "explanation": "Given dataset {(x_i, y_i)}, a model f_w(x) learns parameters w by minimizing Loss(w) = DataLoss(w) + lambda * Penalty(w).\n\nKey algorithms:\n- Linear & Ridge/Lasso Regression: Closed-form Normal Equation or Gradient Descent.\n- Logistic Regression: Sigmoid probability + Binary Cross-Entropy.\n- Decision Trees & Random Forests: Gini Impurity / Entropy splitting + Bagging.\n- Gradient Boosting (XGBoost/LightGBM): Sequential residual fitting.\n\nAlways guard against data leakage by fitting scalers/encoders strictly on training folds inside cross-validation.",
        "formulas": [
            {"title": "Gradient Descent Update", "expression": "w := w - eta * grad_w L(w)", "note": "eta is learning rate"},
            {"title": "Binary Cross-Entropy", "expression": "L = -(y log(p) + (1 - y) log(1 - p))", "note": "Convex loss for logistic regression"},
            {"title": "Ridge Objective", "expression": "J(w) = ||Xw - y||_2^2 + lambda ||w||_2^2", "note": "L2 regularization shrinks collinear weights"},
        ],
        "diagram_nodes": ["Raw Features X, Labels y", "Train/Val Split (No Leakage)", "Fit Pipeline & Scaler on Train", "Optimize Loss via Gradient Descent", "Evaluate F1 / RMSE on Validation"],
        "python_code": """import math

def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))

def logistic_step(x: list[float], y: int, w: list[float], lr: float = 0.1) -> list[float]:
    pred = sigmoid(sum(wi * xi for wi, xi in zip(w, x)))
    err = pred - y
    return [wi - lr * err * xi for wi, xi in zip(w, x)]

print("Updated weights:", logistic_step([1.0, 2.0], 1, [0.0, 0.0]))""",
        "c_code": """#include <stdio.h>
#include <math.h>

double sigmoid(double z) {
    return 1.0 / (1.0 + exp(-z));
}

int main(void) {
    double x[2] = {1.0, 2.0}, w[2] = {0.0, 0.0};
    double pred = sigmoid(w[0]*x[0] + w[1]*x[1]);
    double err = pred - 1.0;
    for (int i = 0; i < 2; i++) w[i] -= 0.1 * err * x[i];
    printf("Updated w = [%.4f, %.4f]\\n", w[0], w[1]);
    return 0;
}""",
        "time_c": "O(epochs * n * d) for batch gradient descent",
        "space_c": "O(d) model weights + O(batch * d) activations",
        "gate_pyqs": [
            {
                "year": "GATE DA 2024",
                "question": "Adding an L1 (Lasso) penalty to linear regression primarily encourages:",
                "options": ["Exact zero weights (sparsity)", "Uniformly small non-zero weights", "Higher variance", "Elimination of bias term"],
                "answer": "Exact zero weights (sparsity)",
                "explanation": "The L1 diamond constraint geometry intersects axes at corners, driving irrelevant feature coefficients to exactly 0.",
            }
        ],
    },
}


PATHS_AND_TOPICS = [
    {
        "slug": "python",
        "title": "Python Mastery",
        "category": "python",
        "description": "Master clean Python from core syntax and data structures to OOP, modules, standard libraries, and production FastAPI backends.",
        "difficulty": "Beginner to Advanced",
        "estimated_hours": 42,
        "accent_color": "#35D6C0",
        "order_index": 1,
        "topics": [
            ("py-fundamentals", "Python Fundamentals & Memory Model", 1, "Easy", 40, []),
            ("py-data-structures", "Built-in Data Structures (Lists, Dicts, Sets)", 1, "Easy", 50, ["Python Fundamentals"]),
            ("py-functions", "Functions, Closures & Decorators", 2, "Medium", 50, ["Built-in Data Structures"]),
            ("py-oop", "Object-Oriented Programming & Dunder Methods", 2, "Medium", 60, ["Functions"]),
            ("py-file-handling", "File Handling, Context Managers & JSON/CSV", 3, "Easy", 40, ["Functions"]),
            ("py-modules", "Modules, Packages & Virtual Environments", 3, "Easy", 35, ["File Handling"]),
            ("py-libraries", "Standard Library & Asyncio/Typing Essentials", 4, "Medium", 55, ["Modules"]),
            ("py-backend", "Backend Development with FastAPI & REST APIs", 4, "Hard", 75, ["OOP", "Libraries"]),
        ],
    },
    {
        "slug": "c",
        "title": "C Systems Programming",
        "category": "c",
        "description": "Build ironclad low-level intuition: memory layout, pointers, structs, dynamic allocation, linked structures, and binary file I/O.",
        "difficulty": "Beginner to Advanced",
        "estimated_hours": 48,
        "accent_color": "#FFB86B",
        "order_index": 2,
        "topics": [
            ("c-fundamentals", "C Fundamentals, Compilation & Types", 1, "Easy", 45, []),
            ("c-operators", "Operators, Bitwise Tricks & Control Flow", 1, "Easy", 45, ["C Fundamentals"]),
            ("c-arrays", "1D & 2D Arrays and Memory Stride", 2, "Medium", 50, ["Operators"]),
            ("c-strings", "Null-Terminated Strings & Buffer Safety", 2, "Medium", 45, ["Arrays"]),
            ("c-functions", "Functions, Stack Frames & Recursion", 3, "Medium", 50, ["Strings"]),
            ("c-pointers", "Pointers, Pointer Arithmetic & Double Pointers", 3, "Hard", 70, ["Functions", "Arrays"]),
            ("c-structures", "Structures, Unions, Enums & Padding", 4, "Medium", 50, ["Pointers"]),
            ("c-dma", "Dynamic Memory Allocation (malloc, calloc, realloc, free)", 4, "Hard", 65, ["Pointers"]),
            ("c-data-structures", "Implementing Stacks, Queues & Lists in C", 5, "Hard", 75, ["Structures", "DMA"]),
            ("c-file-handling", "Text & Binary File Handling in C", 5, "Medium", 45, ["Structures"]),
        ],
    },
    {
        "slug": "dsa",
        "title": "DSA & Interview Prep",
        "category": "dsa",
        "description": "Solve coding interviews systematically with complexity analysis, linear structures, trees, graphs, greedy algorithms, and DP.",
        "difficulty": "Intermediate to Hard",
        "estimated_hours": 90,
        "accent_color": "#7865F5",
        "order_index": 3,
        "topics": [
            ("dsa-complexity", "Asymptotic Complexity & Recurrence Relations", 1, "Easy", 45, []),
            ("dsa-arrays", "Arrays, Prefix Sums & Sliding Window", 1, "Medium", 60, ["Complexity"]),
            ("dsa-strings", "Strings, Pattern Matching & Tries Intro", 2, "Medium", 55, ["Arrays"]),
            ("dsa-hashing", "Hashing, Collision Resolution & Frequency Maps", 2, "Medium", 50, ["Arrays"]),
            ("dsa-searching", "Binary Search & Binary Search on Answer", 3, "Medium", 60, ["Arrays"]),
            ("dsa-sorting", "Sorting Algorithms, QuickSort, MergeSort & Stability", 3, "Medium", 60, ["Complexity"]),
            ("dsa-linked-lists", "Singly, Doubly & Fast-Slow Linked Lists", 4, "Medium", 55, ["Pointers/References"]),
            ("dsa-stacks", "Stacks & Monotonic Stack Patterns", 4, "Medium", 50, ["Linked Lists"]),
            ("dsa-queues", "Queues, Circular Buffers & Deques", 5, "Medium", 45, ["Stacks"]),
            ("dsa-trees", "Binary Trees, BSTs, Traversals & LCA", 5, "Hard", 75, ["Queues", "Recursion"]),
            ("dsa-graphs", "Graphs: BFS, DFS, Topological Sort & Shortest Paths", 6, "Hard", 85, ["Trees", "Queues"]),
            ("dsa-greedy", "Greedy Choice Property & Interval Scheduling", 6, "Medium", 55, ["Sorting"]),
            ("dsa-dp", "Dynamic Programming: Memoization, Tabulation & Knapsack", 7, "Hard", 90, ["Recursion", "Greedy"]),
            ("dsa-advanced", "Segment Trees, Disjoint Set Union (DSU) & Fenwick Trees", 8, "Hard", 85, ["Trees", "Graphs"]),
        ],
    },
    {
        "slug": "gate-cs",
        "title": "GATE CS 2027",
        "category": "gate",
        "description": "Complete GATE Computer Science syllabus with high-yield formulas, visual hardware/OS walkthroughs, and previous year questions.",
        "difficulty": "Exam Intensive",
        "estimated_hours": 140,
        "accent_color": "#7865F5",
        "order_index": 4,
        "topics": [
            ("gate-prog-ds", "Programming & Data Structures (GATE)", 1, "Medium", 65, ["C Pointers"]),
            ("gate-algorithms", "Algorithms, Asymptotics & Graph Theory (GATE)", 1, "Hard", 75, ["Programming & DS"]),
            ("gate-digital-logic", "Digital Logic, Boolean Algebra & Sequential Circuits", 2, "Medium", 60, []),
            ("gate-coa", "Computer Organisation, Pipelining & Cache Mapping", 2, "Hard", 80, ["Digital Logic"]),
            ("gate-os", "Operating Systems: Scheduling, Deadlocks & Virtual Memory", 3, "Hard", 85, ["COA"]),
            ("gate-dbms", "DBMS: Normalization, Relational Algebra & B+ Trees", 3, "Medium", 70, []),
            ("gate-cn", "Computer Networks: TCP/IP, Subnetting & Congestion Control", 4, "Hard", 75, []),
            ("gate-toc", "Theory of Computation: DFA, CFG, PDA & Decidability", 4, "Hard", 80, []),
            ("gate-compiler", "Compiler Design: Parsing (LL/LR), SDT & Code Optimization", 5, "Hard", 70, ["TOC"]),
            ("gate-eng-math", "Engineering Mathematics: Discrete Math, Linear Algebra & Probability", 5, "Hard", 90, []),
            ("gate-aptitude", "General Aptitude: Quantitative Reasoning & Verbal Precision", 6, "Easy", 45, []),
        ],
    },
    {
        "slug": "ai-ml",
        "title": "AI / ML Engineering",
        "category": "aiml",
        "description": "Go from NumPy/Pandas & statistical foundations to deep learning, model evaluation, and production ML deployment.",
        "difficulty": "Intermediate to Advanced",
        "estimated_hours": 85,
        "accent_color": "#35D6C0",
        "order_index": 5,
        "topics": [
            ("aiml-py-ds", "Python for Data Science & Vectorized Thinking", 1, "Easy", 45, ["Python Fundamentals"]),
            ("aiml-numpy", "NumPy Arrays, Broadcasting & Linear Algebra Ops", 1, "Medium", 55, ["Python for DS"]),
            ("aiml-pandas", "Pandas DataFrames, GroupBy & Time-Series Indexing", 2, "Medium", 60, ["NumPy"]),
            ("aiml-matplotlib", "Matplotlib & Exploratory Data Visualization", 2, "Easy", 40, ["Pandas"]),
            ("aiml-statistics", "Probability Distributions, Hypothesis Testing & Bayes", 3, "Medium", 65, []),
            ("aiml-linear-algebra", "Linear Algebra: Eigenvalues, SVD & Projections", 3, "Hard", 70, ["NumPy"]),
            ("aiml-preprocessing", "Data Preprocessing, Feature Engineering & Pipelines", 4, "Medium", 55, ["Pandas", "Statistics"]),
            ("aiml-supervised", "Supervised Learning: Regression, Trees & Gradient Boosting", 4, "Hard", 75, ["Preprocessing"]),
            ("aiml-unsupervised", "Unsupervised Learning: K-Means, DBSCAN, PCA & Anomaly Detection", 5, "Medium", 65, ["Linear Algebra"]),
            ("aiml-deep-learning", "Deep Learning: Backprop, CNNs, Attention & Transformers", 5, "Hard", 90, ["Supervised Learning"]),
            ("aiml-evaluation", "Model Evaluation: ROC-AUC, Calibration & Cross-Validation", 6, "Medium", 55, ["Supervised Learning"]),
            ("aiml-deployment", "ML Deployment: FastAPI Inference, Docker & Drift Monitoring", 6, "Hard", 75, ["Evaluation", "Python Backend"]),
        ],
    },
]


def _generate_default_topic_payload(path_cat: str, slug: str, title: str, week: int, order: int, difficulty: str, minutes: int, prereqs: List[str]) -> Dict[str, Any]:
    override = RICH_TOPIC_OVERRIDES.get(slug, {})
    is_gate = path_cat == "gate" or path_cat == "dsa" or slug in {"c-pointers", "c-dma"}

    intro = override.get(
        "intro",
        f"{title} is a core building block in the {path_cat.upper()} curriculum. Mastering its mechanics improves both problem-solving speed in interviews/exams and production engineering clarity.",
    )
    explanation = override.get(
        "explanation",
        f"### Conceptual Core of {title}\n\n"
        f"When studying {title}, start from the invariant: what state is maintained at every step, and what cost is incurred per operation? "
        f"Break complex tasks into input constraints, representation in memory, edge-case guards (empty inputs, boundary indices, overflow), and asymptotic bounds.\n\n"
        f"### Practical Workflow\n"
        f"1. Formalize the problem signature and constraints.\n"
        f"2. Trace a small 4-element dry run by hand to verify state transitions.\n"
        f"3. Compare high-level Python ergonomics against explicit memory control in C.\n"
        f"4. Verify time and space complexity against worst-case inputs.",
    )
    formulas = override.get(
        "formulas",
        [
            {"title": "Primary Complexity Bound", "expression": "T(n) = O(n) / O(log n) depending on structure", "note": "Verify worst-case vs amortized cost"},
            {"title": "Space Overhead", "expression": "S(n) = Auxiliary Heap + Call Stack Depth", "note": "Keep auxiliary allocations bounded"},
        ],
    )
    diagram_nodes = override.get(
        "diagram_nodes",
        [f"Inputs for {title}", "Validate Preconditions", "Core State Transition", "Handle Boundary Cases", "Verified Output"],
    )
    examples = override.get(
        "examples",
        [
            {
                "title": f"Step-by-Step Walkthrough: {title}",
                "steps": [
                    "Step 1: Inspect input size and boundary conditions (n = 0, n = 1, duplicates).",
                    "Step 2: Initialize working state / accumulators clearly.",
                    "Step 3: Execute core loop or recurrence while maintaining the invariant.",
                    "Step 4: Return the computed result and verify complexity.",
                ],
                "output": "Clean, deterministic output verified on edge cases.",
            }
        ],
    )
    python_code = override.get(
        "python_code",
        f'''# {title} - Clean Python Reference Implementation
def solve_{slug.replace("-", "_")}(items: list[int]) -> dict:
    """Demonstrates structured processing for {title}."""
    if not items:
        return {{"count": 0, "total": 0, "peak": None}}
    total = 0
    peak = items[0]
    for val in items:
        total += val
        if val > peak:
            peak = val
    return {{"count": len(items), "total": total, "peak": peak}}

if __name__ == "__main__":
    sample = [4, 9, 2, 7, 5]
    print("{title}:", solve_{slug.replace("-", "_")}(sample))''',
    )
    c_code = override.get(
        "c_code",
        f'''/* {title} - Explicit Memory C Reference Implementation */
#include <stdio.h>

typedef struct {{
    int count;
    int total;
    int peak;
}} Summary;

Summary analyze_{slug.replace("-", "_")}(const int arr[], int n) {{
    Summary s = {{n, 0, n > 0 ? arr[0] : 0}};
    for (int i = 0; i < n; i++) {{
        s.total += arr[i];
        if (arr[i] > s.peak) s.peak = arr[i];
    }}
    return s;
}}

int main(void) {{
    int sample[] = {{4, 9, 2, 7, 5}};
    int n = (int)(sizeof(sample) / sizeof(sample[0]));
    Summary res = analyze_{slug.replace("-", "_")}(sample, n);
    printf("{title} -> count=%d total=%d peak=%d\\n", res.count, res.total, res.peak);
    return 0;
}}''',
    )
    comparison = override.get(
        "comparison",
        [
            {"aspect": "Memory Model", "python": "Automatic reference counting + GC; dynamic objects", "c": "Manual stack/heap layout; exact byte control"},
            {"aspect": "Type Safety", "python": "Dynamic typing with optional type hints", "c": "Static compile-time types and fixed widths"},
            {"aspect": "Execution Speed", "python": "Interpreted bytecode (fast C-backed libs)", "c": "Compiled native machine code; zero runtime overhead"},
            {"aspect": "Safety vs Control", "python": "Bounds checked; raises IndexError cleanly", "c": "No automatic bounds checks; maximum performance"},
        ],
    )
    gate_pyqs = override.get(
        "gate_pyqs",
        [
            {
                "year": "GATE CS Practice",
                "question": f"Which property is most critical when analyzing {title} under worst-case constraints?",
                "options": [
                    "Asymptotic time & auxiliary space growth",
                    "Variable naming convention",
                    "IDE color theme",
                    "Comment line count",
                ],
                "answer": "Asymptotic time & auxiliary space growth",
                "explanation": f"In GATE CS and technical interviews, {title} questions test exact worst-case bounds and memory invariants.",
            }
        ] if is_gate else [],
    )
    assessment = override.get(
        "assessment",
        [
            {
                "question": f"What should you validate first before implementing {title}?",
                "options": [
                    "Input constraints, edge cases, and invariant maintenance",
                    "Only the happy path on 1 input",
                    "Skipping complexity analysis",
                    "Hardcoding array sizes without bounds",
                ],
                "correct_index": 0,
                "explanation": "Validating constraints and invariants upfront prevents off-by-one and edge-case bugs.",
            },
            {
                "question": f"How does C differ from Python when implementing {title}?",
                "options": [
                    "C requires explicit memory sizing/bounds while Python manages object memory automatically",
                    "Python cannot implement loops",
                    "C has built-in garbage collection",
                    "Both execute identically without compilation",
                ],
                "correct_index": 0,
                "explanation": "C compiles directly to machine code with manual memory control, whereas Python manages objects via runtime references.",
            },
        ],
    )

    return _build_topic_detail(
        slug=slug,
        title=title,
        category=path_cat,
        week=week,
        order=order,
        difficulty=difficulty,
        minutes=minutes,
        prereqs=prereqs,
        objectives=[
            f"Explain the core principles and memory behavior of {title}.",
            f"Implement {title} cleanly in both Python and C.",
            f"Analyze worst-case time and space complexity and avoid common pitfalls.",
        ],
        intro=intro,
        explanation=explanation,
        formulas=formulas,
        diagram_nodes=diagram_nodes,
        examples=examples,
        python_code=python_code,
        c_code=c_code,
        comparison=comparison,
        time_c=override.get("time_c", "O(n) typical linear / O(n log n) structured"),
        space_c=override.get("space_c", "O(1) auxiliary or O(n) depending on buffer"),
        mistakes=[
            "Ignoring empty or single-element boundary inputs.",
            "Off-by-one errors on inclusive vs exclusive loop bounds.",
            "Confusing mutating in-place operations with returning a new copy.",
        ],
        practice=[
            {"question": f"Trace {title} on an edge-case input of size 1 and size 5.", "hint": "Track state variables after every iteration.", "solution": "Verify loop termination and return value match expected invariant."},
            {"question": f"Optimize the brute-force version of {title} to reduce auxiliary memory or nested loops.", "hint": "Check if hashing, sorting, or two pointers apply.", "solution": "Use single-pass state tracking to drop quadratic overhead."},
        ],
        interview=[
            {"question": f"When would you choose Python vs C for a workload heavily using {title}?", "answer": "Use Python for rapid prototyping and rich libraries; use C for tight memory budgets, deterministic latency, or kernel/embedded paths."},
            {"question": f"What are the trade-offs in time vs space complexity for {title}?", "answer": "Auxiliary structures (tables/caches) often cut time from O(n^2) to O(n) at O(n) memory cost."},
        ],
        gate_pyqs=gate_pyqs,
        assessment=assessment,
        is_gate=is_gate,
    )


def _build_lightweight_topic_outline(
    slug: str,
    title: str,
    category: str,
    week: int,
    order: int,
    difficulty: str,
    minutes: int,
    prereqs: List[str],
) -> Dict[str, Any]:
    """
    Lightweight roadmap placeholder for future locked weeks (Week 2+).
    Contains NO pre-generated explanations, code implementations, questions, or assessments.
    """
    is_gate = category == "gate" or category == "dsa" or slug in {"c-pointers", "c-dma"}
    return {
        "slug": slug,
        "title": title,
        "week_number": week,
        "order_index": order,
        "difficulty": difficulty,
        "estimated_minutes": minutes,
        "prerequisites": prereqs,
        "learning_objectives": [],
        "introduction": "",
        "explanation": "",
        "formulas": [],
        "diagram_spec": {},
        "examples": [],
        "python_code": "",
        "c_code": "",
        "py_vs_c_comparison": [],
        "time_complexity": "",
        "space_complexity": "",
        "common_mistakes": [],
        "practice_questions": [],
        "interview_questions": [],
        "gate_pyqs": [],
        "assessment": [],
        "is_gate_relevant": is_gate,
    }


def hydrate_topic_content_for_week(db: Session, path_id: int, week_number: int) -> None:
    """
    Populates full lesson content for topics in (path_id, week_number) ONLY when that week is unlocked/published.
    Never hydrates future weeks beyond the requested week_number.
    """
    path = db.query(LearningPath).filter(LearningPath.id == path_id).first()
    if not path:
        return
    path_def = next((p for p in PATHS_AND_TOPICS if p["slug"] == path.slug), None)
    if not path_def:
        return

    meta_by_slug = {
        t_slug: (t_title, wk, idx, diff, mins, prereqs)
        for idx, (t_slug, t_title, wk, diff, mins, prereqs) in enumerate(path_def["topics"], start=1)
        if wk == week_number
    }
    topics = db.query(Topic).filter(Topic.path_id == path_id, Topic.week_number == week_number).all()
    for t in topics:
        if t.explanation and t.python_code and t.assessment:
            continue
        meta = meta_by_slug.get(t.slug)
        if not meta:
            continue
        t_title, wk, idx, diff, mins, prereqs = meta
        payload = _generate_default_topic_payload(path_def["category"], t.slug, t_title, wk, idx, diff, mins, prereqs)
        for k, v in payload.items():
            setattr(t, k, v)
    db.flush()


def archive_unstarted_future_weeks(db: Session) -> int:
    """
    Reversible cleanup for pre-existing databases: converts unstarted Week 2+ topics
    into lightweight roadmap outlines without deleting any user progress.
    """
    from app.models.learning import TopicProgress

    progressed_topic_ids = {r[0] for r in db.query(TopicProgress.topic_id).distinct().all()}
    future_topics = db.query(Topic).filter(Topic.week_number > 1).all()
    cleaned = 0
    for t in future_topics:
        if t.id in progressed_topic_ids:
            continue
        if t.explanation or t.python_code or t.c_code or t.assessment:
            t.learning_objectives = []
            t.introduction = ""
            t.explanation = ""
            t.formulas = []
            t.diagram_spec = {}
            t.examples = []
            t.python_code = ""
            t.c_code = ""
            t.py_vs_c_comparison = []
            t.common_mistakes = []
            t.practice_questions = []
            t.interview_questions = []
            t.gate_pyqs = []
            t.assessment = []
            cleaned += 1
    if cleaned:
        db.commit()
    return cleaned


def seed_curriculum(db: Session) -> None:
    existing_count = db.query(LearningPath).count()
    if existing_count >= len(PATHS_AND_TOPICS):
        archive_unstarted_future_weeks(db)
        return

    for path_def in PATHS_AND_TOPICS:
        path = db.query(LearningPath).filter(LearningPath.slug == path_def["slug"]).first()
        if not path:
            path = LearningPath(
                slug=path_def["slug"],
                title=path_def["title"],
                category=path_def["category"],
                description=path_def["description"],
                difficulty=path_def["difficulty"],
                estimated_hours=path_def["estimated_hours"],
                accent_color=path_def["accent_color"],
                order_index=path_def["order_index"],
            )
            db.add(path)
            db.flush()

        for idx, (t_slug, t_title, week, diff, mins, prereqs) in enumerate(path_def["topics"], start=1):
            exists = db.query(Topic).filter(Topic.slug == t_slug).first()
            if not exists:
                if week == 1:
                    payload = _generate_default_topic_payload(
                        path_def["category"], t_slug, t_title, week, idx, diff, mins, prereqs
                    )
                else:
                    # Only lightweight topic title & roadmap metadata for Week 2+ until unlocked
                    payload = _build_lightweight_topic_outline(
                        t_slug, t_title, path_def["category"], week, idx, diff, mins, prereqs
                    )
                db.add(Topic(path_id=path.id, **payload))

    db.commit()
