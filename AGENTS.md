# Agent notes

- Keep original submissions unchanged. When sync adds a problem, add its colocated `BehaviorTest.java`; CI fails without it.
- Each test names a specific behavior, a credible mistake it catches, and an independently justified expected result. Test contracts, not internal structure, and do not repeat implementation logic in assertions or mocks.
- Never delete or weaken a failing test just to make the suite pass.
