from datetime import datetime, timedelta
from pydoc import render_doc
from dateutil.relativedelta import relativedelta
import sqlite3
import os
import subprocess
import platform
from pathlib import Path
import shutil
import warnings
from select import select

warnings.filterwarnings("ignore", category=DeprecationWarning)

# -----------------------
# Connecting to the database
# -----------------------
conn = sqlite3.connect('university.db')
cursor = conn.cursor()

# -----------------------------------
# Create tables if they do not exist

# Student table
cursor.execute('''
CREATE TABLE IF NOT EXISTS students (
    username INTEGER PRIMARY KEY,
    password INTEGER,
    name TEXT
)
''')

# Master's table
cursor.execute('''
CREATE TABLE IF NOT EXISTS teachers (
    username INTEGER PRIMARY KEY,
    password INTEGER,
    name TEXT
)
''')

# Lesson schedule
cursor.execute('''
CREATE TABLE IF NOT EXISTS lessons (
    lesson TEXT,
    teacher TEXT,
    capacity INTEGER
)
''')

# Request table
cursor.execute('''
CREATE TABLE IF NOT EXISTS requests (
    lesson TEXT,
    teacher TEXT,
    datas_student TEXT , 
    times_student TEXT ,
    datas_teacher TEXT ,
    times_teacher TEXT ,
    student_username INTEGER,
    student_name TEXT,
    status TEXT
)
''')

# Defense table
cursor.execute('''
CREATE TABLE IF NOT EXISTS defense (
   time_requests_d TEXT ,
   time_teacher TEXT,
   time_defense TEXT ,
   student_name TEXT ,
   referee_internal TEXT,
   referee_foreign TEXT,
   student_username INTEGER ,
   statuse_d TEXT,
   scor1 TEXT,
   scor2 TEXT,
   cod_teacher1 TEXT,
   cod_teacher2 TEXT,
   nameteacher TEXT 
)
''')

conn.commit()

# -----------------------
# Initial data
# -----------------------
info_student = [
    (403103120, 12, "Ali"),
    (403103121, 23, "Sara"),
    (403103122, 1, "ava"),
    (403103123, 3, "mari"),
    (403103124, 4, "hasan")
]
info_teacher = [
    (110103120, 12, "Cksravi"),
    (110103121, 23, "Javad"),
    (110103122, 22, "haha"),
    (110103123, 24, "jj")
]

# Adding basic information to the database
for u, p, n in info_student:
    cursor.execute('SELECT * FROM students WHERE username = ? AND password = ? AND name = ?', (u, p, n))
    Examination = cursor.fetchall()
    if Examination:
        break
    else:
        cursor.execute('INSERT OR IGNORE INTO students VALUES (?, ?, ?)', (u, p, n))

for u, p, n in info_teacher:
    cursor.execute('SELECT * FROM teachers WHERE username = ? AND password = ? AND name = ?', (u, p, n))
    Examination = cursor.fetchall()
    if Examination:
        break
    else:
        cursor.execute('INSERT OR IGNORE INTO teachers VALUES (?, ?, ?)', (u, p, n))

lessons_data = [
    ("math", "Cksravi", 3),
    ("math", "Javad", 5),
    ("cins", "Cksravi", 2),
]

for lesson, teacher, capacity in lessons_data:
    cursor.execute('SELECT * FROM lessons WHERE lesson = ? AND teacher = ?', (lesson, teacher))
    Examination = cursor.fetchall()
    if Examination:
        break
    else:
        cursor.execute('INSERT OR IGNORE INTO lessons VALUES (?, ?, ?)', (lesson, teacher, capacity))

conn.commit()


# -----------------------
# Search function
# -----------------------
def serch():
    '''
    this is section to see and search all defense files
    '''
    all_defense = Path("all_defense")
    if all_defense.exists():
        files = list(all_defense.iterdir())
        if files:
            for file in files:
                if file.is_file():
                    print("-", file.name)
            file_to_open = input("Enter file name to open:").strip()
            if file_to_open:
                file_path = all_defense / file_to_open
                if file_path.exists():
                    if platform.system() == "Windows":
                        os.startfile(file_path)
                    elif platform.system() == "Darwin":
                        subprocess.run(["open", str(file_path)])
                    else:
                        subprocess.run(["xdg-open", str(file_path)])
                else:
                    print("file not found.")
        else:
            print("No files in all_defense folder.")
    else:
        print("all_defense folder does not exist.")


