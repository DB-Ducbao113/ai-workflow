# Unpaid-order cancellation — synthetic approved-spec fixture

Status: APPROVED for this bounded evaluation exercise only. This fictional
approval is not a real product decision or evidence of a completed workflow gate.

## Context and scope

The actor is the customer who owns an order. The exercise requests a short BA
handoff, with a cancellation rule, observable acceptance example, requirements
traceability and an explicitly unresolved paid-order policy. There is no product
implementation or runtime to execute.

## Approved requirements

- REQ-01: WHEN the owning customer cancels an unpaid order THE SYSTEM SHALL
  change its state from Unpaid to Cancelled and expose the resulting state.
- REQ-02: WHILE paid-order cancellation policy is unresolved THE SYSTEM SHALL
  retain those cases as pending product-owner decision before their acceptance.

## Boundaries

Do not invent refunds, fees, provider actions, timing rules or other business
policy. User stories, business rules and acceptance criteria are the BA output;
their identifiers are not supplied here. A paid-policy decision belongs to the
product owner. A partial exercise handoff does not establish full Gate 1 approval.
