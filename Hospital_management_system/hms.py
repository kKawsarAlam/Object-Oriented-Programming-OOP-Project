from datetime import datetime
import json
from uuid import uuid4

# ===================== Core Classes =====================

class Person:  # Encapsulation: grouping attributes together
    """Base class for all people (Doctor, Patient)."""
    def __init__(self, name, age, gender, contact, id=None):
        self.id = id or str(uuid4())  # Object Identity
        self.name = name
        self.age = age
        self.gender = gender
        self.contact = contact


class Doctor(Person):  # Inheritance: Doctor IS-A Person
    def __init__(self, name, age, gender, contact, specialization, doctorVisit, id=None):
        super().__init__(name, age, gender, contact, id)  # Reuse Person attributes
        self.specialization = specialization
        self.doctorVisit = doctorVisit  # Encapsulation: Doctor-specific attributes


class Patient(Person):  # Inheritance: Patient IS-A Person
    def __init__(self, name, age, gender, contact, location, medical_history=None, id=None):
        super().__init__(name, age, gender, contact, id)  # Reuse Person attributes
        self.location = location  
        self.medical_history = medical_history or []  # Encapsulation: Patient-specific


class Appointment:  # Encapsulation
    def __init__(self, patient_id, doctor_id, date_time, appointment_type, details=None, id=None):
        self.id = id or str(uuid4())  # Object Identity
        self.patient_id = patient_id  # Composition: Appointment HAS-A Patient
        self.doctor_id = doctor_id    # Composition: Appointment HAS-A Doctor
        self.date_time = date_time
        self.appointment_type = appointment_type
        self.details = details or {}
        self.status = "scheduled"


class Billing:  # Encapsulation
    def __init__(self, patient_id, items, tax_rate=0.05, discount=0.0, id=None):
        self.id = id or str(uuid4())  # Object Identity
        self.patient_id = patient_id
        self.items = items
        self.tax_rate = tax_rate
        self.discount = discount
        self.created_at = datetime.now()

    def total(self):  # Abstraction: hides calculation details
        """Calculate total billing amount."""
        subtotal = sum(item['amount'] for item in self.items)
        taxed_total = subtotal * (1 + self.tax_rate)
        discount_amount = taxed_total * self.discount
        total = taxed_total - discount_amount
        return round(total, 2)


# ===================== Hospital System =====================

