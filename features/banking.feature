Feature: Digital banking transactions

  Scenario: Successful fund deposit
    Given a customer with funded bank accounts
    When the customer deposits 5000 rupees
    Then the transaction should succeed
    And the savings balance should be 15000 rupees

  Scenario: Successful fund withdrawal
    Given a customer with funded bank accounts
    When the customer withdraws 2000 rupees
    Then the transaction should succeed
    And the savings balance should be 8000 rupees

  Scenario: Successful fund transfer
    Given a customer with funded bank accounts
    When the customer transfers 3000 rupees
    Then the transaction should succeed
    And the savings balance should be 7000 rupees
    And the current balance should be 3000 rupees

  Scenario: Insufficient funds rejection
    Given a customer with funded bank accounts
    When the customer withdraws 15000 rupees
    Then the transaction should be rejected
    And the savings balance should be 10000 rupees
