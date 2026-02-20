# sqllite and sqlalchemy 

from datetime import datetime
from flask import Flask,request,jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from flask_jwt_extended import JWTManager
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from werkzeug.security import generate_password_hash, check_password_hash



app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///placement.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "super-secret-key"  # change in production
jwt = JWTManager(app)

CORS(app, supports_credentials=True)

db = SQLAlchemy(app)


# create tabel user (id int primary key, name varchar(100), email varchar(100), )

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False) 
    role = db.Column(db.String(20), nullable=False)  # admin / student / company
    phone = db.Column(db.String(15))
    is_active = db.Column(db.Boolean, default=True)
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # one to one relationship one User has one StudentProfile
    student_profile = db.relationship(
        "StudentProfile",
        back_populates="user",
        uselist=False
    )

    # one to one relationship one User has one CompanyProfile
    company_profile = db.relationship(
        "CompanyProfile",
        back_populates="user",
        uselist=False
    )
# StudentProfile model
class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    # foriegn key one to one each StudentProfile belongs to one User
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
    department = db.Column(db.String(100))
    year = db.Column(db.Integer)
    cgpa = db.Column(db.Float)
    skills = db.Column(db.String(200))  # comma-separated
    resume = db.Column(db.String(200))
    placement_status = db.Column(
        db.String(50), default="Not Placed"
    )
    # one to one each StudentProfile belongs to one User
    user = db.relationship("User", back_populates="student_profile")
    #one to many relationship one Student can apply to many jobs
    applications = db.relationship(
        "Application",
        back_populates="student"
    )
#CompanyProfile model
class CompanyProfile(db.Model):
    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    # foriegn key one to one each CompanyProfile belongs to one User
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
    company_name = db.Column(db.String(150))
    industry = db.Column(db.String(100))
    website = db.Column(db.String(150))
    location = db.Column(db.String(100))
    company_size = db.Column(db.String(50))
    # one to one each CompanyProfile belongs to one User
    user = db.relationship("User", back_populates="company_profile")
    #one to many relationship one company can post many jobs
    jobs = db.relationship(
        "Job",
        back_populates="company"
    )
#job model
class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    # foriegn key many to one many jobs posted by 1 company
    company_id = db.Column(
        db.Integer,
        db.ForeignKey("company_profiles.id")
    )
    title = db.Column(db.String(150))
    description = db.Column(db.Text)
    skills = db.Column(db.String(200))
    salary = db.Column(db.String(50))
    job_type = db.Column(db.String(50), default="Full-time")
    is_approved = db.Column(db.Boolean, default=False)
    posted_at = db.Column(db.DateTime, default=datetime.utcnow)
    # many jobs posted by 1 company
    company = db.relationship("CompanyProfile", back_populates="jobs")
    #one to many one Job can have many Applications
    applications = db.relationship(
        "Application",
        back_populates="job"
    )
#application model
class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    # many to one many applications sent for one job
    job_id = db.Column(
        db.Integer,
        db.ForeignKey("jobs.id")
    )
    # many to one many applications sent by one student
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id")
    )
    status = db.Column(db.String(50), default="Applied")
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime)
    remarks = db.Column(db.String(200))
    # many to one many applications sent for one job
    job = db.relationship("Job", back_populates="applications")
    # many to one many applications sent by one student
    student = db.relationship("StudentProfile", back_populates="applications")




@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    # check required fields
    required = ["name", "email", "password", "role"]
    for field in required:
        if field not in data:
            return jsonify({"msg": f"{field} is required"}), 400

    # check existing user
    existing_user = User.query.filter_by(email=data["email"]).first()
    if existing_user:
        return jsonify({"msg": "Email already registered"}), 400

    # hash password
    hashed_password = generate_password_hash(data["password"])

    # create user
    new_user = User(
        name=data["name"],
        email=data["email"],
        password=hashed_password,
        role=data["role"],
        is_active=True,
        is_approved=False if data["role"] == "company" else True,
        created_at=datetime.utcnow()
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "msg": "User registered successfully",
        "user_id": new_user.id
    }), 201




@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    # check fields
    if not email or not password:
        return jsonify({"msg": "Email and password required"}), 400

    # find user
    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify({"msg": "Invalid email"}), 401

    # check password
    if not check_password_hash(user.password, password):
        return jsonify({"msg": "Invalid password"}), 401



    # create JWT token
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "role": user.role,
            "email": user.email
        }
    )


    return jsonify({
        "msg": "Login successful",
        "token": access_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }), 200




# =====================
# RUN
# =====================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        existing_admin = User.query.filter_by(name="admin").first()

        if not existing_admin:

            admin_db = User(
                name = 'admin',
                password ='admin',
                email = 'admin@gmail.com',
                role='Admin'
            )
            db.session.add(admin_db)
            db.session.commit()
    app.run(debug=True)