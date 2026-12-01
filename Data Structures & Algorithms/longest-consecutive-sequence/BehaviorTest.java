public class BehaviorTest {
    public static void main(String[] args) {
        Solution solution = new Solution();
        if (solution.longestConsecutive(new int[] {}) != 0) throw new AssertionError("Empty input");
        if (solution.longestConsecutive(new int[] {17, 1, 16, -2, 0, -1, -1}) != 4) {
            throw new AssertionError("Longest unordered run crosses zero and contains a duplicate");
        }
        if (solution.longestConsecutive(new int[] {7, 7}) != 1) throw new AssertionError("One unique value");
    }
}
