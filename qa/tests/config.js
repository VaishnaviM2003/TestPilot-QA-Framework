/**
 * Capstone Selenium + AI Agents Project Configuration
 * ----------------------------------------------------
 * This JS config mirrors Playwright-style structure but for our Pytest + Selenium + Allure setup.
 * It defines browser settings, retries, parallel workers, and integrated AI agents (non-LLM).
 */

module.exports = {
  project: {
    name: "Capstone Selenium QA",
    version: "1.0.0",
    description: "Hybrid Selenium + AI Agentic Test Automation Framework"
  },

  environment: {
    baseUrl: "https://automationexercise.com",
    browser: "chrome",
    headless: true,
    implicitWait: 5,
    explicitWait: 10
  },

  pytest: {
    workers: process.env.CI ? 4 : 2,
    retries: process.env.CI ? 2 : 0,
    reports: {
      junit: "reports/junit/test-results.xml",
      allure: "reports/allure-results",
      html: "reports/html-report",
      coverage: "reports/coverage"
    },
    use: {
      screenshotOnFailure: true,
      videoOnFirstRetry: true,
      trace: "on-first-retry"
    }
  },

  agents: {
    enabled: true,

    analysis_agent: {
      description: "Analyzes Allure JSON & generates summaries (post-run)",
      trigger: "post-run",
      output: "agents/outputs/analysis_summary.json"
    },

    test_design_agent: {
      description: "Proposes new test cases, data sets, and edge scenarios",
      trigger: "on-demand",
      output: "agents/outputs/test_suggestions.json"
    },

    locators_agent: {
      description: "Self-healing locator system (learns during runtime)",
      trigger: "during-runtime",
      memoryFile: "agents/outputs/locator_memory.json"
    },

    crawler_agent: {
      description: "Discovers pages and auto-generates POMs + test stubs",
      trigger: "manual",
      outputDir: "qa/pages/autogen/"
    },

    coordinator: {
      description: "Supervises all agents & writes unified output summary",
      output: "agents/outputs/coordinator_summary.json"
    }
  },

  reporters: [
    ["list"],
    ["html", { outputFolder: "reports/html-report", open: "never" }],
    ["junit", { outputFile: "reports/junit/test-results.xml" }],
    ["allure-pytest", { outputFolder: "reports/allure-results" }]
  ]
};
