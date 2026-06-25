import os
#import subprocess
import datetime
import tkinter as tk
import cv2
import utils
from PIL import Image,ImageTk
import face_recognition
from test import test
import mediapipe as mp
import math

def eye_distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)



def recognize_face(frame):

    import face_recognition
    import os
    import cv2
    
    

    folder = r"C:\Attendance_project\known_people"

    known_encodings = []
    known_names = []

    for file in os.listdir(folder):
        path = os.path.join(folder, file)

        img = face_recognition.load_image_file(path)
        enc = face_recognition.face_encodings(img)

        if len(enc) > 0:
            known_encodings.append(enc[0])
            known_names.append(os.path.splitext(file)[0])

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_enc = face_recognition.face_encodings(rgb)

    if len(face_enc) == 0:
        return None

    face_enc = face_enc[0]

    matches = face_recognition.compare_faces(known_encodings, face_enc)

    if True in matches:
        return known_names[matches.index(True)]

    return None


class App:
    def __init__(self):
       self.main_window = tk.Tk()
       self.main_window.geometry('1200x520')

    # ---------------- UI FIRST ----------------
       self.webcam_label = utils.get_img_label(self.main_window)
       self.webcam_label.place(x=0, y=0, width=700, height=500)

       self.login_button_main_window = utils.get_button(
          self.main_window, 'login', 'blue', self.login
       )
       self.login_button_main_window.place(x=750, y=300)

       self.Register_button_main_window = utils.get_button(
          self.main_window, 'Register', 'black', self.Register
       )
       self.Register_button_main_window.place(x=750, y=400)
   
    # ---------------- BLINK SYSTEM ----------------
       self.blink_counter = 0
       self.blink_detected_final = False

       self.face_mesh = mp.solutions.face_mesh.FaceMesh(
           static_image_mode=False,
           max_num_faces=1,
         refine_landmarks=True
        )

    # ---------------- START CAMERA LAST ----------------
       self.add_webcam(self.webcam_label)
       self.blink_confirmed = False

    def start(self):
       self.main_window.mainloop()

    def add_webcam(self, label):
       if 'cap' not in self.__dict__:
          self.cap = cv2.VideoCapture(0)

       self._label = label
       self.process_webcam()


    def process_webcam(self):
        ret , frame = self.cap.read()
        self.recent_frame = frame
        if self.detect_blink(frame):
           self.blink_confirmed = True
        # converting to format which other than cv2 undertstand from BGR to RGB
        img_ = cv2.cvtColor(self.recent_frame,cv2.COLOR_BGR2RGB)

        #npw converting the array image read by tha cv2 to pillow format
        self.recent_Pil = Image.fromarray(img_)
        imgtk = ImageTk.PhotoImage(image=self.recent_Pil)# here converting in which the tk will understand
        self._label.imgtk = imgtk
        self._label.configure(image=imgtk)
       

        self._label.after(20, self.process_webcam)
       

        
        
    def detect_blink(self, frame):
       

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            return False

        landmarks = results.multi_face_landmarks[0].landmark

        top = landmarks[159]
        bottom = landmarks[145]
        left = landmarks[33]
        right = landmarks[133]

        vertical = eye_distance(top, bottom)
        horizontal = eye_distance(left, right)

        if horizontal == 0:
           return False

        ear = vertical / horizontal

        if ear < 0.20:
          self.blink_counter += 1
        else:
            if self.blink_counter >= 2:
               self.blink_counter = 0
               return True   # blink detected NOW
            self.blink_counter = 0

        return False
    def login(self):
        

        name = recognize_face(self.recent_frame)

        label = test(
            image=self.recent_frame,
            model_dir='C:\\Users\\shrut\\Downloads\\Face-Recognition-Attandance-System-Anti-Spoof-master\\anti_spoof_models',
            device_id=0
        )
       
    

        print("Name:", name)
        print("Label:", label)
       
        
        

        if label == 1 and self.blink_confirmed and name:
          utils.msg_box("Success", f"Welcome {name}")
          self.blink_confirmed = False
          self.blink_counter = 0

          from openpyxl import Workbook, load_workbook
          import os

          file = "attendance.xlsx"

          if not os.path.exists(file):
              wb = Workbook()
              ws = wb.active
              ws.append(["Name", "Time", "Status"])
              wb.save(file)

          wb = load_workbook(file)
          ws = wb.active

          ws.append([name, str(datetime.datetime.now()), "IN"])

          wb.save(file)

        else:
         utils.msg_box("Failed", "Face not recognized or spoof detected")
    def Register(self):
        self.register_new_window = tk.Toplevel(self.main_window)
        self.register_new_window.geometry('1200x520')
        #button
        self.accept_button = utils.get_button(self.register_new_window,'Accept','red',self.Accept)
        self.accept_button.place(x=750, y=300)
        self.tryagain_button = utils.get_button(self.register_new_window, 'Try Again', 'green', self.Try_Again)
        self.tryagain_button.place(x=750, y=400)

        self.capture_label = utils.get_img_label(self.register_new_window)
        self.capture_label.place(x=10, y=0, width=700, height=500)

        # we want to add a image not to capture the video inorder to save the image of the user
        self.add_img_to_label(self.capture_label)

        self.entry_text_register_new_user = utils.get_entry_text(self.register_new_window)
        self.entry_text_register_new_user.place(x=750, y=150)

        self.text_label_register_new_user = utils.get_text_label(self.register_new_window,'Please, Input username:')
        self.text_label_register_new_user.place(x=750, y=70)

    def add_img_to_label(self,label):
        imgtk = ImageTk.PhotoImage(image=self.recent_Pil)  # here converting in which the tk will understand
        label.imgtk = imgtk
        label.configure(image=imgtk)

        # we copied frames as we gonna use  opencv to save the image from the capture to our folder
        self.register_new_user_capture = self.recent_frame.copy()




    def Accept(self):
        # this for my directory u may have different directory
        # directory me save ho raha C:\\Users\\mynam\\FACE  RECOGNITION ATTANDANCE SYSTEM\\known people
        name = self.entry_text_register_new_user.get(1.0,"end-1c")# this text is to get the message from the box where the user wrote his or her name
        # saving the image into the database
        import os
        import cv2

        folder = r"C:\Attendance_project\known_people"

        if not os.path.exists(folder):
            os.makedirs(folder)
        frame = self.register_new_user_capture

        file_path = os.path.join(folder, f"{name}.jpg")
      
        cv2.imwrite(file_path, frame)
        utils.msg_box("Success!","You were registered successfully!")

        self.register_new_window.destroy()

    def Try_Again(self):
        self.register_new_window.destroy()


if __name__ == '__main__':
    obj = App()
    obj.start()