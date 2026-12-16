from typing import Dict, List, Optional


CODING_PROBLEMS: List[Dict] = [
    {
        "slug": "two-sum-sorted-input",
        "title": "Two Sum Indices (Array + Hashing)",
        "topic": "Arrays & Hashing",
        "difficulty": "Easy",
        "problem_statement": (
            "Read n, followed by n integers, followed by target integer k from stdin. "
            "Print the 0-based indices i j (i < j) of two elements that sum to k, or -1 if none exist."
        ),
        "starter_python": (
            "import sys\n\n"
            "def solve():\n"
            "    data = list(map(int, sys.stdin.read().split()))\n"
            "    if not data:\n"
            "        return\n"
            "    n = data[0]\n"
            "    nums = data[1:1+n]\n"
            "    target = data[1+n]\n"
            "    seen = {}\n"
            "    for i, val in enumerate(nums):\n"
            "        need = target - val\n"
            "        if need in seen:\n"
            "            print(seen[need], i)\n"
            "            return\n"
            "        seen[val] = i\n"
            "    print(-1)\n\n"
            "if __name__ == '__main__':\n"
            "    solve()\n"
        ),
        "starter_c": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n;\n"
            "    if (scanf(\"%d\", &n) != 1) return 0;\n"
            "    int nums[1000];\n"
            "    for (int i = 0; i < n && i < 1000; i++) scanf(\"%d\", &nums[i]);\n"
            "    int target;\n"
            "    scanf(\"%d\", &target);\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        for (int j = i + 1; j < n; j++) {\n"
            "            if (nums[i] + nums[j] == target) {\n"
            "                printf(\"%d %d\\n\", i, j);\n"
            "                return 0;\n"
            "            }\n"
            "        }\n"
            "    }\n"
            "    printf(\"-1\\n\");\n"
            "    return 0;\n"
            "}\n"
        ),
        "test_cases": [
            {"name": "Basic pair", "input_data": "4\n2 7 11 15\n9\n", "expected_output": "0 1"},
            {"name": "Middle pair", "input_data": "3\n3 2 4\n6\n", "expected_output": "1 2"},
            {"name": "Negative numbers", "input_data": "4\n-3 4 3 90\n0\n", "expected_output": "0 2"},
            {"name": "No solution", "input_data": "3\n1 2 3\n10\n", "expected_output": "-1"},
        ],
    },
    {
        "slug": "kadane-max-subarray",
        "title": "Maximum Subarray Sum (Kadane's Algorithm)",
        "topic": "Arrays & Dynamic Programming",
        "difficulty": "Medium",
        "problem_statement": (
            "Read integer n followed by n integers (possibly negative) from stdin. "
            "Print the maximum contiguous subarray sum."
        ),
        "starter_python": (
            "import sys\n\n"
            "def max_subarray(nums):\n"
            "    cur = best = nums[0]\n"
            "    for x in nums[1:]:\n"
            "        cur = max(x, cur + x)\n"
            "        best = max(best, cur)\n"
            "    return best\n\n"
            "data = list(map(int, sys.stdin.read().split()))\n"
            "if data:\n"
            "    n = data[0]\n"
            "    print(max_subarray(data[1:1+n]))\n"
        ),
        "starter_c": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n;\n"
            "    if (scanf(\"%d\", &n) != 1 || n <= 0) return 0;\n"
            "    int x, cur, best;\n"
            "    scanf(\"%d\", &x);\n"
            "    cur = best = x;\n"
            "    for (int i = 1; i < n; i++) {\n"
            "        scanf(\"%d\", &x);\n"
            "        cur = (x > cur + x) ? x : cur + x;\n"
            "        if (cur > best) best = cur;\n"
            "    }\n"
            "    printf(\"%d\\n\", best);\n"
            "    return 0;\n"
            "}\n"
        ),
        "test_cases": [
            {"name": "Mixed array", "input_data": "9\n-2 1 -3 4 -1 2 1 -5 4\n", "expected_output": "6"},
            {"name": "All negative", "input_data": "4\n-8 -3 -6 -2\n", "expected_output": "-2"},
            {"name": "Single element", "input_data": "1\n42\n", "expected_output": "42"},
        ],
    },
    {
        "slug": "valid-parentheses",
        "title": "Valid Parentheses (Stack Invariant)",
        "topic": "Stacks & Strings",
        "difficulty": "Easy",
        "problem_statement": (
            "Read a bracket string s containing (), {}, [] from stdin. "
            "Print YES if balanced and properly nested, otherwise print NO."
        ),
        "starter_python": (
            "import sys\n\n"
            "s = sys.stdin.read().strip()\n"
            "pairs = {')': '(', ']': '[', '}': '{'}\n"
            "stack = []\n"
            "ok = True\n"
            "for ch in s:\n"
            "    if ch in '([{':\n"
            "        stack.append(ch)\n"
            "    elif ch in pairs:\n"
            "        if not stack or stack.pop() != pairs[ch]:\n"
            "            ok = False\n"
            "            break\n"
            "print('YES' if ok and not stack else 'NO')\n"
        ),
        "starter_c": (
            "#include <stdio.h>\n#include <string.h>\n\n"
            "int main(void) {\n"
            "    char s[2048];\n"
            "    if (scanf(\"%2047s\", s) != 1) return 0;\n"
            "    char st[2048];\n"
            "    int top = -1;\n"
            "    for (int i = 0; s[i]; i++) {\n"
            "        char c = s[i];\n"
            "        if (c == '(' || c == '[' || c == '{') st[++top] = c;\n"
            "        else {\n"
            "            if (top < 0) { printf(\"NO\\n\"); return 0; }\n"
            "            char open = st[top--];\n"
            "            if ((c == ')' && open != '(') || (c == ']' && open != '[') || (c == '}' && open != '{')) {\n"
            "                printf(\"NO\\n\"); return 0;\n"
            "            }\n"
            "        }\n"
            "    }\n"
            "    printf(top == -1 ? \"YES\\n\" : \"NO\\n\");\n"
            "    return 0;\n"
            "}\n"
        ),
        "test_cases": [
            {"name": "Balanced nested", "input_data": "{[()]}\n", "expected_output": "YES"},
            {"name": "Mismatched order", "input_data": "([)]\n", "expected_output": "NO"},
            {"name": "Unclosed opener", "input_data": "(((\n", "expected_output": "NO"},
        ],
    },
    {
        "slug": "binary-search-lower-bound",
        "title": "Binary Search Lower Bound",
        "topic": "Searching",
        "difficulty": "Medium",
        "problem_statement": (
            "Read n, n sorted integers, and target x from stdin. "
            "Print the first index i where arr[i] >= x, or n if all elements are smaller than x."
        ),
        "starter_python": (
            "import sys\n\n"
            "data = list(map(int, sys.stdin.read().split()))\n"
            "if data:\n"
            "    n = data[0]\n"
            "    arr = data[1:1+n]\n"
            "    x = data[1+n]\n"
            "    lo, hi = 0, n\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if arr[mid] < x:\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid\n"
            "    print(lo)\n"
        ),
        "starter_c": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n; if (scanf(\"%d\", &n) != 1) return 0;\n"
            "    int a[1000]; for (int i = 0; i < n && i < 1000; i++) scanf(\"%d\", &a[i]);\n"
            "    int x; scanf(\"%d\", &x);\n"
            "    int lo = 0, hi = n;\n"
            "    while (lo < hi) {\n"
            "        int mid = lo + (hi - lo) / 2;\n"
            "        if (a[mid] < x) lo = mid + 1;\n"
            "        else hi = mid;\n"
            "    }\n"
            "    printf(\"%d\\n\", lo);\n"
            "    return 0;\n"
            "}\n"
        ),
        "test_cases": [
            {"name": "Duplicate target", "input_data": "6\n1 2 4 4 4 7\n4\n", "expected_output": "2"},
            {"name": "Greater than all", "input_data": "4\n1 3 5 7\n10\n", "expected_output": "4"},
            {"name": "Smaller than all", "input_data": "4\n2 4 6 8\n1\n", "expected_output": "0"},
        ],
    },
]


def get_problem_by_slug(slug: Optional[str]) -> Optional[Dict]:
    if not slug:
        return None
    return next((p for p in CODING_PROBLEMS if p["slug"] == slug), None)
