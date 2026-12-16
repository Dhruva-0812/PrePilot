from sqlalchemy.orm import Session
from app.models.dsa_weekly import DSAProblem

CURATED_DSA_BANK = [
    # Easy (10)
    ("lc-two-sum", "Two Sum", "LeetCode", "https://leetcode.com/problems/two-sum/", "Arrays", "Hashing", "Easy", "Use a hash map to locate target complements in O(n) single pass.", ["Store seen value -> index in a dictionary."], "two-sum-sorted-input"),
    ("lc-valid-parentheses", "Valid Parentheses", "LeetCode", "https://leetcode.com/problems/valid-parentheses/", "Stacks", "Stack", "Easy", "Match opening and closing brackets cleanly using LIFO stack invariant.", ["Push openers, pop and verify on closers."], "valid-parentheses"),
    ("lc-best-time-stock", "Best Time to Buy and Sell Stock", "LeetCode", "https://leetcode.com/problems/best-time-to-buy-and-sell-stock/", "Arrays", "Greedy", "Easy", "Track running minimum price and maximum profit in one scan.", ["Maintain min_price seen so far."], None),
    ("lc-valid-anagram", "Valid Anagram", "LeetCode", "https://leetcode.com/problems/valid-anagram/", "Strings", "Hashing", "Easy", "Compare character frequency vectors of fixed size 26.", ["Increment for s, decrement for t."], None),
    ("lc-binary-search", "Binary Search", "LeetCode", "https://leetcode.com/problems/binary-search/", "Searching", "Binary Search", "Easy", "Halve sorted search space cleanly avoiding integer overflow.", ["Use mid = lo + (hi - lo) // 2."], "binary-search-lower-bound"),
    ("lc-reverse-linked-list", "Reverse Linked List", "LeetCode", "https://leetcode.com/problems/reverse-linked-list/", "Linked Lists", "Two Pointers", "Easy", "Rewire next pointers iteratively using prev, curr, next_node.", ["Save curr.next before mutating curr.next."], None),
    ("lc-merge-two-sorted-lists", "Merge Two Sorted Lists", "LeetCode", "https://leetcode.com/problems/merge-two-sorted-lists/", "Linked Lists", "Two Pointers", "Easy", "Splice nodes in non-decreasing order using a dummy sentinel node.", ["Use a dummy head to simplify edge cases."], None),
    ("lc-max-depth-bt", "Maximum Depth of Binary Tree", "LeetCode", "https://leetcode.com/problems/maximum-depth-of-binary-tree/", "Trees", "BFS/DFS", "Easy", "Compute tree height recursively or via level-order BFS.", ["Return 1 + max(left, right)."], None),
    ("hr-balanced-brackets", "Balanced Brackets", "HackerRank", "https://www.hackerrank.com/challenges/balanced-brackets/problem", "Stacks", "Stack", "Easy", "Validate nested bracket expressions across multiple test cases.", ["Ensure stack is empty at string end."], "valid-parentheses"),
    ("hr-compare-triplets", "Array Left Rotation", "HackerRank", "https://www.hackerrank.com/challenges/array-left-rotation/problem", "Arrays", "Two Pointers", "Easy", "Rotate array elements efficiently using reversal or modulo indexing.", ["Three-reversal trick works in O(1) space."], None),

    # Medium (15)
    ("lc-max-subarray", "Maximum Subarray", "LeetCode", "https://leetcode.com/problems/maximum-subarray/", "Arrays", "Dynamic Programming", "Medium", "Apply Kadane's recurrence to maintain best subarray ending at index i.", ["Reset current sum when extending hurts."], "kadane-max-subarray"),
    ("lc-longest-substr-no-repeat", "Longest Substring Without Repeating Characters", "LeetCode", "https://leetcode.com/problems/longest-substring-without-repeating-characters/", "Strings", "Sliding Window", "Medium", "Expand right pointer and jump left pointer past last seen duplicate.", ["Store last seen index of each char."], None),
    ("lc-3sum", "3Sum", "LeetCode", "https://leetcode.com/problems/3sum/", "Arrays", "Two Pointers", "Medium", "Sort array, fix one element, and run duplicate-skipping two pointers.", ["Skip identical adjacent values."], None),
    ("lc-container-most-water", "Container With Most Water", "LeetCode", "https://leetcode.com/problems/container-with-most-water/", "Arrays", "Two Pointers", "Medium", "Move the shorter vertical line inward to potentially find taller height.", ["Area is limited by min(h[l], h[r])."], None),
    ("lc-subarray-sum-k", "Subarray Sum Equals K", "LeetCode", "https://leetcode.com/problems/subarray-sum-equals-k/", "Arrays", "Hashing", "Medium", "Count prefix sums matching prefix - k in O(n) time.", ["Initialize seen = {0: 1}."], None),
    ("lc-search-rotated", "Search in Rotated Sorted Array", "LeetCode", "https://leetcode.com/problems/search-in-rotated-sorted-array/", "Searching", "Binary Search", "Medium", "Identify which half is sorted at each mid step to preserve O(log n).", ["Check if nums[lo] <= nums[mid]."], None),
    ("lc-merge-intervals", "Merge Intervals", "LeetCode", "https://leetcode.com/problems/merge-intervals/", "Sorting", "Greedy", "Medium", "Sort intervals by start time and merge overlapping boundaries.", ["Compare cur[0] <= prev[1]."], None),
    ("lc-daily-temperatures", "Daily Temperatures", "LeetCode", "https://leetcode.com/problems/daily-temperatures/", "Stacks", "Stack", "Medium", "Use a monotonic decreasing stack of indices to find next warmer day.", ["Pop while current temp > stack top temp."], None),
    ("lc-level-order-traversal", "Binary Tree Level Order Traversal", "LeetCode", "https://leetcode.com/problems/binary-tree-level-order-traversal/", "Trees", "BFS/DFS", "Medium", "Traverse tree breadth-first using deque sized per level.", ["Process len(queue) nodes per level."], None),
    ("lc-validate-bst", "Validate Binary Search Tree", "LeetCode", "https://leetcode.com/problems/validate-binary-search-tree/", "Trees", "BFS/DFS", "Medium", "Enforce strict (low, high) value bounds recursively down subtrees.", ["Pass min_val and max_val bounds."], None),
    ("lc-number-of-islands", "Number of Islands", "LeetCode", "https://leetcode.com/problems/number-of-islands/", "Graphs", "BFS/DFS", "Medium", "Flood-fill connected land components on a 2D grid.", ["Mark visited cells in-place or via set."], None),
    ("lc-course-schedule", "Course Schedule", "LeetCode", "https://leetcode.com/problems/course-schedule/", "Graphs", "BFS/DFS", "Medium", "Detect cycles in prerequisite DAG via Kahn's topological sort.", ["Track in-degrees and zero-indegree queue."], None),
    ("lc-coin-change", "Coin Change", "LeetCode", "https://leetcode.com/problems/coin-change/", "Dynamic Programming", "Dynamic Programming", "Medium", "Compute minimum coins for each amount 1..target via bottom-up DP.", ["Initialize dp[0] = 0, others inf."], None),
    ("lc-house-robber", "House Robber", "LeetCode", "https://leetcode.com/problems/house-robber/", "Dynamic Programming", "Dynamic Programming", "Medium", "Optimize non-adjacent sum in O(1) space using rolling two states.", ["dp[i] = max(dp[i-1], dp[i-2] + nums[i])."], None),
    ("hr-sparse-arrays", "Sparse Arrays / Frequency Queries", "HackerRank", "https://www.hackerrank.com/challenges/sparse-arrays/problem", "Hashing", "Hashing", "Medium", "Index string counts in O(N) for O(1) query lookups.", ["Precompute Counter over input strings."], None),

    # Hard (7)
    ("lc-trapping-rain-water", "Trapping Rain Water", "LeetCode", "https://leetcode.com/problems/trapping-rain-water/", "Arrays", "Two Pointers", "Hard", "Maintain left_max and right_max bounds to compute trapped water in O(1) space.", ["Advance the pointer with smaller height."], None),
    ("lc-min-window-substr", "Minimum Window Substring", "LeetCode", "https://leetcode.com/problems/minimum-window-substring/", "Strings", "Sliding Window", "Hard", "Expand right until all target counts satisfied, then shrink left tightly.", ["Track formed == required unique chars."], None),
    ("lc-largest-rect-hist", "Largest Rectangle in Histogram", "LeetCode", "https://leetcode.com/problems/largest-rectangle-in-histogram/", "Stacks", "Stack", "Hard", "Maintain monotonic increasing bar stack to compute max rectangle width.", ["Append sentinel height 0 at end."], None),
    ("lc-merge-k-lists", "Merge k Sorted Lists", "LeetCode", "https://leetcode.com/problems/merge-k-sorted-lists/", "Heaps", "Heaps", "Hard", "Maintain a min-heap of size k across current list heads.", ["Push (node.val, idx, node) to avoid tie error."], None),
    ("lc-word-ladder", "Word Ladder", "LeetCode", "https://leetcode.com/problems/word-ladder/", "Graphs", "BFS/DFS", "Hard", "Find shortest transformation sequence using unweighted BFS.", ["Use wildcard pattern buckets for neighbors."], None),
    ("lc-edit-distance", "Edit Distance", "LeetCode", "https://leetcode.com/problems/edit-distance/", "Dynamic Programming", "Dynamic Programming", "Hard", "Compute minimum insert/delete/replace operations on 2D DP grid.", ["Handle empty prefix base rows/cols."], None),
    ("hr-median-updates", "Find the Running Median", "HackerRank", "https://www.hackerrank.com/challenges/find-the-running-median/problem", "Heaps", "Heaps", "Hard", "Balance max-heap (lower half) and min-heap (upper half) on stream.", ["Keep heap size difference <= 1."], None),
]


def seed_dsa_problem_bank(db: Session) -> None:
    for slug, title, platform, url, topic, pattern, diff, summary, hints, code_slug in CURATED_DSA_BANK:
        exists = db.query(DSAProblem).filter(DSAProblem.slug == slug).first()
        if not exists:
            db.add(
                DSAProblem(
                    slug=slug,
                    title=title,
                    platform=platform,
                    url=url,
                    topic=topic,
                    pattern=pattern,
                    difficulty=diff,
                    summary=summary,
                    hints=hints,
                    is_original=False,
                    linked_code_slug=code_slug,
                )
            )
    db.commit()
