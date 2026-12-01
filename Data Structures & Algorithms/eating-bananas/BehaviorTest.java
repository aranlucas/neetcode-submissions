public class BehaviorTest {
    public static void main(String[] args) {
        Solution solution = new Solution();
        if (solution.minEatingSpeed(new int[] {3, 6, 7, 11}, 8) != 4) throw new AssertionError("Round each pile up");
        if (solution.minEatingSpeed(new int[] {30, 11, 23, 4, 20}, 5) != 30) throw new AssertionError("One hour per pile");
        if (solution.minEatingSpeed(new int[] {1, 1}, 3) != 1) throw new AssertionError("Rate lower bound");

        // Speed 7 takes 999,999,994 hours. Speed 6 exceeds the budget.
        // Speed 3 takes 2,333,333,324 hours, beyond the int range.
        int pile = 999_999_994;
        if (solution.minEatingSpeed(new int[] {pile, pile, pile, pile, pile, pile, pile}, 1_000_000_000) != 7) {
            throw new AssertionError("Total hours exceed int range");
        }
    }
}
