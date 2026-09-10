from database import engine, Base
import models  # noqa: F401 - import so models are registered

print("Connecting to database...")
try:
    with engine.connect() as conn:
        print("Connection successful!")
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")
except Exception as e:
    print(f"Error: {e}")
