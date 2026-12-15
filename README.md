# DispatchCore
# DispatchCore

A lightweight notification delivery backend built with **FastAPI** and **PostgreSQL**.

DispatchCore aims to provide a simple REST API for accepting, storing, and asynchronously processing notification requests, starting with email delivery.

## Project Goals

- Build a clean and maintainable backend.
- Validate notification requests using Pydantic.
- Persist notification data in PostgreSQL.
- Process email delivery asynchronously.
- Track notification delivery status.
- Handle errors and test critical application workflows.

## Planned Tech Stack

- **Language:** Python
- **Backend:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy 2.0
- **Validation:** Pydantic
- **Migrations:** Alembic
- **Testing:** Pytest
- **Version Control:** Git & GitHub

## Planned Workflow

1. Client submits a notification request through the REST API.
2. FastAPI validates the incoming request.
3. The notification is stored in PostgreSQL.
4. A background task handles email delivery.
5. The notification status is updated based on the delivery result.

## Project Structure

The codebase will be organized as the project develops.

```text
dispatch-core/
├── app/
│   ├── routes/
│   ├── schemas/
│   ├── models/
│   ├── services/
│   ├── database/
│   └── adapters/
├── tests/
├── alembic/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Development Status

🚧 **Under active development**

The project is being developed incrementally, with an emphasis on understanding backend fundamentals, writing testable code, and keeping the architecture practical.

## Future Improvements

- Retry handling for failed deliveries.
- Improved logging and error handling.
- Additional notification channels.
- Duplicate request prevention.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