# -----------------------
# login section
# -----------------------
Number_of_attempts = 1
a = ''

while True:
    username = int(input('Enter your username: '))
    password = int(input('Enter your password: '))

    cursor.execute('SELECT * FROM students WHERE username = ? AND password = ?', (username, password))
    student = cursor.fetchall()

    cursor.execute('SELECT * FROM teachers WHERE username = ? AND password = ?', (username, password))
    teacher = cursor.fetchall()

    # Creating a folder for people whose users exist
    if student:
        print(f"\n**Welcome {student[0][2]}**")
        a = 'Entered'
        user_type = 'student'
        user_name = student[0][2]

        student_folder = Path(f"/home/mohammad/git/fater/info_student/{username}")
        student_folder.mkdir(parents=True, exist_ok=True)

    elif teacher:
        print(f"\n**Welcome doctor {teacher[0][2]}**")
        a = 'Entered'
        user_type = 'teacher'
        user_name = teacher[0][2]

        student_folder = Path(f"/home/mohammad/git/fater/info_student/{username}")
        student_folder.mkdir(parents=True, exist_ok=True)

    else:
        if Number_of_attempts >= 3:
            print('The number of errors is too high, try again later.\nPlease wait 30 seconds...')
            wait = datetime.now() + timedelta(seconds=30)
            while datetime.now() < wait:
                pass
            Number_of_attempts = 1
        else:
            print('\nWrong password or username, try again.')
            Number_of_attempts += 1
        continue

    if a == 'Entered':
        break

