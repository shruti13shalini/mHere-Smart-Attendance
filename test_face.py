import face_recognition

img = face_recognition.load_image_file(r"C:\Attendance_project\known_people\shruti.jpg")
enc = face_recognition.face_encodings(img)

print(len(enc))