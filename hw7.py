import sqlite3

class Database:
    def __init__(self, db_name='university.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        self.cursor.executescript('''
            CREATE TABLE IF NOT EXISTS Groups (
                id INTEGER PRIMARY KEY,
                name TEXT,
                curator TEXT
            );
            CREATE TABLE IF NOT EXISTS Students (
                id INTEGER PRIMARY KEY,
                full_name TEXT,
                age INTEGER,
                group_id INTEGER,
                FOREIGN KEY (group_id) REFERENCES Groups(id)
            );
            CREATE TABLE IF NOT EXISTS Subjects (
                id INTEGER PRIMARY KEY,
                title TEXT
            );
            CREATE TABLE IF NOT EXISTS Grades (
                id INTEGER PRIMARY KEY,
                student_id INTEGER,
                subject_id INTEGER,
                grade INTEGER,
                FOREIGN KEY (student_id) REFERENCES Students(id),
                FOREIGN KEY (subject_id) REFERENCES Subjects(id)
            );
            CREATE VIEW IF NOT EXISTS ExcellentStudents AS
            SELECT s.id, s.full_name, AVG(g.grade) AS avg_grade
            FROM Students s
            JOIN Grades g ON s.id = g.student_id
            GROUP BY s.id
            HAVING avg_grade >= 8;
        ''')
        self.conn.commit()

    def close(self):
        self.conn.close()

class Group(Database):
    def __init__(self, name, curator):
        super().__init__()
        self.name = name
        self.curator = curator

    def save(self):
        self.cursor.execute('INSERT INTO Groups (name, curator) VALUES (?, ?)', (self.name, self.curator))
        self.conn.commit()

    @classmethod
    def all(cls):
        db = cls("", "")
        db.cursor.execute('SELECT * FROM Groups')
        result = db.cursor.fetchall()
        db.close()
        return result

class Student(Database):
    def __init__(self, full_name, age, group_id):
        super().__init__()
        self.full_name = full_name
        self.age = age
        self.group_id = group_id

    def save(self):
        self.cursor.execute('INSERT INTO Students (full_name, age, group_id) VALUES (?, ?, ?)', (self.full_name, self.age, self.group_id))
        self.conn.commit()

    @classmethod
    def all(cls):
        db = cls("", 0, 0)
        db.cursor.execute('SELECT * FROM Students')
        result = db.cursor.fetchall()
        db.close()
        return result

class Subject(Database):
    def __init__(self, title):
        super().__init__()
        self.title = title

    def save(self):
        self.cursor.execute('INSERT INTO Subjects (title) VALUES (?)', (self.title,))
        self.conn.commit()

    @classmethod
    def all(cls):
        db = cls("")
        db.cursor.execute('SELECT * FROM Subjects')
        result = db.cursor.fetchall()
        db.close()
        return result

class Grade(Database):
    def __init__(self, student_id, subject_id, grade):
        super().__init__()
        self.student_id = student_id
        self.subject_id = subject_id
        self.grade = grade

    def save(self):
        self.cursor.execute('INSERT INTO Grades (student_id, subject_id, grade) VALUES (?, ?, ?)', (self.student_id, self.subject_id, self.grade))
        self.conn.commit()

    @classmethod
    def all(cls):
        db = cls(0, 0, 0)
        db.cursor.execute('SELECT * FROM Grades')
        result = db.cursor.fetchall()
        db.close()
        return result

    @classmethod
    def avg_per_student(cls):
        db = cls(0, 0, 0)
        db.cursor.execute('''
            SELECT s.full_name, ROUND(AVG(g.grade), 2)
            FROM Students s
            JOIN Grades g ON s.id = g.student_id
            GROUP BY s.id
        ''')
        result = db.cursor.fetchall()
        db.close()
        return result

    @classmethod
    def avg_per_subject(cls):
        db = cls(0, 0, 0)
        db.cursor.execute('''
            SELECT sub.title, ROUND(AVG(g.grade), 2)
            FROM Subjects sub
            JOIN Grades g ON sub.id = g.subject_id
            GROUP BY sub.id
        ''')
        result = db.cursor.fetchall()
        db.close()
        return result

    @classmethod
    def above_group_average(cls):
        db = cls(0, 0, 0)
        db.cursor.execute('''
            SELECT s.full_name, g.grade, gr.name
            FROM Grades g
            JOIN Students s ON g.student_id = s.id
            JOIN Groups gr ON s.group_id = gr.id
            WHERE g.grade > (
                SELECT AVG(g2.grade)
                FROM Grades g2
                JOIN Students s2 ON g2.student_id = s2.id
                WHERE s2.group_id = s.group_id
            )
        ''')
        result = db.cursor.fetchall()
        db.close()
        return result

    @classmethod
    def excellent_students(cls):
        db = cls(0, 0, 0)
        db.cursor.execute('SELECT * FROM ExcellentStudents')
        result = db.cursor.fetchall()
        db.close()
        return result

g1 = Group("Backend-1", "Иванов")
g2 = Group("Frontend-2", "Петров")
g1.save()
g2.save()

s1 = Student("Алиса Иванова", 20, 1)
s2 = Student("Бек Султанов", 21, 1)
s3 = Student("Чынгыз Токтогулов", 19, 2)
s1.save()
s2.save()
s3.save()

sub1 = Subject("Python")
sub2 = Subject("HTML")
sub3 = Subject("SQL")
sub1.save()
sub2.save()
sub3.save()

Grade(1, 1, 9).save()
Grade(1, 3, 8).save()
Grade(2, 1, 7).save()
Grade(2, 3, 6).save()
Grade(3, 2, 9).save()
Grade(3, 3, 10).save()

print("Группы:")
print(Group.all())

print("Студенты:")
print(Student.all())

print("Предметы:")
print(Subject.all())

print("Оценки:")
print(Grade.all())

print("Средняя оценка по студентам:")
print(Grade.avg_per_student())

print("Средняя оценка по предметам:")
print(Grade.avg_per_subject())

print("Студенты с оценкой выше средней по группе:")
print(Grade.above_group_average())

print("Отличники (средняя оценка ≥ 8):")
print(Grade.excellent_students())