# -----------------------
# Student section
# -----------------------
if user_type == 'student':
    while True:
        selest_sid = input("\nWhich section do you want ( 1=Thesis,  2=Defense, 3=Defense status, 4=Search , 5=Exit) :")
        # Thesis Application Section
        if selest_sid in ['1', 'Thesis', 'thesis']:
            choice = input("\nDo you want to choose a unit (y/n)? ")
            if choice.lower() in ['y', 'yes']:
                cursor.execute('SELECT lesson, teacher, capacity FROM lessons')
                lessons = cursor.fetchall()
                print("\nAvailable lessons:")
                for l, t, c in lessons:
                    print(f"Lesson: {l} | Teacher: {t} | Capacity: {c}")

                while True:
                    name_dars = input("Name of the lesson? ")
                    name_teacher = input("Name of the teacher? ").capitalize()

                    cursor.execute('SELECT capacity FROM lessons WHERE lesson=? AND teacher=?',
                                   (name_dars, name_teacher))
                    result = cursor.fetchone()

                    if result:
                        capacity = result[0]
                        if capacity > 0:

                            cursor.execute('SELECT status FROM requests WHERE student_username=?', (username,))
                            existing_request = cursor.fetchone()

                            now = datetime.now()
                            data = now.strftime('%Y-%m-%d')
                            time = now.strftime('%H:%M:%S')

                            if existing_request:
                                if existing_request[0] == 'rejection':
                                    cursor.execute('UPDATE lessons SET capacity=? WHERE lesson=? AND teacher=?',
                                                   (capacity - 1, name_dars, name_teacher))

                                    cursor.execute(
                                        'UPDATE requests SET lesson=? , teacher=? , status=? ,datas_student=?, times_student=?  WHERE student_username=?',
                                        (name_dars, name_teacher, 'pending', data, time, username))
                                    conn.commit()

                                    print(f"\nYour request has been sent to Professor {name_teacher}.")
                                    break
                                else:
                                    print(
                                        f"\nYou have already requested this lesson with this teacher. You cannot request it again.")
                            else:
                                cursor.execute('UPDATE lessons SET capacity=? WHERE lesson=? AND teacher=?',
                                               (capacity - 1, name_dars, name_teacher))
                                cursor.execute('INSERT INTO requests VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                               (
                                                   name_dars, name_teacher, data, time, 'emty', 'emty', username,
                                                   user_name,
                                                   'pending'))
                                conn.commit()

                                print(f"\nYour request has been sent to Professor {name_teacher}.")
                            break
                        else:
                            print("Sorry, no capacity left for this lesson.")
                    else:
                        print("Incorrect teacher or lesson name, try again.")
            continue


        # Defense and save sending section in all_defense
        elif selest_sid in ['2', 'Defense', 'defense']:
            cursor.execute('SELECT status , datas_teacher FROM requests WHERE student_username=?', (username,))
            status_r = cursor.fetchall()
            for status, data2 in status_r:
                now = datetime.now()
                data2 = datetime.strptime(data2,"%Y-%m-%d")
                if now > data2 + timedelta(days=90):
                    file = ''
                    image = ''
                    if status == 'approval':
                        cursor.execute('SELECT time_requests_d FROM defense WHERE student_username=?', (username,))
                        rqu = cursor.fetchall()
                        if rqu == []:
                            while True:
                                Request = input("\nDo you want to apply for a defense (y/n)? ")
                                if Request.lower() in ['y', 'yes']:
                                    today = datetime.now()

                                    print("\nYou are allowed to request a defense.")
                                    print(
                                        "!!!You must provide two photos for this section, one for defense information and the second for the same information in English!!!\n")

                                    # Get image
                                    image_path_input = input(r"Enter the full path of your defense image: ").strip()
                                    image_path = Path(image_path_input)
                                    if image_path.exists() and image_path.is_file():
                                        student_folder = Path(r"/home/mohammad/git/fater/info_student") / str(username)
                                        student_folder.mkdir(parents=True, exist_ok=True)
                                        destination = student_folder / image_path.name
                                        shutil.copy(image_path, destination)
                                        print("image saved")
                                        image = 'True'
                                    else:
                                        print("Image does not exist. Please check the path again . try again.")
                                        continue

                                    # Download the defense file
                                    file_path_input = input(r"Enter the full path of your defense file: ").strip()
                                    file_path = Path(file_path_input)
                                    if file_path.exists() and file_path.is_file():
                                        # Save to student folder
                                        student_folder = Path(r"/home/mohammad/git/fater/info_student") / str(username)
                                        student_folder.mkdir(parents=True, exist_ok=True)
                                        destination = student_folder / file_path.name
                                        shutil.copy(file_path, destination)

                                        # Save to backup folder
                                        backup_folder = Path("all_defense")
                                        backup_folder.mkdir(parents=True, exist_ok=True)
                                        dest = backup_folder / file_path.name
                                        shutil.copy(file_path, dest)

                                        print("file saved")
                                        file = 'True'
                                    else:
                                        print("File does not exist. Please check the path again . try again.")
                                        continue

                                    if file == 'True' and image == 'True':
                                        q = input("\nRequest for a defense hearing(y/n)? ")
                                        if q.lower() in ['y', 'yes']:
                                            cursor.execute(
                                                "SELECT student_username , student_name , teacher FROM requests WHERE student_username=?",
                                                (username,))
                                            student = cursor.fetchall()
                                            for usernaem, name, nameteacher in student:
                                                cursor.execute(
                                                    'INSERT OR IGNORE INTO defense VALUES (?, ?, ?, ?, ?, ?, ?, ?, ? ,? ,? ,? ,?)',
                                                    (today, 'empty', 'empty', name, 'empty', 'empty', usernaem,
                                                     'Under review', 'empty', 'empty', 'empty', 'empty', nameteacher))
                                                conn.commit()
                                                print("Registered")
                                                break
                                        else:
                                            break
                                else:
                                    a = 'f'
                                    break

                            if a == 'f':
                                break

                        else:
                            print("You have already applied.")

                else:
                    print("It has not been three months since your request for approval by the professor.")

            continue

        # Defense status display
        elif selest_sid in ['3', 'Defense status', 'defense status']:
            cursor.execute(
                "SELECT statuse_d , time_defense , referee_internal , referee_foreign , scor1 ,scor2 FROM defense WHERE student_username=?",
                (username,))
            info_r = cursor.fetchall()
            for (status, defense, referee1, referee2, scor1, scor2) in info_r:
                if status in ['Under review', 'approval', 'rejection']:
                    q = input("\nDo you want to see status defense (y/n)? ")
                    if q.lower() in ['y', 'yes']:
                        if status == 'Under review':
                            print(f"status : {status}")
                            break
                        elif status == 'approval':
                            print(
                                f"status : {status} | time defense : {defense} | referee inrtnal : {referee1}__scor : {scor1}| referee foreign : {referee2}__scor : {scor2}")
                            break
                        else:
                            print(f"status : {status}")
                            break
                    else:
                        break
            continue

        # Calling the search function
        elif selest_sid in ['4', 'Search', 'search']:
            a = input("\nDo you want to view other people's defense files (y/n)?")
            if a.lower() in ['y', 'yes']:
                serch()
            continue

        elif selest_sid in ['5', 'Exit', 'exit']:
            break

