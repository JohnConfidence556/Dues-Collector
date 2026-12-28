from app import models
from app.database import Base, SessionLocal, engine

Base.metadata.create_all(bind=engine)

db = SessionLocal()

rep = models.User(
    name="Test Rep", email="rep@example.com", password_hash="not-a-real-hash"
)
db.add(rep)
db.commit()

collection = models.Collection(rep_id=rep.id, title="Departmental dues", amount=5000)
db.add(collection)
db.commit()

payment = models.Payment(
    collection_id=collection.id,
    student_name="Amaka Obi",
    matric_number="CSC/2023/001",
    student_email="amaka@example.com",
    reference="TEST-001",
)
db.add(payment)
db.commit()

print("share slug:", collection.slug)
print("payments:", [p.student_name for p in collection.payments])
print("owner:", collection.rep.name)

db.close()