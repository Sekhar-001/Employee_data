from flask import Flask, render_template, request, redirect
from pymongo import MongoClient
from datetime import datetime

app = Flask(__name__)

# ----------------------------
# MongoDB Connection
# ----------------------------
client = MongoClient("mongodb://localhost:27017/")
db = client["Employees_db"]     # Must match Compass exactly
employees = db["data"]          # Your collection name
logs = db["logs"]               # Will auto-create

# ----------------------------
# HOME PAGE
# ----------------------------
@app.route('/')
def home():
    return render_template("index.html")

# ----------------------------
# ADD EMPLOYEE (INSERT + LOG)
# ----------------------------
@app.route('/add', methods=['POST'])
def add_employee():
    emp_id = int(request.form['emp_id'])
    name = request.form['name']
    department = request.form['department']
    salary = int(request.form['salary'])

    employees.insert_one({
        "_id": emp_id,
        "name": name,
        "department": department,
        "salary": salary,
        "updatedAt": datetime.now()
    })

    # Trigger-like logging
    logs.insert_one({
        "action": "INSERT",
        "employee_id": emp_id,
        "timestamp": datetime.now()
    })

    return redirect('/')

# ----------------------------
# UPDATE SALARY (UPDATE + LOG)
# ----------------------------
@app.route('/update', methods=['POST'])
def update_salary():
    emp_id = int(request.form['emp_id'])
    new_salary = int(request.form['new_salary'])

    employees.update_one(
        {"_id": emp_id},
        {"$set": {
            "salary": new_salary,
            "updatedAt": datetime.now()
        }}
    )

    # Trigger-like logging
    logs.insert_one({
        "action": "UPDATE",
        "employee_id": emp_id,
        "timestamp": datetime.now()
    })

    return redirect('/')

# ----------------------------
# DAILY ACTIVITY REPORT (VIEW)
# ----------------------------
@app.route('/report')
def report():
    daily_report = logs.aggregate([
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m-%d",
                        "date": "$timestamp"
                    }
                },
                "total_actions": {"$sum": 1}
            }
        }
    ])

    return render_template("report.html", report=daily_report)

# ----------------------------
# RUN APP
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)