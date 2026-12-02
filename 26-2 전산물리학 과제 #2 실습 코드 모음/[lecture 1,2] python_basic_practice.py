# =============================================================================
# 전산물리학 실습 코드 - 2026-09-09
# 강의자료: lecture 2_Python_practice1
#===========================================================================
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))  # 파일 입출력 예제를 위해 작업 폴더를 이 파일 위치로 설정

#   - 3 > 5 같은 비교식은 True / False (bool) 로 출력됨
print("hello world")
print(10)
print('풍선')
print(3 > 5)


# -----------------------------------------------------------------------------
# 2-1. 숫자 자료형 2-2. 문자열 자료형 2-3. boolean 자료형 2-4. 변수 2-5. 주석 (practice.py)
# -----------------------------------------------------------------------------

# 애완동물을 소개해 주세요
animal = "고양이"
name = "해피"
age = 4
hobby = "낮잠"
is_adult = age >= 3

print("우리집 " + animal + "의 이름은 " + name + " 애요")
print(name + "는 " + str(age) + "살이며," + hobby + "을 아주 좋아해요")
print(name + "는 어른일까요? " + str(is_adult))


# -----------------------------------------------------------------------------
# 3-1. 연산자 3-2. 간단한 수식 3-3. 숫자처리함수 (calculation.py)
# -----------------------------------------------------------------------------
# / 는 항상 실수(2.0), // 는 몫, % 는 나머지, ** 는 거듭제곱
# = (대입) 과 == (같은지 비교) 는 완전히 다름
# and / or / not 으로 조건 조합, 3 < 5 < 7 처럼 이어서 비교도 가능
print(1 + 1)
print(3 - 2)
print(5 * 2)
print(6 / 3)

