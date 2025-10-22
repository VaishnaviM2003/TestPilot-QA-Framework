Feature: Login
  As an API client
  I want to authenticate
  So that I can call protected endpoints

  Scenario Outline: Successful and unsuccessful login
    When I POST "/auth/login" with username_or_email "<user>" and password "<pwd>"
    Then the response status should be <code>

    Examples:
      | user  | pwd       | code |
      | admin | admin123  | 200  |
      | admin | wrongpass | 401  |
