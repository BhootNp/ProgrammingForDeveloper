"""
Question 2: Hydropower Plant Cascade Efficiency

Problem:
Find the maximum total power generation (path sum) in a binary tree where nodes 
represent power generation (positive) or environmental cost (negative).
The path must be a continuous sequence of connected nodes.

Logic:
We use a recursive Depth-First Search (DFS) approach. 
For each node, we calculate the maximum gain we can get from its left and right 
subtrees. If a subtree's gain is negative, we ignore it (take 0).
The max path passing through the current node would be: 
node.val + left_gain + right_gain.
We track the global maximum across all nodes.
"""

from typing import Optional, List

class TreeNode:
    """Definition for a binary tree node."""
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

class HydropowerOptimizer:
    """
    Class to calculate the maximum power generation from a cascade of plants.
    """
    def __init__(self):
        # Global variable to track the maximum path sum found so far
        self.max_generation = float('-inf')

    def calculate_max_generation(self, root: Optional[TreeNode]) -> int:
        """
        Calculates the maximum power generation from any continuous path.
        """
        self.max_generation = float('-inf')  # Reset for new calculation
        self._get_max_gain(root)
        return int(self.max_generation)

    def _get_max_gain(self, node: Optional[TreeNode]) -> int:
        """
        Recursive helper to find the max gain extending downwards from a node.
        """
        if not node:
            return 0

        # Recursively get the max gain from left and right children.
        # If the gain is negative, we treat it as 0 (we don't include that path).
        left_gain = max(self._get_max_gain(node.left), 0)
        right_gain = max(self._get_max_gain(node.right), 0)

        # The max path sum with 'node' as the highest point (the "bend" in the path)
        current_path_sum = node.val + left_gain + right_gain

        # Update the global maximum if the current path is better
        self.max_generation = max(self.max_generation, current_path_sum)

        # Return the max gain if we continue the path up to the parent
        return node.val + max(left_gain, right_gain)

def build_tree_from_list(nodes: List[Optional[int]]) -> Optional[TreeNode]:
    """
    Helper function to build a binary tree from a list (level-order traversal).
    """
    if not nodes:
        return None
    
    root = TreeNode(nodes[0])
    queue = [root]
    i = 1
    while queue and i < len(nodes):
        node = queue.pop(0)
        
        # Left child
        if i < len(nodes) and nodes[i] is not None:
            node.left = TreeNode(nodes[i])
            queue.append(node.left)
        i += 1
        
        # Right child
        if i < len(nodes) and nodes[i] is not None:
            node.right = TreeNode(nodes[i])
            queue.append(node.right)
        i += 1
        
    return root

def main():
    """
    Main function to run examples from the problem description.
    """
    print("--- Question 2: Hydropower Plant Cascade Efficiency ---")
    optimizer = HydropowerOptimizer()

    # Example 1: root = [1, 2, 3]
    # Structure: 1 is root, 2 is left, 3 is right. Max path: 2 -> 1 -> 3
    tree1 = build_tree_from_list([1, 2, 3])
    result1 = optimizer.calculate_max_generation(tree1)
    print(f"Example 1 Input (Tree List): [1, 2, 3]")
    print(f"Example 1 Output (Max Generation): {result1}")
    print(f"Expected: 6\n")

    # Example 2: root = [-10, 9, 20, None, None, 15, 7]
    # Structure: -10 is root, 9 is left, 20 is right. 
    # 20 has children 15 (left) and 7 (right). Max path: 15 -> 20 -> 7
    tree2 = build_tree_from_list([-10, 9, 20, None, None, 15, 7])
    result2 = optimizer.calculate_max_generation(tree2)
    print(f"Example 2 Input (Tree List): [-10, 9, 20, null, null, 15, 7]")
    print(f"Example 2 Output (Max Generation): {result2}")
    print(f"Expected: 42\n")

if __name__ == "__main__":
    main()