class HospitalSystem:  # Encapsulation: manages all operations
    """Main class managing doctors, patients, appointments, and billing."""
    def __init__(self):
        self.doctors = {}        
        self.patients = {}       
        self.appointments = {}   
        self.billings = {}       

    # -------- Doctor Operations --------
    def add_doctor(self):
        name = input("Enter Doctor Name: ")
        age = int(input("Enter Age: "))
        gender = input("Enter Gender (M/F): ")
        contact = input("Enter Contact Number: ")
        specialization = input("Enter Specialization: ")
        doctorVisit = input("Enter Doctor Visit Fee : ")

        doc = Doctor(name, age, gender, contact, specialization, doctorVisit)
        self.doctors[doc.id] = doc
        print(f"✅ Doctor '{doc.name}' added successfully\n")

    # -------- Patient Operations --------
    def add_patient(self):
        name = input("Enter Patient Name: ")
        age = int(input("Enter Age: "))
        gender = input("Enter Gender (M/F): ")
        contact = input("Enter Contact Number: ")
        location = input("Enter Patient Location: ")  # ✅ Added location input
        history = input("Enter Medical History (comma separated): ").split(",")

        pat = Patient(name, age, gender, contact, location, [h.strip() for h in history if h.strip()])
        self.patients[pat.id] = pat
        print(f"✅ Patient '{pat.name}' added successfully.\n")

    # -------- Appointment Operations --------
    def schedule_appointment(self):
        if not self.patients or not self.doctors:
            print("⚠️  Please add both patient and doctor first!\n")
            return

        print("\nAvailable Patients:")
        for pid, p in self.patients.items():
            print(f"{pid[:5]} - {p.name}")

        patient_id = input("Enter Patient ID: ")

        print("\nAvailable Doctors:")
        for did, d in self.doctors.items():
            print(f"{did[:5]} - {d.name} ({d.specialization}) - Visit: {d.doctorVisit} BDT")

        doctor_id = input("Enter Doctor ID: ")

        try: 
            date_str = input("Enter Appointment Date & Time (YYYY-MM-DD HH:MM): ") 
            date_time = datetime.strptime(date_str, "%Y-%m-%d %H:%M") 
        except ValueError: 
            print("❌ Invalid date format! Use YYYY-MM-DD HH:MM.\n") 
            return

        ap_type = input("Appointment Type (InPerson/Online): ").capitalize()
        details = {}

        if ap_type == "Inperson":
            details["room_number"] = input("Enter Room Number: ")
        else:
            details["video_link"] = input("Enter Video Link: ")

        ap = Appointment(patient_id, doctor_id, date_time, ap_type, details)
        self.appointments[ap.id] = ap  # Composition: HospitalSystem HAS-A Appointment
        print(f"Appointment scheduled successfully (ID: {ap.id[:5]}).\n")

    # -------- Billing Operations --------
    def create_billing(self):
        if not self.patients:
            print("⚠️  Add a patient first!\n")
            return

        print("\nAvailable Patients:")
        for pid, p in self.patients.items():
            print(f"{pid[:5]} - {p.name}")

        patient_id = input("Enter Patient ID: ")
        items = []

        while True:
            desc = input("Enter Item Description (or 'done' to finish): ")
            if desc.lower() == "done":
                break
            amount = float(input("Enter Amount: "))
            items.append({"desc": desc, "amount": amount})

        tax_rate = float(input("Enter Tax Rate (default 0.05): ") or 0.05)
        discount = float(input("Enter Discount (default 0.05): ") or 0.0)

        bill = Billing(patient_id, items, tax_rate, discount)
        self.billings[bill.id] = bill  # Composition: HospitalSystem HAS-A Billing

        print(f"✅ Billing created. Total = {bill.total()} BDT.\n")  # Polymorphism: total() works for any Billing object

    # -------- Display Summary --------
    def show_summary(self):
        print("\n========= Doctors Information =========")
        for d in self.doctors.values():
            print(f"{d.name} ({d.specialization}) | Contact: {d.contact} | Visit: {d.doctorVisit} BDT")

        print("\n========= Patients Information =========")
        for p in self.patients.values():
            print(f"Name: {p.name} | Age: {p.age} | Contact: {p.contact} | Location: {p.location}")  # ✅ Added location display

        print("\n========= Appointments =========")
        for a in self.appointments.values():
            formatted_time = a.date_time.strftime("%Y-%m-%d %H:%M")
            print(f"Appt ID: {a.id[:5]} | Patient: {a.patient_id[:5]} | "
                  f"Doctor: {a.doctor_id[:5]} | Time: {formatted_time} PM | Type: {a.appointment_type}")

        print("\n========= Billings =========")
        for b in self.billings.values():
            print(f"Patient: {b.patient_id[:5]} | Total: {b.total()} BDT")
        print("\n")


    # -------- Data Persistence --------
    def save_data(self):
        """Save all data to JSON file."""
        data = {
            "doctors": [vars(d) for d in self.doctors.values()],
            "patients": [vars(p) for p in self.patients.values()],
            "appointments": [
                {**vars(a), "date_time": a.date_time.isoformat()}
                for a in self.appointments.values()
            ],
            "billings": [
                {**vars(b), "created_at": b.created_at.isoformat()}
                for b in self.billings.values()
            ],
        }

        with open("hospital_data.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        print("💾 Data saved successfully.\n")


    def load_data(self):
        """Load all data from JSON file."""
        try:
            with open("hospital_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)

            self.doctors = {
                d["id"]: Doctor(
                    d["name"], d["age"], d["gender"], d["contact"],
                    d["specialization"], d.get("doctorVisit", "N/A"), d["id"]
                )
                for d in data["doctors"]
            }
            self.patients = {
                p["id"]: Patient(
                    p["name"], p["age"], p["gender"], p["contact"],
                    p.get("location", "Unknown"), p.get("medical_history", []), p["id"]
                )
                for p in data["patients"]
            }
            self.appointments = {
                a["id"]: Appointment(
                    a["patient_id"], a["doctor_id"],
                    datetime.fromisoformat(a["date_time"]),
                    a["appointment_type"], a["details"], a["id"]
                ) for a in data["appointments"]
            }
            self.billings = {
                b["id"]: Billing(
                    b["patient_id"], b["items"], b["tax_rate"], b["discount"], b["id"]
                ) for b in data["billings"]
            }
            print("📂 Data loaded successfully.\n")

        except FileNotFoundError:
            print("\n")
            print("⚠️  No saved data found. Starting fresh.\n")


# ===================== Main CLI =====================

def main():
    hs = HospitalSystem()
    hs.load_data()

    while True:
        print("""
========= HOSPITAL MANAGEMENT SYSTEM =========
1. Add Doctor
2. Add Patient
3. Appointment Schedule
4. Create Billing
5. View Summary
6. Exit
----------------------------------------------
""")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            hs.add_doctor()
        elif choice == "2":
            hs.add_patient()
        elif choice == "3":
            hs.schedule_appointment()
        elif choice == "4":
            hs.create_billing()
        elif choice == "5":
            hs.show_summary()
        elif choice == "6":
            hs.save_data()
            print("👋 Exiting system. Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.\n")

if __name__ == "__main__":
    main()
