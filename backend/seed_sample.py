"""Seed dữ liệu mẫu (hư cấu) vào DB mới.

Khác với seed.py/seed_chi_1_3.py: script này tự tạo family và user cần thiết
nếu chưa có, và chỉ tạo quan hệ SPOUSE một lần cho mỗi cặp vợ chồng.

Chạy: python seed_sample.py
Tài khoản tạo sẵn: username=sample_admin, password=sample123
"""
import json
import uuid
from pathlib import Path

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Family, Person, Relationship, User

app = create_app()

SAMPLE_FAMILY_ID = "5c1e7a2a-0000-4000-8000-00000000a001"
SAMPLE_USER_ID = "5c1e7a2a-0000-4000-8000-00000000b001"


def ensure_prerequisites():
    if not db.session.get(Family, SAMPLE_FAMILY_ID):
        db.session.add(
            Family(
                id=SAMPLE_FAMILY_ID,
                name="Họ Lê (dữ liệu mẫu)",
                description="Gia phả hư cấu dùng để thử nghiệm giao diện",
            )
        )
    if not db.session.get(User, SAMPLE_USER_ID):
        db.session.add(
            User(
                id=SAMPLE_USER_ID,
                username="sample_admin",
                email="sample@local.test",
                password_hash=generate_password_hash("sample123"),
                role="admin",
            )
        )
    db.session.flush()


def seed_sample():
    with app.app_context():
        file_path = Path(__file__).parent / "data" / "sample_family.json"
        with open(file_path, encoding="utf-8") as f:
            persons = json.load(f)

        try:
            ensure_prerequisites()

            for body in persons:
                data = body.get("data", {})
                db.session.add(
                    Person(
                        id=body["id"],
                        family_id=SAMPLE_FAMILY_ID,
                        user_id=None,
                        full_name=data.get("fullName", ""),
                        avatar="/male.png" if data.get("gender") == "M" else "/female.png",
                        gender=data.get("gender", ""),
                        hometown=data.get("hometown", ""),
                        current_address=data.get("currentAddress", ""),
                        education=data.get("education", ""),
                        notes=data.get("notes", ""),
                        sibling_index=data.get("siblingIndex", 0),
                    )
                )
            db.session.flush()

            seen_spouse_pairs = set()
            for body in persons:
                person_id = body["id"]
                rels = body.get("rels", {})

                for parent_id in rels.get("parents", []):
                    db.session.add(
                        Relationship(
                            id=str(uuid.uuid4()),
                            person_id=parent_id,
                            related_person_id=person_id,
                            relation_type="PARENT",
                        )
                    )

                for spouse_id in rels.get("spouses", []):
                    pair = tuple(sorted((person_id, spouse_id)))
                    if pair in seen_spouse_pairs:
                        continue
                    seen_spouse_pairs.add(pair)
                    db.session.add(
                        Relationship(
                            id=str(uuid.uuid4()),
                            person_id=pair[0],
                            related_person_id=pair[1],
                            relation_type="SPOUSE",
                        )
                    )

            db.session.commit()
            print(f"Seed sample completed: {len(persons)} persons")
        except Exception as e:
            db.session.rollback()
            print(f"Seed sample failed: {e}")
            raise


if __name__ == "__main__":
    seed_sample()
