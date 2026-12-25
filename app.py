import os
import qrcode
import cv2
import json
import datetime
import csv



def load_marked_details():
    marked = set()
    today = datetime.datetime.now().strftime('%Y-%m-%d')

    if os.path.exists('attendance.csv'):
        with open('attendance.csv', 'r') as file:
            reader = csv.DictReader(file)

            for row in reader:
                if row['time'].startswith(today):
                    marked.add(row['id'])

    return marked

def gen_qr_for_each_id():
    with open('student.json',"r") as file:
        student = json.load(file)
    os.makedirs("qr_codes", exist_ok=True)
    for stu in student:
        st_id = stu["id"]
        qr = qrcode.make(st_id)

        qr.save(f"qr_codes/{st_id}.png")
        print(f"qr code for {st_id}")


def load_students():
    with open('student.json', 'r') as file:
        return json.load(file)

gen_qr_for_each_id()

marked_details = load_marked_details()
students = load_students()

cap = cv2.VideoCapture(0)
detector = cv2.QRCodeDetector()
while True:
    ret,frame  = cap.read()
    if not ret:
        print("failed to grab frame")
        break
    cv2.imshow("QR CODE Scanner", frame)
    data, bbox, _ = detector.detectAndDecode(frame)
    if data:
        print(f"QR Code detected: {data}")
        points = bbox.astype(int)
        cv2.polylines(frame, [points], True, (0, 255, 0), 3)
        student_details = next((stu for stu in students if stu['id'] == data), None)

        if student_details:
            if student_details['id'] not in marked_details:

                attendance_record = {
                    "id": student_details['id'],
                    "name": student_details['name'],
                    "time": datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }

                with open('attendance.csv', 'a', newline='') as csvfile:
                    fieldnames = ['id', 'name', 'time']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                    if csvfile.tell() == 0:
                        writer.writeheader()

                    writer.writerow(attendance_record)

                marked_details.add(student_details['id'])

                print("Attendance marked successfully!")

            else:
                print(f"Attendance already marked today for {student_details['name']}")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cap.release()
cv2.destroyAllWindows()



