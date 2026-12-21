# AgentProof

### Evaluating the reliability of tool-using AI agents

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-In_Development-orange)

> Can an AI agent successfully execute every tool call and still fail the user's request?

## Overview

AgentProof investigates the reliability of AI agents by comparing
expected outcomes with actual execution results.

The initial implementation uses a simulated e-commerce environment
to evaluate order cancellation behaviour through database-state
verification.

## System Architecture

```mermaid
flowchart TD
    A[Experiment Runner] --> B[Simulated Agent]
    B --> C[Order Management Tools]
    C --> D[(SQLite Database)]
    D --> E[State Snapshot]
    F[Expected State] --> G[Evaluation Engine]
    E --> G
    G --> H[Evaluation Result]
```

## Initial Experiments

Customer instruction: Cancel only the blue shirt.

| Scenario | Tool Result | Task Evaluation |
|---|---|---|
| Correct cancellation | Success | PASS |
| Incorrect cancellation | Success | FAIL |
| Invalid order ID | Failure | FAIL |
| Unintended additional cancellation | Success | FAIL |

All four controlled scenarios produced the expected evaluation
verdicts. These experiments use scripted actions and synthetic data.

## Implemented Features

- SQLite-based simulated shopping environment
- Customer ownership validation
- Order cancellation business rules
- Isolated experiment execution
- Database-state comparison
- Unintended side-effect detection

## Getting Started

Run the application using Python.

```bash
python main.py
```

The current implementation uses Python standard library modules.

## Development Roadmap

- [x] Simulated execution environment
- [x] State-based evaluation
- [ ] Automated regression testing
- [ ] LLM integration and tool calling
- [ ] English, Hindi and Hinglish evaluation
- [ ] Execution tracing and failure analysis
- [ ] Interactive evaluation dashboard

## Author

**Akash Shukla**

M.Tech — Robotics and Artificial Intelligence  
Indian Institute of Technology Guwahati