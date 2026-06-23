# Library Management System (WEX 328 Phase-2)

A complete Library Management System developed with Python, FastAPI, Streamlit, and PostgreSQL. It uses the Books Dataset from Kaggle to seed an initial library inventory and provides a robust interface for librarians and students to manage books, borrowing transactions, reservations, and user accounts.

## Features

- **User Management:** Secure user registration and login with JWT authentication and password hashing.
- **Role-Based Access Control:** Differentiates between `Administrator`, `Librarian`, and `Student` roles.
- **Book Catalog:** Seeded from the Kaggle Books dataset. Supports search, filtering, adding, updating, and deleting books.
- **Borrowing & Returns:** Users can borrow available books and return them. Transactions and due dates are tracked.
- **Reservations:** Users can place reservations on books that are currently unavailable.
- **Reporting & Analytics:** View the most borrowed books, active users, currently borrowed books, overdue books, and monthly borrowing statistics.
- **Dockerized:** The entire system is containerized with Docker and Docker Compose for easy deployment.

## Technologies Used

- **Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL
- **Frontend:** Streamlit, Plotly (for analytics)
- **Containerization:** Docker, Docker Compose
- **Data processing:** Pandas (for dataset cleaning and ingestion)

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)
- Git (for version control)

### Installation & Running

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone https://github.com/yusufg848/wex328-lms-project.git
   cd wex328-lms-project
   ```

2. **Start the services with Docker Compose:**
   ```bash
   docker-compose up --build
   ```
   This will build and start three containers:
   - `db`: PostgreSQL database on port 5432
   - `backend`: FastAPI server on port 8000
   - `frontend`: Streamlit application on port 8501

3. **Database Seeding (First Run Only):**
   When you first start the application, the database will be empty. To ingest the Kaggle Books dataset, run the following command in a new terminal window:
   ```bash
   docker-compose exec backend python seed_data.py
   ```
   *Note: Ensure the dataset (`books.csv`) is present in the `data/` folder.*

4. **Access the Application:**
   - **Frontend UI:** Open your browser and go to `http://localhost:8501`
   - **Backend API Docs:** Open your browser and go to `http://localhost:8000/docs`

### Usage Instructions

- **Register:** Create an account by filling out the registration form on the Streamlit login page. You can choose your role (Student, Librarian, Administrator).
- **Login:** Use your new credentials to log in.
- **Manage Books:** Administrators and Librarians have access to the "Manage Books" tab to Add, Update, or Delete inventory.
- **Borrow/Reserve:** Search for books in the Catalog. If available, click "Borrow". If unavailable, click "Reserve".

## Project Structure

- `backend/`: FastAPI application code, database models, schemas, routers, and data seeding script.
- `frontend/`: Streamlit web interface for user interaction.
- `data/`: Contains the initial Kaggle Books dataset used for seeding.
- `docker-compose.yml`: Orchestration configuration for all services.