print(2 ** 3)  # **는 지수를 뜻함 (2의 3승)
print(5 % 3)   # %는 5를 3으로 나눈 나머지
print(5 // 3)  # //는 5를 3으로 나눈 몫

print(10 > 3)
print(4 >= 7)
print(10 < 3)
print(5 <= 3)

print(3 == 3)  # == 는 똑같은지 확인하는 연산
print(4 == 2)
print(3 + 4 == 7)

print(1 != 3)       # != 는 같지 않다는 뜻 (not과 같은 의미) True로 나옴
print(not (1 != 3))  # 같지 않다는 것이 not 이다 --> False로 나옴

print((3 > 0) and (3 < 5))  # True
print((3 > 0) & (3 < 5))

print((3 > 0) or (3 > 5))  # or 이므로 둘중하나 True이므로 True

print(3 < 5 < 7)
print(3 < 5 < 4)


# -----------------------------------------------------------------------------
# 4-1. 문자열 (string) & 문자열 처리 (4-1string.py, 4-3string_func.py)
# -----------------------------------------------------------------------------
# find 는 못 찾으면 -1 반환, index 는 못 찾으면 에러로 프로그램이 멈춤 → 차이가 중요
# """ """ 로 여러 줄 문자열, lower/upper/replace/count 등 문자열 함수
sentence = '나는 소년입니다'
print(sentence)

sentence2 = """
나는 소년이고,
파이선은 쉬워요
"""
print(sentence2)

python = "Python is Amazing"

print(python.lower())
print(python.upper())
print(python[0].isupper())
# python의 0번째 (첫번째) 글자가 upper인가?
print(len(python))
print(python.replace("Python", "Sang Wook"))

index = python.index("n")
print(index)
index = python.index("n", index + 1)
print(index)

print(python.find("n"))
print(python.find("Java"))
# python에 원하는 값(내용이 없으면 (않찾아지면) -1을 표시
# print(python.index("Java"))
# python에 원하는 값(내용)이 없으면 오류가 나면서
# 더이상 실행을 하지 않고 종료됨
# 위에서 종료되었으므로 그 아래 명령들은 실행 안됨
# ( 이 파일 전체가 계속 실행되도록 위 index("Java") 줄은 주석 처리함)

print(python.count("n"))
# python에 n이 총 몇번 나오는지 세기

# -----------------------------------------------------------------------------
# 5-1. 리스트 (5-1list.py)
# -----------------------------------------------------------------------------
# 리스트 [ ] : 순서가 있고 내용을 바꿀 수 있는 자료구조 (데이터 모을 때 가장 많이 씀)
# append (맨 뒤에 추가), insert (원하는 위치에 추가), index (위치 찾기)

# 지하철 칸별로 10명, 20명, 30명
# subway1 = 10
# subway2 = 20
# subway3 = 30

subway = [10, 20, 30]
print(subway)

subway = ["유재석", "조세호", "박명수"]
print(subway)

# 조세호가 몇 번째 칸에 타고 있는가?
print(subway.index("조세호"))  # index는 0, 1, 2 로 시작됨

# 하하가 다음 정류장에서 다음 칸에 탐
subway.append("하하")
print(subway)

# 정형돈을 유재석 / 조세호 사이에 태워봄
subway.insert(1, "정형돈")
print(subway)


# -----------------------------------------------------------------------------
# 5-2. 사전 (5-2dictionary.py)
# -----------------------------------------------------------------------------
# 사전 { } : key → value 로 찾는 자료구조
# cabinet[key] 는 없는 key 면 에러, cabinet.get(key) 는 None 반환 (에러 안 남)
# 있는 key 에 대입하면 값이 바뀌고, 없는 key 에 대입하면 새로 추가됨
cabinet = {3: "유재석", 100: "김태호"}
print(cabinet[3])
print(cabinet[100])

print(cabinet.get(3))

# print(cabinet[5])   # 없는 key → 에러 발생 (실행이 멈추므로 주석 처리)
# print("hi")

cabinet = {"A-3": "유재석", "B-100": "김태호"}
print(cabinet["A-3"])
print(cabinet["B-100"])
# 새손님
print(cabinet)
cabinet["A-3"] = "김종국"  # 유재석이 빠지고 김종국이 들어감
cabinet["C-20"] = "조세호"
print(cabinet)


# -----------------------------------------------------------------------------
# 5-4. 세트 (5-4set.py)
# -----------------------------------------------------------------------------
# 세트 { } : 중복이 자동으로 제거되고 순서가 없음
# 교집합 &, 합집합 |, 차집합 -  (수학의 집합 연산 그대로)
# 중복 안됨, 순서 없음
my_set = {1, 2, 3, 3, 3}
print(my_set)

java = {"유재석", "김태호", "양세형"}
python = set(["유재석", "박명수"])

# 교집합 (java와 python을 모두 할 수 있는 개발자)
print(java & python)
print(java.intersection(python))

# 합집합 (java를 할 수 있거나 python을 할 수 있는 개발자)
print(java | python)
print(java.union(python))

# 차집합 (java 할수 있지만 python은 할줄 모르는 개발자)
print(java - python)
print(java.difference(python))

# 교육받아서 python 할 줄 아는 사람이 늘어남
python.add("김태호")
print(python)

# 자바를 까먹은 사람
java.remove("김태호")
print(java)


# -----------------------------------------------------------------------------
# 5-5. 자료구조의 변경 (5-5struc_change.py)
# -----------------------------------------------------------------------------
# list() / tuple() / set() 으로 서로 바꿀 수 있음, type() 으로 자료형 확인
# 튜플 ( ) 은 리스트와 비슷하지만 내용을 바꿀 수 없음
# 자료구조의 변형

# 커피숍
menu = {"커피", "우유", "주스"}
print(menu, type(menu))

menu = list(menu)
print(menu, type(menu))

menu = tuple(menu)
print(menu, type(menu))

menu = set(menu)
print(menu, type(menu))


# -----------------------------------------------------------------------------
# 6-1. if (분기 or 선택) (6-1if.py)
# -----------------------------------------------------------------------------
# input() 은 항상 문자열을 돌려주므로 숫자 비교하려면 int() 로 변환 필요
# 파이썬은 들여쓰기(4칸)가 블록을 구분함 → 들여쓰기 틀리면 에러
# weather = input("오늘 날씨는 어때요?"

# if weather == "비" or weather == "눈":
#     print("우산을 챙기세요")
# elif weather == "미세먼지":
#     print("마스크를 챙기세요")
# else:
#     print("준비물 필요 없어요")

temp = int(input("기온은 어때요?"))
if 30 <= temp:
    print("너무 더워요. 나가지 마세요")
elif 10 <= temp and temp < 30:
    print("괜찮은 날씨에요")
elif 0 <= temp < 10:
    print("외투를 챙기세요")
else:
    print("너무 추워요. 나가지 마세요")


# -----------------------------------------------------------------------------
# 6-2. for (반복) (6-2for.py)
# -----------------------------------------------------------------------------
# for 는 정해진 횟수 / 정해진 목록만큼 반복
# range(1, 6) 은 1~5 (끝 숫자는 포함 안 됨)
# "{0}".format(값) 으로 문자열 안에 값 끼워 넣기
# print("대기번호 : 1")
# print("대기번호 : 2")
# print("대기번호 : 3")
# print("대기번호 : 4")

for waiting_no in [1, 2, 3, 4]:
    print("대기번호 : {0}".format(waiting_no))

for waiting_no in range(5):  # 0,1,2,3,4
    print("대기번호 : {0}".format(waiting_no))

for waiting_no in range(1, 6):  # 1부터 6미만까지
    print("대기번호 : {0}".format(waiting_no))

starbucks = ["아이언맨", "토르", "아이엠 그루트"]
for customer in starbucks:  # 스타벅스의 손님을 한명씩 부르는 것
    print("{0}, 커피가 준비되었습니다.".format(customer))


# -----------------------------------------------------------------------------
# 6-3. while (조건 반복), continue & break (6-3while.py)
# -----------------------------------------------------------------------------
# while 은 조건이 참인 동안 계속 반복 → 몇 번 반복할지 모를 때 사용
# 반복 안에서 조건이 언젠가 거짓이 되도록 변수를 바꿔줘야 함 (아니면 무한루프)
# break 는 반복을 즉시 탈출, continue 는 이번 회차만 건너뛰고 다음 회차로

# while 손님 5번 불러서 안오면 커피를 버린다
customer = "토르"
index = 5
while index >= 1:
    print("{0}, 커피가 준비되었습니다. {1} 번 남았어요.".format(customer, index))
    index -= 1
    if index == 0:
        print("커피는 폐기처분 되었습니다")

# 아래는 무한 반복 예제라서 주석 처리 (실행하면 Ctrl+C 로 멈춰야 함)
# customer = "아이언맨"
# index = 1
# while True:
#     print("{0}, 커피가 준비 되었습니다. 호출 {1} 회".format(customer, index))
#     index += 1

customer = "토르"
person = "unknown"

while person != customer:  # person 이 customer와 같을때까지 계속 반복
    print("{0}, 커피가 준비되었습니다".format(customer))
    person = input("이름이 어떻게 되세요?")   # "토르" 를 입력하면 반복 종료


# -----------------------------------------------------------------------------
# 7-1. 함수 7-2. 전달값과 반환값 (7-1function.py)
# -----------------------------------------------------------------------------
#  def 로 함수를 정의 → 같은 작업을 이름 하나로 재사용
#  전달값(인자)으로 입력을 받고 return 으로 결과를 돌려줌
#  balance = deposit(balance, 1000) 처럼 반환값을 다시 저장해야 값이 갱신됨
#  return 에 값을 여러 개 쓰면 튜플로 묶여서 반환됨 (withdraw_night)

def open_account():
    print("새로운 계좌가 생성되었습니다")

open_account()

def deposit(balance, money):  # 입금
    print("입금이 완료되었습니다. 잔액은 {0} 원입니다".format(balance + money))
    return balance + money

def withdraw(balance, money):  # 출금
    if balance >= money:  # 잔액이 출금보다 많으면
        print("출금이 완료되었습니다. 잔액은 {0} 원입니다".format(balance - money))
        return balance - money
    else:
        print("출금이 완료되지 않았습니다. 잔액은 {0} 원입니다".format(balance))
        return balance

def withdraw_night(balance, money):  # 저녁에 출금
    commission = 100  # 수수료 100원
    if balance >= money + commission:  # 잔액이 출금 + 수수료보다 많으면
        print("출금이 완료되었습니다. 수수료 {0} 원이며, 잔액은 {1} 원입니다".format(commission, balance - money - commission))
        return commission, balance - money - commission
    else:
        print("출금이 완료되지 않았습니다. 잔액은 {0} 원입니다".format(balance))
        return balance


balance = 0  # 잔액
balance = deposit(balance, 1000)
# balance = withdraw(balance, 2000)
# balance = withdraw(balance, 500)
balance = withdraw_night(balance, 500)


# -----------------------------------------------------------------------------
# 7-3~7-5. 기본값, 키워드값, 가변인자 (7-5variable.py)
# -----------------------------------------------------------------------------

# *language 처럼 별표를 붙이면 개수가 정해지지 않은 인자를 튜플로 받음
# print(..., end=" ") 로 줄바꿈 대신 공백 출력
# def profile(name, age, lang1, lang2, lang3, lang4, lang5):
#     print("이름 : {0}\t나이 : {1}\t".format(name, age), end=" ")
#     print(lang1, lang2, lang3, lang4, lang5)

# profile("유재석", 20, "python", "Java", "C", "C++", "C#")
# profile("김태호", 25, "Kotlin", "Swift", "", "", "")

def profile(name, age, *language):
    print("이름 : {0}\t나이 : {1}\t".format(name, age), end=" ")
    for lang in language:
        print(lang, end=" ")
    print()


profile("유재석", 20, "python", "Java", "C", "C++", "C#", "Javascript")
profile("김태호", 25, "Kotlin", "Swift")


# -----------------------------------------------------------------------------
# 7-6. 지역변수와 전역변수 (7-6local_var.py)
# -----------------------------------------------------------------------------
# 함수 안에서 만든 변수는 함수 안에서만 존재 (지역변수)
# global 로 바깥 변수를 바꿀 수 있지만, 인자로 넘기고 return 으로 받는 방식(checkpoint_ret)이 더 안전?

# gun = 10

# def checkpoint(soldiers): # 경계근무
#     gun = 20
#     gun = gun - soldiers
#     print("[함수 내] 남은 총 : {0}".format(gun))

# print("전체 총 : {0}".format(gun))
# checkpoint(2) # 2 명이 경계 근무 나감
# print("남은 총 : {0}".format(gun))

gun = 10

def checkpoint(soldiers):  # 경계근무
    global gun  # 전역 공간에 있는 gun 사용
    gun = gun - soldiers
    print("[함수 내] 남은 총 : {0}".format(gun))

def checkpoint_ret(gun, soldiers):
    gun = gun - soldiers
    print("[함수 내] 남은 총: {0}".format(gun))
    return gun


print("전체 총 : {0}".format(gun))
gun = checkpoint_ret(gun, 2)  # 명이 경계 근무 나감
print("남은 총 : {0}".format(gun))


# -----------------------------------------------------------------------------
# 8-1. 표준입출력, 출력포맷 (8-1in_output.py)
# -----------------------------------------------------------------------------
# sep (값 사이 구분자), end (끝 문자) 로 출력 모양 조절
# ljust / rjust (정렬), zfill(3) (001 처럼 0 채우기)
# stdout(정상 출력) 과 stderr(에러 출력) 는 별개 통로 → > 와 2> 로 따로 파일에 저장 가능
print("Phthon", "Java", sep=" , ", end="?")
print("무엇이 더 재미있을까요?")

# import sys
# print("Phthon", "Java", file=sys.stdout)
# print("Phthon", "Java", file=sys.stderr)

# 시험 성적
scores = {"수학": 0, "영어": 50, "코딩": 100}
for subject, score in scores.items():
    # print(subject, score)
    print(subject.ljust(8), str(score).rjust(4), sep=":")

# 은행 대기순번표
# 001, 002, 003, ...
for num in range(1, 21):
    print("대기번호 : " + str(num).zfill(3))

# answer = input("아무값이나 입력하세요 : ")
answer = 10
print(type(answer))
# print("입력하신 값은 " + answer + "입니다")   # int + str → 에러 (주석 처리)

import sys
print("Phthon", "Java", file=sys.stdout)
print("Phthon1", "Java1", file=sys.stderr)

print("계산 결과: 10", file=sys.stdout)
print("Warning: 데이터가 부족합니다.", file=sys.stderr)

import sys
print("이건 stdout 출력입니다.", file=sys.stdout)
print("이건 stderr 출력입니다.", file=sys.stderr)

# 터미널에서 리다이렉션 실험:
#   python 8-1in_output.py              → 출력과 에러가 같이 나타남
#   python 8-1in_output.py > result.txt → stdout 은 result.txt 로, stderr 는 터미널에 표시
#   python 8-1in_output.py 2> error.txt → stderr 는 error.txt 로, stdout 은 터미널에 표시


# -----------------------------------------------------------------------------
# 8-3. 파일입출력 (8-3file_in_output.py)
# -----------------------------------------------------------------------------
# "w" 덮어쓰기, "a" 이어쓰기, "r" 읽기
# read (전체), readline (한 줄씩), readlines (줄 단위 리스트)
# 연 파일은 꼭 close(), 한글은 encoding="utf8" 지정
# 실험 데이터를 파일로 저장/불러오는 기본 → 이후 csv 데이터 분석의 바탕
score_file = open("score.txt", "w", encoding="utf8")
print("수학 : 0", file=score_file)
print("영어 : 50", file=score_file)
score_file.close()

score_file = open("score.txt", "a", encoding="utf8")
score_file.write("과학 : 80")
score_file.write("\n코딩 : 100")
score_file.close()

score_file = open("score.txt", "r", encoding="utf8")
print(score_file.read())
score_file.close()

score_file = open("score.txt", "r", encoding="utf8")
print(score_file.readline(), end="")  # 줄별로 읽기, 한 줄 읽고 커서는 다음 줄로 이동
print(score_file.readline(), end="")
print(score_file.readline())
print(score_file.readline())
score_file.close()

score_file = open("score.txt", "r", encoding="utf8")
while True:
    line = score_file.readline()
    if not line:
        break
    print(line, end="")
score_file.close()

score_file = open("score.txt", "r", encoding="utf8")
lines = score_file.readlines()  # list 형태로 저장
for line in lines:
    print(line)
score_file.close()


# -----------------------------------------------------------------------------
# 8-4. pickle (8-4pickle.py)
# -----------------------------------------------------------------------------
# pickle 은 dict, list 같은 파이썬 객체를 형태 그대로 파일에 저장/복원
# 바이너리 파일이라 "wb" / "rb" 로 열어야 함
import pickle
profile_file = open("profile.pickle", "wb")
profile = {"이름": "박명수", "나이": 30, "취미": ["축구", "골프", "코딩"]}
print(profile)
pickle.dump(profile, profile_file)  # profile에 있는 정보를 file에 저장
profile_file.close()

profile_file = open("profile.pickle", "rb")
profile = pickle.load(profile_file)
print(profile)
profile_file.close()


# -----------------------------------------------------------------------------
# 8-5. with (8-5with.py)
# -----------------------------------------------------------------------------
# with 블록이 끝나면 파일이 자동으로 닫힘 → close() 를 깜빡하는 실수 방지
# 파일 다룰 때는 with 를 쓰는 것이 일반적
import pickle
with open("profile.pickle", "rb") as profile_file:
    print(pickle.load(profile_file))

with open("study.txt", "w", encoding="utf8") as study_file:
    study_file.write("파이썬을 열심히 공부하고 있어요")


with open("study.txt", "r", encoding="utf8") as study_file:
    print(study_file.read())


# -----------------------------------------------------------------------------
# 9-1. 클래스 9-2. __init__ 9-3. 멤버변수 (class_student_info.py)
# -----------------------------------------------------------------------------
# 클래스 = 설계도, 객체(인스턴스) = 설계도로 만든 실체
#  __init__ 은 객체를 만들 때 자동 실행, self.변수 = 객체마다 따로 갖는 멤버변수
#  __str__ 을 정의하면 print(객체) 할 때 보기 좋게 출력됨

#  Classroom 처럼 객체 여러 개를 리스트에 담아 한꺼번에 관리할 수 있음
class Student:
    def __init__(self, name, age, location):
        self.name = name
        self.age = age
        self.location = location

    def __str__(self):
        return "Name: {0}, Age: {1}, Location: {2}".format(self.name, self.age, self.location)

class Classroom:    # Student 클래스의 객체를 여러개 담아서 관리할 수 있는 Classroom 라는 객체를 다시 정의할 수 있음
    def __init__(self, *students_info):
        self.students = []       # 이 리스트에 "Student" 객체들을 담아서 관리할 수 있음
        for info in students_info:
            self.add_student(*info)

    def add_student(self, name, age, location):
        student = Student(name, age, location)
        self.students.append(student)

    def list_students(self):
        for student in self.students:
            print(student)

# 여러 학생 정보를 넣어 Classroom 인스턴스(객체)를 생성
classroom1 = Classroom(('이상욱', 47, '서울'), ('홍길동', 16, '부산'), ('김철수', 15, '대구'))
# 학생들의 목록을 출력합니다.
classroom1.list_students()

# 두 번째 Classroom 객체를 생성
classroom2 = Classroom(('박영희', 17, '인천'), ('최민수', 16, '광주'), ('이민호', 18, '대전'))
# classroom2에 있는 학생들의 목록을 출력합니다.
classroom2.list_students()


# -----------------------------------------------------------------------------
# 9-4. 메소드 9-5. 상속 (inheritance_example.py)
# -----------------------------------------------------------------------------
# 상속: 자식 클래스가 부모 클래스의 기능(make_sound)을 그대로 물려받음
# 자식 클래스에서 기능을 추가(info)하거나 새로 정의할 수 있음
# Animal.__init__(self, ...) 로 부모의 초기화 코드를 재사용

# 부모 클래스
class Animal:
    def __init__(self, name, sound):
        self.name = name
        self.sound = sound

    def make_sound(self):
        print("{0} makes a {1} sound".format(self.name, self.sound))

# 자식 클래스 (Animal 클래스 상속)
class Dog(Animal):
    def __init__(self, name, sound, breed):
        Animal.__init__(self, name, sound)
        # super().__init__(name, "bark")
        self.sound = sound
        self.breed = breed

    def info(self):
        print("{0} is a {1} and it barks.".format(self.name, self.breed))

# 자식 클래스 (Animal 클래스 상속)
class Cat(Animal):
    def __init__(self, name, sound, color):
        Animal.__init__(self, name, sound)
        self.sound = sound
        self.color = color

    def info(self):
        print(f"{self.name} is a {self.color} cat and it meows.")

# 객체 생성
dog = Dog("Buddy", "bark", "Golden Retriever")
cat = Cat("Whiskers", "meow", "black")

# 메서드 호출
dog.make_sound()  # Buddy makes a bark sound.
dog.info()        # Buddy is a Golden Retriever and it barks.

cat.make_sound()  # Whiskers makes a meow sound.
cat.info()        # Whiskers is a black cat and it meows.


# -----------------------------------------------------------------------------
# 10-1. 예외처리 try-except 문 (10-1exception.py)
# -----------------------------------------------------------------------------

# 에러가 나도 프로그램이 멈추지 않고 처리하도록 함
# 구체적인 에러(ValueError, ZeroDivisionError)부터 except 하고 마지막에 Exception
# as err 로 에러 메시지 내용을 확인할 수 있음
try:
    print("나누기 전용 계산기입니다.")
    num1 = int(input("첫번째 숫자를 입력하세요 : "))
    num2 = int(input("두번째 숫자를 입력하세요 : "))
    print("{0} / {1} = {2}".format(num1, num2, int(num1 / num2)))
except ValueError:
    print("에러! 잘못된 값을 입력하였습니다.")
except ZeroDivisionError as err:
    print(err)
except Exception as err:
    print("알 수 없는 에러가 발생하였습니다.")
    print(err)