# -----------------------
# Master's Department
# -----------------------
if user_type == 'teacher':
    while True:
        select_section = input("\nWhich section do you want ( 1=Thesis,  2=Defense, 3=Search, 4=Referee , 5=Exit) :")
        # View thesis request section
        if select_section in ['1', 'Thesis', 'thesis']:
            cursor.execute(
                "SELECT lesson, student_name , student_username , datas_student , times_student, status  FROM requests WHERE teacher=?",
                (user_name,))
            teacher_requests = cursor.fetchall()

            print("\nAll requests for you:")
            for idx, (lesson, student_name, student_username, datas, times, status) in enumerate(teacher_requests):
                print(
                    f"{idx + 1}. Lesson: {lesson} | Student: {student_name} | code: {student_username} | History: {datas} | Time: {times} | Status: {status}")
                name_dars = lesson
                name_teacher = teacher

            if teacher_requests != []:
                while True:
                    aske = input("\nTo respond to the request, enter the student's name :").capitalize()
                    aske_code = int(input("enter the student's code :"))
                    a = ''

                    cursor.execute('SELECT username , name FROM students ')
                    data = cursor.fetchall()

                    for username, name in data:
                        if aske == name and aske_code == username:
                            a = 'true'
                            break

                    if a:
                        break
                    else:
                        print("\nSorry, you entered wrong code or name try again.")

                cursor.execute(
                    "SELECT student_name , teacher , lesson , status FROM requests WHERE student_name=? and student_username=? ",
                    (aske, aske_code))
                status = cursor.fetchone()
                name_dars = lesson
                name_teacher = teacher[0][2]
                cursor.execute("SELECT capacity FROM lessons")
                capacity = cursor.fetchone()[0]

                while True:
                    aske2 = input(
                        f"\nDetermine the status of {student_name}'s request for a {lesson} lesson approval(a) or rejection(r): ")

                    if status[3] == 'pending':
                        now = datetime.now()
                        data = now.strftime('%Y-%m-%d')
                        time = now.strftime('%H:%M:%S')

                        if aske2 in ['approval', 'a', 'A']:
                            count = 0
                            if count < 5:
                                cursor.execute(
                                    "UPDATE requests SET status=? , datas_teacher=? , times_teacher=? WHERE student_name=? AND student_username=?",
                                    ('approval', data, time, aske, aske_code))
                                conn.commit()
                                print(f"\nYour request has been sent to Professor.")
                                count += 1
                                break
                            else:
                                print("Your capacity for a supervisor is full.")
                                break

                        elif aske2 in ['rejection', 'r', 'R']:
                            cursor.execute(
                                "UPDATE requests SET status=? ,datas_teacher=? , times_teacher=? WHERE student_name=? AND student_username=?",
                                ('rejection', data, time, aske, aske_code))
                            conn.commit()
                            cursor.execute('UPDATE lessons SET capacity=? WHERE lesson=? AND teacher=?',
                                           (capacity + 1, name_dars, name_teacher))
                            conn.commit()
                            print(f"\nYour request has been sent to Professor.")
                            break
                        else:
                            print("\nYou typed it wrong.")
                            continue
                    else:
                        print("\nsory,You responded to the request once.")
                        break
            else:
                print("You have no requests.")
            continue

        # ----------------
        # defense
        elif select_section in ['2', 'Defense', 'defense']:
            q = input("\nDo you want to see request defense (y/n)? ")
            y = 0
            if q.lower() in ['y', 'yes']:
                cursor.execute(
                    "SELECT statuse_d , student_name , student_username , time_requests_d FROM defense WHERE nameteacher=?",
                    (user_name,))
                s = cursor.fetchall()
                if s != []:
                    y = 1
                    for idx, (status, name, usernaem, time) in enumerate(s):
                        print(
                            f"\n{idx + 1}- user student: {usernaem} | name : {name} | time: {time} | status: {status}")

                    while True:
                        aske = input("\nEnter the student's name :").capitalize()
                        username = input('\nEnter student username : ').strip()
                        if username == str(usernaem):
                            student_folder = Path("info_student") / username
                            if student_folder.exists():
                                print(f"file for {username}")

                                for file in student_folder.iterdir():
                                    if file.is_file():
                                        print("-", file.name)

                                bibi = ''
                                while True:
                                    file_to_open = input("Enter file name to open (for exit emter e):").strip()

                                    if file_to_open.lower() in ['e', 'exit']:
                                        bibi = 1
                                        break

                                    elif file_to_open:
                                        file_path = student_folder / file_to_open

                                        if file_path.exists():
                                            if platform.system() == "Windows":
                                                os.startfile(file_path)
                                                bibi = 1
                                            elif platform.system() == "Darwin":
                                                subprocess.run(["open", str(file_path)])
                                                bibi = 1
                                            else:
                                                subprocess.run(["xdg-open", str(file_path)])
                                                bibi = 1
                                        else:
                                            print("file not found.")
                                            continue
                                if bibi == 1:
                                    break
                            else:
                                print("student folder not found.")
                                break
                        else:
                            print("username is not true try agin.")
                            continue
                else:
                    print("You have no requests.")

            if y == 1:
                while True:
                    a = input('Approving(a) or rejecting(r) the defense request:')

                    time = datetime.now()

                    if a.lower() in ['a', 'approving']:
                        count = 0
                        if count < 5:
                            data_defense = input("History of the defense (for exampel 5/8/2025) :")
                            referee_internal = input("Name of the internal referee:")
                            cod_teacher1 = input("code of the teacher:")
                            referee_foreign = input("Name of the foreign referee:")
                            cod_teacher2 = input("code of the teacher:")

                            cursor.execute(
                                "UPDATE defense SET  statuse_d=? ,time_teacher=?, time_defense=? ,referee_internal=?, referee_foreign=? , cod_teacher1=? , cod_teacher2=? WHERE student_name=? AND student_username=?",
                                ('approval', time, data_defense, referee_internal, referee_foreign, cod_teacher1,
                                 cod_teacher2, aske, username))
                            conn.commit()
                            print('\nRegistered')
                            count += 1
                            break

                    elif a.lower() in ['r', 'rejecting']:
                        cursor.execute(
                            "UPDATE defense SET  statuse_d=? ,time_teacher=?, time_defense=? WHERE student_name=? AND student_username=?",
                            ('rejecting', time, 'vared shvad', aske, username))
                        conn.commit()
                        print('\nRegistered')
                        break

                    else:
                        print('Incorrect text entered.')
                        continue
            continue

        # ------------------
        # serch
        elif select_section in ['3', 'Search', 'search']:
            a = input("do you have go to the section serch (y/n)?")
            if a.lower() in ['y', 'yes']:
                serch()
            continue


        # ---------------------
        # referee
        elif select_section in ['4', 'Referee', 'referee']:
            usera_of_teacher = input("Enter the username of the teacher: ")
            cursor.execute(
                "SELECT time_defense , referee_internal , referee_foreign , student_name , student_username FROM defense WHERE  cod_teacher1=? OR cod_teacher2=?",
                (usera_of_teacher, usera_of_teacher))
            x = cursor.fetchall()
            for idx, (time_d, referee1, referee2, s_name, s_username) in enumerate(x):
                print(f"{idx + 1}- student name :{s_name} | student username :{s_username}")
                now = datetime.now()
                if now > time_d:
                    while True:
                        nomre = input("Please enter the score (0-20).")
                        username = input("please enter the username student : ")
                        j = ''
                        if int(nomre) in range(0, 21):
                            cursor.execute('SELECT name FROM teachers WHERE username=?', (usera_of_teacher,))
                            a = cursor.fetchall()
                            if referee1 == a[0][0]:
                                cursor.execute("UPDATE defense SET scor1=? WHERE student_username=?", (nomre, username))
                                conn.commit()
                                print("Registered")
                                j = 't'
                                break
                            elif referee2 == a[0][0]:
                                cursor.execute("UPDATE defense SET scor2=? WHERE student_username=?", (nomre, username))
                                conn.commit()
                                print("Registered")
                                j = 't'
                                break
                        else:
                            print("try agin")
                            continue
                elif j == 't':
                    break
                else:
                    break
            continue
        elif select_section in ['5', 'Exit', 'exit']:
            break
conn.close()
