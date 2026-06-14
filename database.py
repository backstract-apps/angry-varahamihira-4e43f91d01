

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-676945003eaa46f8bf5fdea22d7f7c9f-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0NTEwMDUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjNmMxLTE2MDEtNzc3ZS04YzU3LTdiZmZjOGVlNjcyNCJdfSwicnciOnsibnMiOlsiMDE5ZWM2YzEtMTYwMS03NzdlLThjNTctN2JmZmM4ZWU2NzI0Il19fSwicmlkIjoiNDNiYWNjMWYtMzI0MS00N2FiLWE0ODctZGYxZmI5Y2U0NjhhIn0.pwcEfpWUh__u90iGSXX0nipriYAAWlxiHvUl6eil2NtacQuP7FTjeOZ8sEAjvzuFu1gkmeMW13A4UFLLoABEAg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

