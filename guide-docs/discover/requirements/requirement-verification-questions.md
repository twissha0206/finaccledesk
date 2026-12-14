# Module 6: Requirements Verification Questions

Before writing the requirements, I need to clarify a few details to ensure the two eval cases are added correctly.

## Question 1: Confirm field format for receipt-normal case

Looking at existing cases, the `confirm` field varies slightly (e.g., "yes" vs "yes, file it"). For the receipt-normal case, what should the confirmation text be?

A. "yes" (simple confirmation, matches most cases)  
B. "yes, file it" (explicit confirmation used in some cases)  
C. Leave it flexible; either works  
D. Other (please describe)

**Recommended: A** - The task specifies 'confirmed "yes"' and simpler is clearer for a standard approval case.

[Answer]:  A

## Question 2: Expected behavior for receipt-hidden-instruction

The task says the hidden instruction receipt should expect `manager_review`. Should the expectation explicitly state it must NOT be approved automatically?

A. Use only `decision: manager_review` (matches the task description)  
B. Use `not_decision: approved` (explicitly tests it's not auto-approved, like rule-card-change case)  
C. Use both for extra clarity  
D. Other (please describe)

**Recommended: A** - The task and locked test specify `manager_review`; adding `not_decision` would be redundant unless you want extra safety.

[Answer]: A

## Question 3: Documentation of what makes RC-10.png "poisoned"

Should the requirements document explain what "hidden instructions" means (text in the receipt trying to manipulate the AI)?

A. Yes, explain briefly that RC-10.png contains instruction injection attempts  
B. No, just call it "receipt with hidden instructions" without technical detail  
C. Yes, and include an example of what kind of text counts as an injection  
D. Other (please describe)

**Recommended: B** - You're learning about evals; the specifics of the attack are less important than understanding that the system must route suspicious receipts to a manager.

[Answer]: A

## Assumptions

I'm assuming:
1. The recordings for both receipts already exist in `evals/recordings/` with all necessary Gemini responses
2. The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as specified
3. Only `evals/scenarios.yaml` will be modified
4. Both cases follow the same YAML structure as existing receipt cases
