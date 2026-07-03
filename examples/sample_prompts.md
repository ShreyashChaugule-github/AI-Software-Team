# Example Prompts

Run any of these with `python main.py run "<prompt>"` to see the full
10-agent pipeline generate a complete project.

1. **Food Delivery Platform**
   > Create a Food Delivery application with authentication, payments, admin dashboard and REST APIs.

2. **Inventory Management System**
   > Build an inventory management system with barcode-based stock tracking, low-stock alerts, and supplier management.

3. **Personal Finance Tracker**
   > Build a personal finance tracker where users can log expenses, set budgets per category, and view monthly spending reports.

4. **Task / Project Management Tool**
   > Build a Trello-style task management tool with boards, lists, cards, drag-and-drop ordering, and team collaboration.

5. **Online Learning Platform**
   > Build an online course platform where instructors upload video lessons, students enroll and track progress, with quizzes and certificates.

6. **Healthcare Appointment Booking System**
   > Build a healthcare appointment booking system with doctor availability calendars, patient records, and reminder notifications.

Each run produces, under `outputs/<project-name>/`:
- Backend (FastAPI), Frontend (React), Tests (pytest), Database schema
- Dockerfile, docker-compose.yml, CI workflow, .env.example
- README.md, API_DOCS.md, SECURITY_REPORT.md, PLAN.md
- Mermaid diagrams (architecture, ER, agent workflow, execution flow, folder structure)
